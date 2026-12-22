---
id: 5894ce7e-749e-44b4-b210-89bfc0fe164c
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen

**Cursor pagination pages a list by bookmark instead of by page number: each page carries a cursor for the last item you saw, and the next request asks for the items after it.**

## Before you start
<!-- bite: 880f6814-d107-4f2d-9d3e-b55c8e995abe -->

You should have the menu's filters, sorting and offset pages from [[backend/frameworks/aspnet-core/03-designing-the-api-properly/019-listing-1|019 — Pagination, Filtering, Searching, Sorting and Field Selection 1]], with the pin held at $15$, $24$ files, and migrations $001$–$003$.

After this lesson you will be able to:

1. Say exactly when offset pagination skips or repeats items.
2. Page through a busy, changing list with an id-keyset cursor, in Dapper shape.
3. Add indexes that keep the kitchen's pages fast — and say why this subject's cursor needs no time column.

## What cursor pagination is
<!-- bite: c7fa93e4-1364-4e27-b143-5cbd90b6e306 -->

The menu pages nicely with page numbers. But the kitchen's list of pending orders changes every minute. So what happens to "page $2$" when the list moves under it, and what should the kitchen use instead? The cursor says "the last item you saw", so orders marked ready behind the bookmark cannot move it.

This is part $2$ of $2$. We break offset pagination on purpose, decide the cursor's key out loud, build cursors for the kitchen's orders, and add indexes that make them fast.

## Think of it like this
<!-- bite: 4d8dae4c-29dd-4aee-91e9-a518e65d9474 -->

Mama works the order book with a finger kept on the last slip she read. New slips go in at the back. Slips already cooked get taken out behind her finger. When she looks for the next job she starts where her finger is — never "count $20$ slips in from the front and start there", because taking a slip out behind her finger would move that count by one and she would re-read a slip or miss one.

**Where the picture stops working.** A finger is a place in the book, not a count. That is the whole fix — but a database has no fingers, only values to compare. The bookmark has to be a value every slip carries, carried exactly, or the comparison drifts. Which value this subject can honestly use is step $2$'s decision.

## Where we stopped
<!-- bite: 9b8bc72b-08e5-46d3-8834-2ab4e9414439 -->

Part $1$ gave the menu page numbers, and the menu rarely changes, so they work. The kitchen screen is different: it shows pending orders, oldest first, $20$ at a time, while new orders arrive and old ones are marked ready. It has no list route at all yet — `OrdersEndpoints` can place, fetch one, patch the status, patch the quantity and summarise, but cannot page. This lesson adds that route, with a bookmark instead of a page number, for reasons the next step makes concrete — and the pin counts it aloud when it arrives.

## Terms used in this lesson
<!-- bite: d736eef3-d4aa-4969-8c4d-7406ec9e6846 -->

1. **Cursor pagination**: This is also called **keyset pagination**. Instead of a page number, each page comes with a **cursor**, a bookmark that says "the last item you saw". The next request says "items after this bookmark".
2. **Opaque**: This means the client can hold the value and pass it back without understanding or editing what is inside it.

## Step 1: where offset pagination breaks
<!-- bite: d7469073-bd18-4a8f-bbf2-e197f6e97a76 -->

Now the kitchen screen. Try it with offset pagination in your head first.

The cook opens page $1$ of pending orders, oldest first: orders $1$–$20$. While she is cooking, order $7$ is marked ready, so it is no longer pending. She taps "next": page $2$ is "skip $20$, take $20$" (`LIMIT 20 OFFSET 20`, in Listing $1$'s SQL). But everything after order $7$ moved up one place. Order $21$ is now the $20$th pending order, so it sits on the first twenty, which she has already seen. **Order $21$ is skipped.** Nobody cooks it. A customer waits forever.

Turn it around: new orders keep arriving, and a list sorted newest first shifts down, so the same order appears on two pages. Either way, page numbers on a changing list lie.

There is a second, slower problem. `OFFSET 50000` makes Postgres read and throw away $50{,}000$ rows to give you $20$. The deeper you page, the slower it gets.

**Done when** both failures can be said without looking: a removal ahead of the offset skips one order ($22$ first, $21$ lost), and a deep offset pays for every row it discards.

## Seeing the skipped order
<!-- bite: 80d67e6f-f302-4ae3-bba2-d0ebf8fadd9c -->

Here is the kitchen's list from the step above, worked through: $45$ pending orders, $20$ per page. (The SQL behind these numbers was exercised on a scratch table while writing: offset page $2$ really does start at order $22$, and the cursor page below really does start at $21$.)

![On a changing list offset pagination skips: the cook sees pending orders 1 to 20, order 7 is marked ready, and page 2 (skip 20) starts at order 22 so order 21 is never cooked, while a cursor saying after order 20 starts at order 21](../../../images/aspnet4-offset-vs-keyset.svg)

## Step 2: the cursor's key, decided aloud
<!-- bite: ceb6f6db-99f1-46c4-8657-991b6076f36e -->

The fix is one sentence — instead of "skip $20$", say "after the last one I saw" — and then a decision the sibling subjects made differently, which this subject has to make from its own records. Three candidates:

1. **Offset, kept.** Refused by step $1$: on this list it skips and repeats, however the page size is tuned.
2. **A `(created_at, id)` pair**, the siblings' shape: the bookmark carries the last order's time and id, and the next page asks for `(created_at, id) > (@afterT, @afterId)`. Honest — but `Order` carries no created time yet (lesson $014$'s named limit), so the pair first needs `CreatedAt` modelled and selected everywhere, carried exactly through the bookmark — real work for a value this screen does not sort by.
3. **The identity `id` alone.** Every order already carries its `id` on the record, in every statement, with no modelling owed. And because migration $002$ assigns ids with `GENERATED ALWAYS AS IDENTITY`, ids grow in the order orders are inserted — so "oldest first" and "id ascending" are the same walk on this table. The bookmark is one integer: **after the last id sent**.

## Step 2: the choice, and its limit
<!-- bite: 5d875cf1-c41f-4e4e-8cfa-9b8816068371 -->

This lesson builds candidate $3$, with its limit stated plainly so nobody mistakes it for candidate $2$: **the cursor knows id order and nothing else.** A screen that needs time windows, price order, or any other sort cannot page by this bookmark; the day a lesson models `CreatedAt` on `Order`, the pair cursor becomes available and this route's key is revisited in the open. What candidate $3$ buys back is exactness for free: an integer bookmark cannot lose precision the way a time copied through a narrower type can — the cursor and the column hold identical values by construction, and no column-narrowing migration is owed.

**Done when** the three candidates and the chosen limit can each be said in one sentence, and the revisit trigger is named: modelling `CreatedAt` on `Order`.

## Step 3: encode the bookmark
<!-- bite: e9b3765f-f606-473f-a11e-8a6ff24ca8bc -->

The client should not have to care what is inside the bookmark, so we pack it into one opaque piece of text. `Features/Orders/ListOrdersQuery.cs` — a new file holding the query record, the cursor, and the page the repository hands back:

```csharp
using System.ComponentModel.DataAnnotations;
using System.Text;
using System.Text.RegularExpressions;
using MamaPutApi.Shared;

namespace MamaPutApi.Features.Orders;

public sealed record OrderCursor(int Id)
{
    private static readonly Regex Shape = new("""^\{"id":(\d+)\}$""");

    public string Encode()
    {
        var json = $"{{\"id\":{Id}}}";
        return Convert.ToBase64String(Encoding.UTF8.GetBytes(json))
            .Replace('+', '-').Replace('/', '_').TrimEnd('=');
    }

    public static OrderCursor Decode(string text)
    {
        try
        {
            var padded = text.Replace('-', '+').Replace('_', '/');
            padded = padded.PadRight(padded.Length + (4 - padded.Length % 4) % 4, '=');
            var json = Encoding.UTF8.GetString(Convert.FromBase64String(padded));
            var match = Shape.Match(json);
            if (!match.Success || !int.TryParse(match.Groups[1].Value, out var id) || id <= 0)
            {
                throw BadCursor();
            }
            return new OrderCursor(id);
        }
        catch (AppError)
        {
            throw;
        }
        catch (Exception)
        {
            throw BadCursor();
        }
    }

    private static AppError BadCursor() => AppError.InvalidRequest(
        [new InputProblem("cursor", "The cursor is not valid. Start again from the first page.")]);
}

public sealed record ListOrdersQuery(
    [property: StringLength(10, MinimumLength = 1, ErrorMessage = "status must be pending or ready")]
    string? Status,
    [property: Range(1, 100, ErrorMessage = "limit must be 1 to 100")]
    int Limit,
    OrderCursor? After)
{
    public static ListOrdersQuery Parse(string? status, int limit, string? cursor)
    {
        if (status is not null && status is not ("pending" or "ready"))
        {
            throw AppError.InvalidRequest([new InputProblem("status",
                "status must be pending or ready")]);
        }
        return new ListOrdersQuery(status, limit,
            cursor is null ? null : OrderCursor.Decode(cursor));
    }
}

public sealed record CursorPage(List<Order> Items, OrderCursor? Next);
```

A cursor is the JSON text `{"id":20}` in **base64url**, a way of writing anything as letters, digits, `-` and `_` so it is safe in a URL — here `eyJpZCI6MjB9`, the bookmark after order $20$. It is not secret (anyone can decode it), but it is opaque: clients just pass it back. The shape is checked strictly — our encoder's exact layout and a positive id — and anything else is a clean $400$ `invalid-request` naming the `cursor` problem, raised through lesson $010$'s door vocabulary. `status` here is this subject's pair from migration $002$ (`pending`, `ready`), refused in `Parse` before the record exists; the siblings' third status word arrives in their subjects by their own migrations, and ours would arrive the same way, in a new migration, never by widening this check alone.

**Done when** `eyJpZCI6MjB9` decodes to order $20$, `cursor=garbage` predicts a $400$ naming `cursor`, and `status=collected` predicts a $400$ naming `status` — no SQL in any of the three.

## Step 4: the repository, the route, and honest meta
<!-- bite: 833c2d28-4fc8-4a3f-84ec-1d765f3126d6 -->

`IOrdersRepository` gains one method. The statement reuses lesson $013$'s null-or pattern, so one shape serves the first page and every page after it:

```csharp
public async Task<CursorPage> ListOldestFirstAsync(ListOrdersQuery query)
{
    await using var connection = new NpgsqlConnection(_connectionString);
    await connection.OpenAsync();
    var rows = await connection.QueryAsync<Order>(
        "SELECT " + OrderColumns + " FROM orders " +
        "WHERE (@status IS NULL OR status = @status) " +
        "AND (@afterId IS NULL OR id > @afterId) " +
        "ORDER BY id ASC LIMIT @limitPlusOne",
        new { status = query.Status, afterId = query.After?.Id, limitPlusOne = query.Limit + 1 });
    var hasMore = rows.Count > query.Limit;
    var items = hasMore ? rows.Take(query.Limit).ToList() : rows.ToList();
    var next = hasMore ? new OrderCursor(items[^1].Id) : null;
    return new CursorPage(items, next);
}
```

The trick in that middle: we ask for **one more** than the limit. If $21$ rows come back for a limit of $20$, there is another page without a second count query; we send $20$, and the $20$th becomes the next bookmark. If $20$ or fewer come back, this was the last page and `next` is `null`. No skipping, no counting. Orders marked ready behind the bookmark do not move it. New orders arrive after it — a higher id than any sent — so they show up when the cook gets there.

The route, in `OrdersEndpoints.MapOrdersEndpoints`, beside the summary:

```csharp
orders.MapGet("/", async (OrdersService svc,
    string? status = null, int limit = 20, string? cursor = null) =>
{
    var query = ListOrdersQuery.Parse(status, limit, cursor);
    InputValidator.Validate(query);
    var page = await svc.ListOldestFirstAsync(query);
    return Results.Ok(new
    {
        data = page.Items,
        meta = new
        {
            limit,
            nextCursor = page.Next?.Encode(),
        },
    });
});
```

Read `meta` honestly, because it is deliberately poorer than Listing $1$'s. The menu answers carry `page`, `limit`, `total` and `totalPages`, bought with `count(*) OVER ()` on every row plus a fallback count on an empty page. A cursor list has no cheap total worth printing: counting all pending orders on every kitchen refresh costs a read of the matching set and is stale the moment it lands, and "page $9$ of $12$" is a promise a bookmark list cannot keep anyway. So this route's `meta` carries exactly two keys: the `limit` it honoured, and `nextCursor` — the encoded bookmark, or a JSON `null` on the last page. The `null` is written into the anonymous object on purpose: clients check one key and learn "no more pages" the same way on every page. That is the trade, stated plainly: cursors give you correct "next, next, next", which is exactly what a kitchen screen needs; offset gives you "page $9$ of $12$", which suits a menu that rarely changes.

One guard note, carried honestly: this route is a `GET`, and the staff guard from Middleware passes reads, refusing only writes without the key — so the kitchen list is readable by anyone who can reach the app, the same standing fact the summary route lives with. The who-can-do-what arc replaces the stand-in guard wholesale; until then, know that this screen is open.

```bash
curl -s "http://localhost:<printed-port>/orders?status=pending&limit=2"
# { "data": [ ...2 orders... ], "meta": { "limit": 2, "nextCursor": "eyJpZCI6Mn0" } }
curl -s "http://localhost:<printed-port>/orders?status=pending&limit=2&cursor=eyJpZCI6MjB9"
curl -s "http://localhost:<printed-port>/orders?cursor=garbage"     # 400, problem on cursor
```

**Done when** paging pending orders at limit $2$ walks ids $1$, $2$, then continues after the returned bookmark with no repeat, a tampered cursor answers $400$ before any SQL, and the last page's `nextCursor` is `null` with no `total` claimed anywhere.

## Step 5: indexes, so it stays fast
<!-- bite: fe133fd6-18ad-4c15-9cbf-efa623d61edf -->

A filter or sort with no index makes Postgres read the whole table. At $45$ rows you will not notice. At $500{,}000$ you will — Indexes and Query Plans $1$ proves it with plans. The next migration number is derived from this subject's own sequence: migrations $001$–$003$ stand applied, the folder's next number is $3 + 1 = 4$, and `004_listing_indexes.sql` carries both indexes below — applied files stay untouched, always:

```sql
CREATE INDEX orders_status_id_idx ON orders (status, id);
CREATE INDEX dishes_price_idx ON dishes (price_naira, id);
```

Both match a real query exactly. The kitchen's: filter by `status` equality, then walk in `id` order from the bookmark — Postgres jumps to the pending section at the bookmark id and reads the next $21$ entries. The menu's: filter and sort by price, with `id` as the tie-breaker Listing $1$ appended. Both are added here on shape, at development-table size, through the runner's ordinary transaction — and both are judged by counting in Indexes and Query Plans $2$, where one of them earns a harder look. (The `ILIKE '%egusi%'` search still cannot use an ordinary index, because the match can start anywhere in the name. For a menu of $3$ dishes that is fine; part $2$ of this indexes arc tries the trigram answer and decides by counting.)

`dotnet run -- --migrate` applies exactly $1$ pending file ($4$ on disk minus $3$ recorded).

**Done when** migration $004$ stands applied once, `\d orders` shows `orders_status_id_idx`, and the derivation $3 + 1 = 4$ can be said before the file is opened.

## Worked example 1: the skipped order, counted
<!-- bite: e22d76a5-ff3c-4053-a9bc-cf449c423288 -->

$45$ pending orders, oldest first, $20$ per page; order $7$ is marked ready after page $1$ is served. One operation per line:

$$\begin{aligned}
\text{pending after order 7 leaves} &= 45 - 1 = 44 &&\text{the list the cook now pages} \\
\text{offset page 2 skips} &= 20 &&\text{skip 20, take 20, as always} \\
\text{20th pending order now} &= 21 &&\text{order 21 moved up into the seen twenty} \\
\text{offset page 2 first} &= \mathbf{22} &&\text{order 21 sits behind the skip: never cooked} \\
\text{cursor page 2 first} &= \mathbf{21} &&\text{after bookmark 20, order 7's leaving changes nothing} \\
\text{cursor fetches} &= 21,\ 21,\ 5 &&\text{limit + 1 each time; the short fetch ends the walk}
\end{aligned}$$

The diagram script walks both traces over the literal list and asserts these numbers — offset first $22$, cursor first $21$, fetches $21$, $21$, $5$, bookmarks $20$ then $40$, all $45$ orders seen exactly once by cursor — before drawing.

## Seeing the counts so far
<!-- bite: e940b2f8-040b-4bf9-91cb-03b19419ac28 -->

The pin's road across the batch, arriving at this lesson's step: $15$ held through Listing $1$, $16$ here.

![The operation pin across batch 4: listing rewrites the menu read in place so the pin holds at 15, the kitchen list route is one new read taking it to 16, and reading plans and dropping an index declare no operations](../../../images/aspnet4-pin-counts.svg)

## Worked example 2: the pin, joined by one route
<!-- bite: c214e078-81e9-43fa-9037-c550a7b11403 -->

One operation is genuinely new here — `GET /orders` has never existed on this main track — so the pin moves, counted aloud instead of assumed:

$$\begin{aligned}
\text{pin} &= 15 + 1 &&\text{GET /orders joins the reads} \\
\text{reads} &= 7 + 1 = 8 &&\text{the kitchen list is the eighth read} \\
\text{writes} &= \mathbf{8} &&\text{unchanged} \\
\text{pin} &= \mathbf{16} &&\text{200 thirteen times, 201 twice, 204 once} \\
\text{files} &= 24 + 2 = \mathbf{26} &&\text{ListOrdersQuery.cs and migration 004} \\
\text{migrations} &= 3 + 1 = \mathbf{4} &&\text{004 derived: next number after 003}
\end{aligned}$$

## The C# in this lesson
<!-- bite: fa8cdf1f-cf06-47d6-8fc4-52ea6e83f4ae -->

1. **`Convert.ToBase64String(...).Replace('+', '-').Replace('/', '_').TrimEnd('=')`**: Hand-rolled base64url — the standard spelling with its two URL-hostile letters swapped and padding trimmed. The decoder reverses all three moves before `FromBase64String` sees the text.
2. **`catch (AppError) { throw; } catch (Exception) { ... }`**: The tested refusal (a well-formed base64 carrying a wrong shape) travels as itself; every other decoding failure — bad alphabet, wrong padding — becomes the same polite $400$. The client hears one sentence either way.
3. **`items[^1]`**: The last item, by index-from-end. `^1` is the final position however long the list is — and the list is never empty here, because `hasMore` already proved $21$ rows arrived.
4. **`rows.Take(query.Limit)`**: The fetched $21$th row is dropped by simply not sending it — LINQ's take reads as the trim it is.
5. **A `null` inside an anonymous `meta` object**: `nextCursor = page.Next?.Encode()` writes a JSON `null` on the last page with no map-kind negotiation — the documented end-of-list signal stays one key deep.

## Common pitfalls and traps
<!-- bite: 188b724c-330e-4b83-82b4-cd3ba80bad27 -->

1. **Offset pagination on a list that changes all the time.** Items get skipped or repeated — step $1$'s trace is the whole argument. Use a cursor.
2. **Cursors that leak or can be forged into something harmful.** Decode and validate them like any other input; a tampered cursor is a $400$, never a query.
3. **A cursor less precise than its column.** A time copied through a narrower type repeats its last row on every page. This subject's integer key cannot drift — which is step $2$'s purchase, stated so the trap is recognised when a time key returns.
4. **Filters with no index.** Fast on your laptop, slow in production. Add an index with the filter, as step $5$ does.
5. **Printing a `total` the bookmark list cannot honour.** A count fetched per page costs a read of the matching set and is stale on arrival. `nextCursor: null` is the honest end-of-list signal.
6. **Widening the status check without a migration.** `status=collected` is refused here because migration $002$'s table check allows only the pair. A third status word arrives by a new numbered migration first, then by widening this door — never the reverse.

## Check your understanding
<!-- bite: 9ee77feb-4dab-472d-9238-0db9b025ccb3 -->

Try each one before you open the answer.

1. <!-- q: open id="07f91a0f" -->
   Why does the kitchen use a cursor while the menu uses page numbers?

   <details><summary>Answer</summary>

   Orders change all the time (new ones arrive, old ones are marked ready), so page numbers would skip or repeat orders. A cursor marks a real position in the list. The menu rarely changes, and customers like "page $2$ of $3$".

   </details>

2. <!-- q: mcq id="2976f9a0" -->
   Why does `ListOldestFirstAsync` fetch `limit + 1` rows?

   - [x] To know whether there is a next page without running a count
   - [ ] To make up for a row Postgres might lose
   - [ ] So the first row can be the cursor
   - [ ] Because `LIMIT` starts counting at zero

   <details><summary>Answer</summary>

   If the extra row exists, there is another page; we drop it and use the last kept order as the bookmark. No count query needed — which is also why `meta` carries no `total`.

   </details>

3. <!-- q: exact id="63be642e" answer="22" -->
   The kitchen has pending orders $1$ to $45$, oldest first, $20$ per page. The cook loads page $1$ (orders $1$–$20$). Then order $7$ is marked ready. With offset pagination (skip $20$, take $20$), which order is first on page $2$?

   <details><summary>Answer</summary>

   Order $\mathbf{22}$. With order $7$ gone, order $21$ moved up into the first twenty, which the cook has already seen, so it is skipped — step $1$'s trace, counted in worked example $1$.

   </details>

4. <!-- q: exact id="e14de133" answer="21" -->
   Same kitchen, but with a cursor: page $2$ asks for orders after order $20$. Which order comes first?

   <details><summary>Answer</summary>

   Order $\mathbf{21}$. The bookmark is a real position, so removing order $7$ behind it changes nothing.

   </details>

5. <!-- q: gap id="fc05fe47" answers="id" -->
   This subject's cursor key is `___`, because `Order` carries it on every row and identity ids grow in insertion order.

   <details><summary>Answer</summary>

   `id` — the keyset of step $2$. Its honesty is also its limit: it orders by id and by nothing else, so time-windowed screens wait until `CreatedAt` is modelled.

   </details>

6. <!-- q: open id="b6521c28" -->
   A client sends `GET /orders?cursor=garbage`. What happens, and at which line is it decided?

   <details><summary>Answer</summary>

   A $400$ naming the `cursor` problem, before any SQL runs. `ListOrdersQuery.Parse` calls `OrderCursor.Decode`, whose every failure path — undecodable text, wrong shape, non-positive id — throws the one `BadCursor` app error: "The cursor is not valid. Start again from the first page."

   </details>

## Check your understanding: worked problems
<!-- bite: cb373759-d786-4ce9-8cd3-91612f61b8d8 -->

1. <!-- q: exact id="7ba85d12" answer="27" -->
   $60$ orders stand pending, oldest first, $25$ per page. The cook loads page $1$ (orders $1$–$25$), then order $9$ is marked ready. With offset pagination, which order starts page $2$?

   <details><summary>Answer</summary>

   Order $\mathbf{27}$. One operation per line: the pending list loses $9$, so order $26$ becomes the $25$th pending order — inside the seen twenty-five; skip $25$ therefore lands on order $27$, and order $26$ is the skipped one.

   </details>

2. <!-- q: exact id="e4f5dc6c" answer="26" -->
   Same $60$ pending orders and the same page $1$ at $25$ per page, but paged by cursor after order $25$. Which order starts page $2$?

   <details><summary>Answer</summary>

   Order $\mathbf{26}$. The bookmark is the value $25$ itself; removing order $9$ behind it moves nothing ahead of it. The fetch asks for $26$ rows and sends $25$, bookmarking order $50$.

   </details>

3. <!-- q: exact id="68bf7597" answer="16" accept="sixteen" -->
   The pin stands at $15$ ($7$ reads, $8$ writes). This lesson adds `GET /orders` and nothing else. Re-derive the pin, the read count, and (from $24$ files) the file count.

   <details><summary>Answer</summary>

   Pin $15 + 1 = 16$: reads $7 + 1 = 8$, writes $8$; statuses $200$ thirteen times, $201$ twice, $204$ once. Files $24 + 2 = 26$ — `ListOrdersQuery.cs` and migration $004$. Migrations $3 + 1 = 4$.

   </details>

4. <!-- q: exact id="7a4e3a6a" answer="5" accept="five" -->
   A cursor walk at `limit=21` fetches $22$ rows on its first two pages. On the last page it fetches $5$ rows. How many items does the last page send, and what is `nextCursor`?

   <details><summary>Answer</summary>

   It sends all $\mathbf{5}$, and `nextCursor` is `null`. The fetch asked for one more than the limit; only $5$ arrived, under the $21$ sent-cap, so there is no extra row to prove another page exists — the short fetch is the end signal, with no count query run.

   </details>

## Practice — independent task
<!-- bite: 1a3f9d46-6023-4441-a331-e4bffc6da6f4 -->

1. Give `GET /orders` a direction the kitchen's "recent orders" screen wants: newest first. The cursor condition flips with the order — `id < @afterId`, `ORDER BY id DESC` — parsed at the same door, in `ListOrdersQuery`. Make both directions work, with the bookmark still one opaque integer.
2. Add `fields` to `GET /orders`, following Listing $1$'s field selection for orders.

**Done when** paging pending orders newest first, while marking some of them ready in another terminal, never skips or repeats an order; a tampered cursor still answers $400$ in both directions; and `fields=id,status` works on orders.

## Your project so far
<!-- bite: 658f137e-a9db-43ca-8690-34cfe7ffc4d5 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── migrations/
    │   └── 004_listing_indexes.sql   ← NEW: (status, id) for the kitchen, (price_naira, id) for the menu
    └── Features/
        └── Orders/
            ├── ListOrdersQuery.cs    ← NEW: OrderCursor codec, ListOrdersQuery.Parse, CursorPage
            ├── OrdersRepository.cs   ← + ListOldestFirstAsync: null-or binds, LIMIT limit+1
            ├── OrdersService.cs      ← + listOldestFirst pass-through
            └── OrdersEndpoints.cs    ← + GET /orders: meta { limit, nextCursor }
```

Files $24 + 2 = 26$, migrations $3 + 1 = 4$, pin $15 + 1 = 16$ — the counts worked example $2$ derives. The menu keeps its page numbers; the kitchen walks by id. Different lists, different jobs.

## Tradeoffs, limits and extensions
<!-- bite: de00f71e-b08f-4e4a-8512-eccb88810f02 -->

The id-keyset was chosen over the `(created_at, id)` pair for this subject's present records, with the alternative and its revisit trigger on the record in step $2$: modelling `CreatedAt` on `Order` (then `OrderColumns`, then the pair comparison) buys time-ordered screens and costs a precision conversation the integer key never has. Named limits: the cursor pages id order only, so a time-windowed or price-ordered kitchen view is future work, not a parameter; there is no `total` and no jump-to-page on this route, deliberately; and the route is a read the stand-in guard passes, to be closed by the who-can-do-what arc. The price index rides along in migration $004$ on shape alone — Indexes and Query Plans $2$ counts its earnings and judges it by number, not by this lesson's hope.

## Before moving on
<!-- bite: 66de3a62-47bf-45f6-b150-fdbfe980d0f9 -->

Mama Put's lists are now safe and predictable: pages for the menu, bookmarks for the kitchen, and filters, search, sorting and field selection that the client controls but can never turn into SQL. But "fast with the right index" is a promise made at $45$ orders. Nobody has seen an index earn anything, or what happens without one.

**Next:** [[backend/frameworks/aspnet-core/03-designing-the-api-properly/021-indexes-and-query-plans-1|021 — Indexes and Query Plans 1: Reading Mama Put's Plans]]. Half a million test orders, and Postgres's own account of how it answers the kitchen.

## Related
<!-- bite: 79baee42-dfed-4a21-9418-a79476ded2fb -->

- [[backend/frameworks/express/03-designing-the-api-properly/018-listing-2|Listing 2 in Express]] — the same kitchen walk, with a time-pair bookmark and a narrowed column
- [[databases/index|Databases]] — indexes, and why keyset pagination is fast
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/019-listing-1|019 — Listing 1]] — the offset contract this lesson breaks on purpose

## About this lesson
<!-- bite: 74de9a92-88e3-4187-b2e4-7d1747369e34 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the base64url codec, `ListOrdersQuery.Parse` refusals, the null-or statement through Dapper, and every HTTP answer are what they should do, modelled in `scripts/diagrams/aspnet_batch4.py` (offset page $2$ starting at $22$; cursor fetches $21$, $21$, $5$ with bookmarks $20$ and $40$, all $45$ seen once each; pin $15 + 1 = 16$; files $24 + 2 = 26$; migrations $4$) — asserted there before drawing, not observed framework behaviour. LIVE entry $170$ queues the codec's round-trip, the tampered-cursor refusal's arrival point, and the `null` `nextCursor` serialisation among its first checks.
- **Scratch-verified (SQL):** the offset-versus-cursor trace exactly as narrated was run on the labelled scratch PostgreSQL (verification image `postgres:16-alpine`; the lesson pins no tag) over $45$ generated pending orders: page $1$ spanned ids $1$–$20$, after order $7$ was marked ready the offset page started at $22$ while the id-cursor page started at $21$ fetching $21$ rows and the final cursor page fetched $5$ (`41`–$45$); and migration `004_listing_indexes.sql` exactly as printed was applied verbatim in one transaction on the same scratch tables built from migrations $001$–$003$. The database half observed; the C# half modelled above.
- **Level:** Intermediate. Lesson $020$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $2$ of $2$ on listing — where offset pagination breaks, an id-keyset cursor decided aloud against the time-pair alternative, honest cursor `meta` with no total, and migration $004$'s indexes.
- **Sources:** this stub's topic list (where page numbers skip orders, cursor pagination), the subject list line for $020$, the Express and Spring Boot Listing $2$ lessons read for this batch, and lessons $013$–$019$ here for the null-or statement, the status pair and the contract extended — with divergences pinned in the open: an integer id bookmark where the siblings carry `(created_at, id)`, because `Order` models no created time yet (with the limit and its revisit trigger stated in step $2$), the two-word status door migration $002$ built, and `nextCursor` as an anonymous-object `null` where Spring needed a map that permits one.
