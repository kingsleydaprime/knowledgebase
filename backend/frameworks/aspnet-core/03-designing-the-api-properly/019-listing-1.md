---
id: 1e970cd2-f4c4-4a6b-8242-9bdfdbb7fe10
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages

**These five are the ways a client asks for part of a list instead of all of it: pagination gives it a page at a time, filtering keeps only matching items, searching matches by text, sorting chooses the order, and field selection chooses which fields of each item come back.**

## Before you start
<!-- bite: c30dfa1c-8e9d-4e3d-b482-85d80c2a0cdb -->

You should have the transactional rules and the $30$-plate kitchen limit from [[backend/frameworks/aspnet-core/02-the-core-backend/018-transactions-and-isolation-2|018 — Transactions and Isolation 2]], with the pin at $15$ operations, $22$ files, and migrations $001$–$003$ applied.

After this lesson you will be able to:

1. Write down a list's query parameters as a contract before any code.
2. Turn filter, search, sort and field query parameters into parameterised Dapper statements without ever letting the client write SQL.
3. Page through the menu with offset pagination, with the paging information travelling in `meta`.

## What pagination, filtering, searching, sorting and field selection are
<!-- bite: 7c7027f8-3e96-43e4-9033-98a55bc9bdaf -->

Mama Put's data lives in Postgres now, but `GET /menu` still sends every dish at once. So how does a client ask for only part of a list — the cheap rice dishes, sorted, $20$ at a time — without ever writing SQL itself? Every one of those wishes is already familiar: scrolling a shop's products $20$ at a time, ticking "under ₦$2{,}000$", typing "egusi" in a search box, choosing "cheapest first", asking for names and prices only on a slow phone.

This is part $1$ of $2$. Here we build all five for the menu, with page numbers. Part $2$ shows where page numbers break on the kitchen's list, and builds a bookmark instead.

## Think of it like this
<!-- bite: 9b7b658d-4a9a-449c-8d90-d9bfa6dc1f3c -->

Mama's notebook now has hundreds of pages of orders. When the kitchen asks "what's next?", she does not read the whole book. She opens to where they stopped and reads the next $20$ (**pagination**). "Only the pending ones" — she skips the rest (**filtering**). "Anyone who ordered egusi?" — she runs her finger down looking for the word (**searching**). "Oldest first" — she reads from the top (**sorting**). And if they only need the dish name and quantity, she does not read out anything else (**field selection**).

**Where the picture stops working.** Mama can say "we stopped at page $12$". With a list that keeps growing at the top, page $12$ is not the same page five minutes later. That is why the kitchen needs a bookmark, not a page number. We build both, in that order.

## Where we stopped
<!-- bite: 25aeee3f-6f57-414c-b51a-008a7cdfe271 -->

Transactions and Isolation $2$ ended with orders keeping the kitchen limit even at the lunch rush — and every list still sending whole sets. Here is what different people actually want from those lists:

1. **The kitchen screen**: pending orders, oldest first, $20$ at a time — and it must never skip or repeat an order while new ones keep arriving. (That one is part $2$'s whole subject.)
2. **A customer on the phone app**: rice dishes, under ₦$2{,}000$, cheapest first.
3. **Someone searching**: "egusi".
4. **A slow phone on bad network**: only each dish's name and price, nothing else.

Remember the rule from Routing: a path parameter says which thing, a query parameter says how you want it. All four wishes are "how", so all four are query parameters on existing routes — `GET /menu` here, and `GET /orders` in part $2$. Search stays a parameter (`q`) on `GET /menu`, not a route of its own: no new operation is declared for it, and the pin derivation in worked example $1$ counts exactly that.

## Terms used in this lesson
<!-- bite: da56e981-7857-4efe-a116-6aebf18eed4e -->

1. **Pagination**: This is splitting a long list into pages and returning one page per request.
2. **Limit**: This is how many items one page holds. The client chooses, within a maximum we set.
3. **Offset pagination**: This is also called **page-number pagination**. The client says "page $3$" and we skip the first $(3 - 1) \times \text{limit}$ items. Easy to understand, and it lets you jump to any page.
4. **Filter**: This is a condition that keeps only some items, like `available=true` or `maxPrice=2000`.
5. **Search**: This is matching items by text the user typed, like `q=egusi`.
6. **Sort**: This is the order items come back in, like `sort=-priceNaira` (a minus sign means highest first).
7. **Field selection**: This is also called **sparse fieldsets**. The client lists the fields it wants, like `fields=id,name,priceNaira`, and gets only those.
8. **Allow-list**: This is a fixed list of values we accept. Sort fields and selectable fields come from allow-lists, never straight from the client.

## Step 1: decide the query parameters
<!-- bite: cc909feb-7a44-49c0-91dd-87d866c40451 -->

Write them down first, as a contract, before any code. For the menu, this lesson builds:

| Parameter | Example | Meaning |
|---|---|---|
| `page` | `page=2` | which page ($1$-based) |
| `limit` | `limit=20` | items per page, $1$–$100$, default $20$ |
| `available` | `available=true` | only dishes Mama is selling now |
| `minPrice`, `maxPrice` | `maxPrice=2000` | price range in naira |
| `q` | `q=egusi` | search dish names |
| `sort` | `sort=priceNaira,-name` | comma-separated, `-` means descending |
| `fields` | `fields=id,name,priceNaira` | only these fields |

Orders get their own contract in part $2$ (a status filter and a cursor instead of a page) — the shape of the parameters is deliberately the same, so the two lists read alike.

The answer keeps the `{ data, meta }` envelope from Errors and Structured Responses $2$, now carrying real paging facts beside `data`:

```json
{
  "data": [ { "id": 2, "name": "Beans and plantain", "priceNaira": 1200 } ],
  "meta": { "page": 1, "limit": 20, "total": 37, "totalPages": 2 }
}
```

`meta` was always a map beside `data`; this lesson widens what lives in it. Ids stay JSON numbers, as on the records — the siblings spell them as text because their languages' numbers cannot hold every database id.

**Done when** the seven parameters and the four `meta` keys can be recited, and search is written down as a parameter on `GET /menu` — $0$ new routes promised for it.

## Step 2: validate the menu's query
<!-- bite: d5df5d3f-703c-4c3a-8783-cb279cde493a -->

Everything in a query string is text, and any of it could be nonsense. This subject's door has two halves, and this lesson uses both in their proper places: **scalar ranges as attributes on a query record**, checked by the existing `InputValidator` exactly as body records are checked, and **allow-list parsing in a factory** for the two parameters that are secretly lists (`sort`, `fields`), which no scalar attribute can express.

`Features/Menu/ListMenuQuery.cs` — a new file, holding the query record, the sort record, and the parsing door:

```csharp
using System.ComponentModel.DataAnnotations;
using MamaPutApi.Shared;

namespace MamaPutApi.Features.Menu;

public sealed record SortSpec(string Field, bool Descending);

public sealed record ListMenuQuery(
    [property: Range(1, 10000, ErrorMessage = "page must be 1 to 10000")]
    int Page,
    [property: Range(1, 100, ErrorMessage = "limit must be 1 to 100")]
    int Limit,
    bool? Available,
    [property: Range(0, int.MaxValue, ErrorMessage = "minPrice must be 0 or more")]
    int? MinPrice,
    [property: Range(0, int.MaxValue, ErrorMessage = "maxPrice must be 0 or more")]
    int? MaxPrice,
    [property: StringLength(50, MinimumLength = 1, ErrorMessage = "q must be 1 to 50 characters")]
    string? Q,
    List<SortSpec> Sort,
    List<string> Fields)
{
    private static readonly string[] SortFields = ["name", "priceNaira"];
    private static readonly string[] DishFields =
        ["id", "name", "priceNaira", "available", "portionsLeft"];

    public static ListMenuQuery Parse(int page, int limit, bool? available, int? minPrice,
        int? maxPrice, string? q, string? sort, string? fields)
    {
        if (minPrice is not null && maxPrice is not null && minPrice > maxPrice)
        {
            throw AppError.InvalidRequest(
                [new InputProblem("minPrice", "minPrice can't be more than maxPrice")]);
        }
        var search = string.IsNullOrWhiteSpace(q) ? null : q.Trim();
        return new ListMenuQuery(page, limit, available, minPrice, maxPrice, search,
            ParseSort(sort), ParseFields(fields));
    }

    private static List<SortSpec> ParseSort(string? sort)
    {
        if (string.IsNullOrWhiteSpace(sort)) return [new SortSpec("name", false)];
        if (sort.Length > 200)
        {
            throw AppError.InvalidRequest([new InputProblem("sort", "sort is too long")]);
        }
        return sort.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
            .Select(part =>
            {
                var field = part.StartsWith('-') ? part[1..] : part;
                if (!SortFields.Contains(field))
                {
                    throw AppError.InvalidRequest([new InputProblem("sort",
                        $"sort can only use: {string.Join(", ", SortFields)}")]);
                }
                return new SortSpec(field, part.StartsWith('-'));
            })
            .ToList();
    }

    private static List<string> ParseFields(string? fields)
    {
        if (string.IsNullOrWhiteSpace(fields)) return [];
        if (fields.Length > 200)
        {
            throw AppError.InvalidRequest([new InputProblem("fields", "fields is too long")]);
        }
        var parts = fields.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        foreach (var part in parts)
        {
            if (!DishFields.Contains(part))
            {
                throw AppError.InvalidRequest([new InputProblem("fields",
                    $"fields can only use: {string.Join(", ", DishFields)}")]);
            }
        }
        return parts.ToList();
    }
}
```

## Step 2: reading the door
<!-- bite: 14c3cd11-aaef-40b6-a512-650e7a940508 -->

The rule in both parsers is the same: **checked, or it does not exist** — a word outside its allow-list is refused before a `SortSpec` or a field list is made, and a text parameter longer than $200$ characters is refused before splitting. Take the pieces slowly:

1. **The caps are protection, not decoration.** Without `limit` capped at $100$, one client sends `limit=1000000` and the server builds a million-item answer. `page` caps at $10{,}000$ likewise — refusing a far-out page beats computing its $200{,}000$-row offset.
2. **`sort=password` never becomes a query.** The stripped word is checked against `SortFields` and refused $400$ `invalid-request` with the allowed words named — before any SQL exists. The client chooses which of our words to use, never words of its own.
3. **A blank part is dropped, not refused.** `fields=name,,priceNaira` and a trailing comma are client warts, not attacks — `RemoveEmptyEntries` swallows them, as in the siblings.
4. **The `minPrice`/`maxPrice` relation lives in the factory**, because it relates two parameters; a range attribute on one record field cannot say it alone. Saying so beats silently returning nothing.
5. **Sortable words are `name` and `priceNaira` only.** The siblings also allow `createdAt`; `Dish` carries no created time yet (lesson $013$'s named limit), so dish time order waits until a lesson models it — then widens this list in one place.

Binding note: `available=maybe` never reaches `Parse` — text that cannot become a `bool?` is refused at door $2$ (lesson $011$'s residue), its exact body a LIVE $170$ check. The contract here is `true` or `false`.

**Done when** `sort=password`, `minPrice=3000&maxPrice=1000` and `limit=0` each predict a $400$ `invalid-request` from a named line, and `fields=name,,priceNaira` predicts a clean parse.

## Step 3: safe SQL in the menu repository
<!-- bite: 1fa5cb61-e662-44c4-bad6-2b5c0b68b01b -->

`IMenuRepository` grows an overload — the existing `ListAsync(bool? available)` stays, because specials and the duplicate-name check still want the whole menu, and overloading by parameter type keeps both contracts explicit. The page it hands back rides in a new `Shared/Page.cs`:

```csharp
namespace MamaPutApi.Shared;

public sealed record Page<T>(List<T> Items, long Total);
```

In `PostgresMenuRepository` the statement is built from named parameters and our own constants — lesson $013$'s injection rule, grown up:

```csharp
private static readonly Dictionary<string, string> SortColumns = new()
{
    ["name"] = "name",
    ["priceNaira"] = "price_naira",
};

private static string EscapeLike(string text) =>
    text.Replace("\\", "\\\\").Replace("%", "\\%").Replace("_", "\\_");

public async Task<Page<Dish>> ListAsync(ListMenuQuery query)
{
    var parameters = new DynamicParameters();
    var where = new List<string>();
    if (query.Available is not null) { where.Add("available = @available"); parameters.Add("available", query.Available); }
    if (query.MinPrice is not null) { where.Add("price_naira >= @minPrice"); parameters.Add("minPrice", query.MinPrice); }
    if (query.MaxPrice is not null) { where.Add("price_naira <= @maxPrice"); parameters.Add("maxPrice", query.MaxPrice); }
    if (query.Q is not null) { where.Add("name ILIKE @q"); parameters.Add("q", "%" + EscapeLike(query.Q) + "%"); }
    var whereSql = where.Count == 0 ? "" : "WHERE " + string.Join(" AND ", where);

    var orderSql = string.Join(", ", query.Sort.Select(s =>
        $"{SortColumns[s.Field]} {(s.Descending ? "DESC" : "ASC")}")) + ", id ASC";
    parameters.Add("limit", query.Limit);
    parameters.Add("offset", (query.Page - 1) * query.Limit);

    await using var connection = new NpgsqlConnection(_connectionString);
    await connection.OpenAsync();
    var rows = await connection.QueryAsync<DishRow>(
        "SELECT " + DishColumns + ", count(*) OVER () AS Total FROM dishes " + whereSql +
        " ORDER BY " + orderSql + " LIMIT @limit OFFSET @offset", parameters);
    var items = rows.Select(r => r.ToDish()).ToList();
    var total = items.Count > 0
        ? rows[0].Total
        : await connection.QueryFirstAsync<long>(
            "SELECT count(*) FROM dishes " + whereSql, parameters);
    return new Page<Dish>(items, total);
}
```

with the row shape and its conversion beside it, in the same file:

```csharp
private sealed record DishRow(int Id, string Name, int PriceNaira, bool Available,
    int PortionsLeft, long Total)
{
    public Dish ToDish() => new(Id, Name, PriceNaira, Available, PortionsLeft);
}
```

## Step 3: reading the statement
<!-- bite: 8011a47e-6937-4a98-9bab-6fc69da71408 -->

Read the method with lesson $013$'s two rules in mind:

1. **Every value travels behind a placeholder.** `maxPrice`, the search text, the limit and the offset are `@` parameters in a `DynamicParameters` bag filled only for the filters actually present — the client's bytes never touch the SQL text.
2. **Every column name comes from our own constant.** The sort word the client sent was checked in step $2$; `SortColumns` then translates it to a column name we wrote. The direction word likewise comes from our own `bool`. `ORDER BY` built from request text would be injection; `ORDER BY` built from a checked lookup is not. The one concatenated piece that is not a value lookup is `DishColumns`, lesson $013$'s compile-time constant, plus `whereSql` and `orderSql` assembled only from our own fragments.

Three smaller things. **`ILIKE`** is Postgres's case-insensitive "contains": `%egusi%` matches "Pounded yam and egusi". But `%` and `_` are wildcards inside `LIKE`, so an unescaped search for `100%` would match far too much — `EscapeLike` backslashes them, backslash first or you would escape your own escapes. **The `id ASC` tie-breaker** ends every `ORDER BY`: two dishes at the same price may come back in any order Postgres pleases, and without a decided final key a dish can appear on page $1$ and page $2$, or on neither. **`count(*) OVER ()`** returns the matching total on every row in the same query — no second count on the happy path. The fallback count matters: a page past the end must still answer the true `total`, or `totalPages` lies exactly when a client scrolls too far — and it runs only when the page came back empty.

The EF repository built in lesson $016$ gains the same overload — filtering composed before materialising, lesson $016$'s rule — and stays registered nowhere: the listing queries of this arc run over Dapper unless a lesson argues otherwise aloud, and none does. The test fake gains the overload's stub and nothing else. `MenuService.ListAsync(query)` is a pass-through.

**Done when** every value in the built statement can be traced to a placeholder, every column name to `SortColumns` or `DishColumns`, and an empty page still predicts the true total.

## Step 4: the endpoint, its meta, and field selection
<!-- bite: 5e8ab914-a606-48e4-95b5-d3dbb591ce06 -->

The route parses, validates, asks, and answers. Field selection happens here, in the endpoint — a presentation decision (what this answer carries), not a storage one, so the repository still reads whole rows:

```csharp
menu.MapGet("/", async (MenuService svc,
    int page = 1, int limit = 20, bool? available = null,
    int? minPrice = null, int? maxPrice = null,
    string? q = null, string? sort = null, string? fields = null) =>
{
    var query = ListMenuQuery.Parse(page, limit, available, minPrice, maxPrice, q, sort, fields);
    InputValidator.Validate(query);
    var result = await svc.ListAsync(query);
    var data = result.Items.Select(dish => Pick(dish, query.Fields)).ToList();
    var totalPages = (int)((result.Total + limit - 1) / limit);
    return Results.Ok(new
    {
        data,
        meta = new { page, limit, total = result.Total, totalPages },
    });
});

private static object Pick(Dish dish, List<string> fields)
{
    if (fields.Count == 0) return dish;
    var picked = new Dictionary<string, object?>();
    picked["id"] = dish.Id;
    foreach (var field in fields)
    {
        switch (field)
        {
            case "name": picked["name"] = dish.Name; break;
            case "priceNaira": picked["priceNaira"] = dish.PriceNaira; break;
            case "available": picked["available"] = dish.Available; break;
            case "portionsLeft": picked["portionsLeft"] = dish.PortionsLeft; break;
        }
    }
    return picked;
}
```

`GET /menu?fields=name,priceNaira` now answers `{"id":1,"name":"Jollof rice","priceNaira":1500}` for each dish. `id` is always kept, because a client can do little with an item it cannot point back to — and the `switch` is exhaustive over the allow-list by construction, so a new dish field joins `ListMenuQuery`'s field list, the record, and this switch in the same change or not at all.

Is this saving the database any work? No — whole rows are read and fields dropped at the end. For a dish with five small fields that is fine. The saving is in what travels over the network to a slow phone. If one field were huge (a long description, a photo), you would also leave it out of the `SELECT`. And if clients choosing exactly the fields they want is the main thing your API does, that is GraphQL's whole idea — a later arc.

```bash
curl -s "http://localhost:<printed-port>/menu?maxPrice=2000&sort=priceNaira&limit=2"
curl -s "http://localhost:<printed-port>/menu?q=EGUSI"
curl -s "http://localhost:<printed-port>/menu?sort=password"     # 400 invalid-request, not a query
```

**Done when** the three curls predict their verdicts — a capped, sorted page; a case-insensitive match; a $400$ before any SQL — and `meta` carries the four keys on every page, empty ones included.

## Seeing the contract
<!-- bite: 55079d5d-f197-4df8-88ff-68daa4ed3b9e -->

The whole path of a list request, from query text to the enveloped answer.

![The menu listing contract: query text is coerced and checked at the door, values travel as Dapper parameters and column names come from our own constant, and the answer carries its paging facts in meta beside data, with 37 dishes at 20 a page giving offsets 0 and 20 and pages of 20 and 17](../../../images/aspnet4-listing-contract.svg)

## Worked example 1: the pin and the files, held
<!-- bite: b2e9df58-2109-441b-954a-30c6fc06bf38 -->

Listing rewrites an existing read; it declares no routes. Counted the lesson-$006$ way (root, feature, shared; the test project excluded), one operation per line:

$$\begin{aligned}
\text{files} &= 22 + 2 &&\text{ListMenuQuery.cs and Shared/Page.cs join} \\
\text{files} &= \mathbf{24} &&\text{twenty-four files on the main track} \\
\text{migrations} &= 3 + 0 = \mathbf{3} &&\text{no schema change carries a query contract} \\
\text{operations} &= 15 + 0 &&\text{GET /menu rewritten in place, search a parameter} \\
\text{reads} &= \mathbf{7} &&\text{unchanged} \\
\text{writes} &= \mathbf{8} &&\text{unchanged} \\
\text{pin} &= \mathbf{15} &&\text{200 twelve times, 201 twice, 204 once}
\end{aligned}$$

The EF overload and the fake's stub grow existing files and move neither count that clients see. What moved is what one read can be asked for.

## Seeing the counts so far
<!-- bite: e9dd7dc5-7924-40ae-bc11-77ef4e2f0ed1 -->

The pin's road arriving at this lesson: $15$ held, because a rewritten read is not a new operation.

![The operation pin across batch 3: the main track stands at 8 operations through lesson 013, the orders trio promoted in 014 takes it to 11, 016 changes only files behind the seam, transactions 1 adds 3 operations for 14, and the batch restock in transactions 2 makes 15](../../../images/aspnet3-pin-counts.svg)

## Worked example 2: offsets and pages, counted
<!-- bite: 94bbf800-2514-4f3a-8d64-c164e0fe7aee -->

The contract's arithmetic, on the $37$-dish menu the picture models (the development seed holds $3$; the SQL shapes below were exercised on a $37$-row scratch table while writing). Formula first, then values, one operation per line:

$$\begin{aligned}
\text{totalPages} &= \left\lceil \frac{\text{total}}{\text{limit}} \right\rceil = \left\lceil \frac{37}{20} \right\rceil &&\text{the formula, then the values} \\
37 \div 20 &= 1.85 &&\text{divide} \\
\text{totalPages} &= \mathbf{2} &&\text{round up: twenty on page 1, seventeen on page 2} \\
\text{offset(page)} &= (\text{page} - 1) \times \text{limit} &&\text{the formula} \\
\text{offset}(2) &= (2 - 1) \times 20 = 20 &&\text{put the values in, subtract, multiply} \\
\text{offset}(3) &= (3 - 1) \times 20 = 40 &&\text{page 3 starts past all 37} \\
\text{rows on page 3} &= \mathbf{0} &&\text{but total still answers 37, by the fallback count}
\end{aligned}$$

The integer form the endpoint uses says the same thing without floating point: $(37 + 20 - 1) / 20 = 56 / 20 = 2$ — and an exact multiple stays honest: $(40 + 19) / 20 = 2$, not $3$. The diagram script asserts the page rows $(20, 17, 0)$ at offsets $(0, 20, 40)$ and the literal-percent escape before drawing.

## The C# in this lesson
<!-- bite: 061907bd-9df2-4b9d-a8fe-88138a9048ff -->

1. **`DynamicParameters`**: Dapper's named-parameter bag. `Add` is called only for bindings actually present, so optional filters cost nothing when absent — the named spelling of the placeholder discipline lesson $013$ taught with anonymous objects.
2. **Collection expressions** (`["name", "priceNaira"]`, `[new InputProblem(...)]`): A literal list written as a bracketed comma list, typed from the target. The throw's one-problem list reads as the list it is.
3. **`part[1..]`**: A range slice — everything from index $1$ onward. It is how a leading `-` comes off a sort word without a substring's length arithmetic.
4. **`StringSplitOptions.TrimEntries | RemoveEmptyEntries`**: Two flags, one `Split` call: parts trimmed, empties dropped. Trailing commas and double commas stop being a refusal case at the door.
5. **String interpolation into `ORDER BY`, from a dictionary**: `$"{SortColumns[s.Field]} ..."` pastes only words this file wrote, looked up by a field the door already checked. The interpolation is safe because its inputs are enumerated, walked through in step $3$.
6. **`count(*) OVER ()` read off a private row record**: The window total rides on every returned row; `DishRow.Total` parks it per row until the first row is read. The empty-page fallback is the same `WHERE` counted plainly.

## Common pitfalls and traps
<!-- bite: e0f7473c-0ff3-41ca-ae68-63600a201b49 -->

1. **No maximum `limit`.** One request for a million rows takes the server (and the page) down. Cap it at the door, as step $2$ does.
2. **No tie-breaker in `ORDER BY`.** Equal prices shuffle between pages; a dish appears twice or not at all. End every paginated sort with a unique column.
3. **Sort fields straight from the client.** `ORDER BY` built from request text is injection. Allow-list, then look up your own column name — step $3$'s two rules, unchanged since lesson $013$.
4. **Forgetting to escape `%` and `_` in searches.** The search "works" — it just matches wrongly, and only for the unlucky search terms.
5. **Trusting the window count on an empty page.** `count(*) OVER ()` rides on returned rows; zero rows means zero chances to read it. The fallback count is what keeps `total` honest past the end.
6. **A different list shape on each route.** Every list is `{ data, meta }` with the same meta keys, or clients write one parser per endpoint.

## Check your understanding
<!-- bite: d46c3a8f-e345-4c4b-9899-30833ddc3170 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7eb9910e" -->
   Why does Mama Put cap `limit` at $100$?

   - [x] To protect the server and database from one huge request
   - [ ] Because Postgres cannot return more than $100$ rows
   - [ ] Because JSON cannot hold more than $100$ items
   - [ ] To make clients page faster by force of habit

   <details><summary>Answer</summary>

   Without a cap, one request can ask for every row there is and tie up the server building the answer. The cap is a door decision (`Range(1, 100)` on the query record), enforced before any SQL runs.

   </details>

2. <!-- q: mcq id="b619bd31" -->
   A client sends `GET /menu?sort=-price_naira`. The allow-list holds `name` and `priceNaira`. What happens?

   - [x] $400$ `invalid-request`: `price_naira` is not on the allow-list, and nothing from the client reached the SQL
   - [ ] The menu comes back sorted by price, highest first
   - [ ] The menu comes back unsorted, with a warning header
   - [ ] $500$: Postgres rejects the column name

   <details><summary>Answer</summary>

   The client only ever uses the API's names; the database's names stay hidden behind `SortColumns`. The refusal happens in `ListMenuQuery.Parse`, before the repository is called — the sort word is checked against our list, never pasted.

   </details>

3. <!-- q: exact id="5a084b45" answer="60" -->
   With offset pagination and `limit=20`, how many rows does `page=4` skip (the `OFFSET`)?

   <details><summary>Answer</summary>

   $60$. One operation per line: $\text{offset} = (\text{page} - 1) \times \text{limit}$; $(4 - 1) \times 20$; $3 \times 20 = 60$. Page $1$ skips $0$, page $2$ skips $20$ — the offset is always one page-count behind the page number.

   </details>

4. <!-- q: exact id="8e7e7edf" answer="2" accept="two" -->
   The menu has $37$ matching dishes and the client asks for `limit=20`. What is `meta.totalPages`?

   <details><summary>Answer</summary>

   $2$. The formula: $\text{totalPages} = \lceil \text{total} / \text{limit} \rceil$; $37 / 20 = 1.85$; round up to $2$ — twenty on page $1$, seventeen on page $2$. The endpoint's integer form agrees: $(37 + 20 - 1) / 20 = 2$.

   </details>

5. <!-- q: gap id="8221ebdd" answers="id" -->
   Every paginated `ORDER BY` ends with `___ ASC` as the tie-breaker, so equal-priced dishes cannot shuffle between pages.

   <details><summary>Answer</summary>

   `id` — any unique column works; `id` is the one every table here already has. Without it, Postgres is free to reorder ties between requests.

   </details>

6. <!-- q: open id="bca76520" -->
   A client asks for `page=9` on a $3$-dish menu. Walk the answer: `data`, `total`, `totalPages` — and which line of repository code saves `total` from being $0$.

   <details><summary>Answer</summary>

   `data` is empty, `total` is $3$, `totalPages` is $1$. The window count has no row to ride on, so the repository's fallback `SELECT count(*)` with the same `WHERE` supplies the total — without it, `meta` would claim an empty menu that has three dishes.

   </details>

## Check your understanding: worked problems
<!-- bite: d95f6c44-bfc1-4f18-b1de-4560b27d16dc -->

1. <!-- q: exact id="2c34b18c" answer="30" -->
   A client pages a $41$-dish filtered menu at `limit=15`. What `OFFSET` does page $3$ use, and how many rows ride on it?

   <details><summary>Answer</summary>

   Offset $30$, carrying $11$ rows. One operation per line: $\text{offset} = (3 - 1) \times 15$; $2 \times 15 = 30$; rows left $41 - 30 = 11$, under the $15$ cap — so page $3$ is the last, holding $11$.

   </details>

2. <!-- q: exact id="9888e40b" answer="3" accept="three" -->
   A filtered menu has $41$ dishes. The client asks for `limit=20`. What is `meta.totalPages`?

   <details><summary>Answer</summary>

   $3$. The formula: $\text{totalPages} = \lceil 41 / 20 \rceil$; $41 / 20 = 2.05$; round up to $3$ — pages of $20$, $20$, and $1$. Integer form agrees: $(41 + 19) / 20 = 60 / 20 = 3$.

   </details>

3. <!-- q: exact id="70ec2cc1" answer="24" accept="twenty-four" -->
   Files stand at $22$ and the pin at $15$. This lesson adds `ListMenuQuery.cs` and `Shared/Page.cs`, rewrites `GET /menu` in place, and declares no new routes. State the file count and the pin.

   <details><summary>Answer</summary>

   Files $22 + 2 = 24$; pin $15 + 0 = 15$ — reads $7$, writes $8$, statuses $200$ twelve times, $201$ twice, $204$ once. Migrations stay $3$: a query contract is not a schema change.

   </details>

4. <!-- q: exact id="ae971dd3" answer="1" accept="one" -->
   Three dishes are named `100% rice special`, `1000 island rice` and `rice 100 ways`. A client searches `q=100%` with the wildcard escaped. How many dishes match?

   <details><summary>Answer</summary>

   $1$ — `100% rice special` alone. Escaped, the pattern hunts the literal text `100%`, which only one name holds; unescaped, the `%` is a wildcard and the search matches promiscuously. The escape is what separates a search from a pattern language the client never asked for.

   </details>

## Practice — independent task
<!-- bite: cf3d5019-980f-4283-8974-12864855d4fb -->

1. Search for `q=100%` against a dish named `100% rice special` (add it with the staff key if your seed lacks it). Confirm it matches that dish alone — and temporarily remove the backslash escaping to watch it match promiscuously, then put the escaping back.
2. Add a customer-facing filter `GET /menu?ids=1,3,7` that returns just those dishes (useful for showing a cart). Cap it at $50$ ids, digits only, each checked the way `fields` is; `ids=1,abc` must answer $400$ `invalid-request`.

**Done when** `GET /menu?maxPrice=2000&sort=priceNaira&limit=2` predicts its page before you send it; `q=100%` matches the literal dish only; `ids=1,3` returns those two dishes in one page and `ids=1,abc` is refused $400$; a page past the end still answers the true `total`; and the pin re-derives to $15$ with files at $24$.

## Your project so far
<!-- bite: cb1ccbff-e171-46e8-8565-3d83126bd517 -->

```text
mama-put-api/
├── <project>.csproj          ← template project file, holding Npgsql, Dapper and EF Core (versions recorded, not pinned)
├── Program.cs                ← scoped registrations; --migrate mode; the
│                                 exception handler outermost, logger, guard; Run()
├── appsettings.json          ← still untouched: no connection string, no password
├── migrations/
│   ├── 001_create_dishes.sql ← dishes: identity id, name/price checks
│   ├── 002_create_orders.sql ← orders: dish foreign key, quantity/status checks
│   └── 003_add_portions_left.sql ← portions_left plus the 10/8/0 backfill
├── Data/
│   ├── MigrationRunner.cs    ← applies pending files once each, in their own transactions
│   ├── Transactions.cs       ← one borrowed connection, BEGIN to COMMIT, isolation switch
│   └── AppDbContext.cs       ← EF entities over the hand-migrated tables, registered nowhere
├── Features/
│   ├── Menu/
│   │   ├── Dish.cs           ← Dish with PortionsLeft; described input records
│   │   ├── MenuRepository.cs ← IMenuRepository + PostgresMenuRepository; list overload with Page
│   │   ├── EfMenuRepository.cs ← same interface over EF Core, still registered nowhere
│   │   ├── ListMenuQuery.cs  ← NEW: query record, SortSpec, allow-list Parse door
│   │   ├── MenuService.cs    ← async rules over IMenuRepository, throwing kinds
│   │   └── MenuEndpoints.cs  ← GET /menu with paging meta and Pick; other operations as before
│   └── Orders/
│       ├── Order.cs          ← Order, NewOrder, ChangeStatus records
│       ├── OrdersRepository.cs ← conditional UPDATE, locked edits, kitchen limit at Serializable
│       ├── OrdersService.cs  ← place, get, mark-ready, change quantity; business refusals named
│       └── OrdersEndpoints.cs← POST, GET one, two PATCHes, GET summary under /orders — no list yet
├── Shared/
│   ├── Errors.cs             ← AppErrorKind (6), AppError, and its factories
│   ├── Validation.cs         ← InputProblem, InputValidator
│   ├── Page.cs               ← NEW: Page<T>(Items, Total), one generic page shape
│   └── AppExceptionHandler.cs← the one handler service: three doors
└── MamaPutApi.Tests/
    └── MenuServiceTests.cs   ← FakeMenuStore (async seam) plus the specials test
```

Files, counted the lesson-$006$ way with the test project excluded: $22 + 2 = 24$; migrations $3$; pin $15$ — the counts worked example $1$ derives, and the full tree this part's later lessons change against.

## Tradeoffs, limits and extensions
<!-- bite: 41485250-f609-4716-949d-63055d8e61ff -->

Offset pages were built for a list that rarely changes — the menu — with the deep-page cost (Postgres reads and discards every skipped row) and the changing-list failure named for part $2$ to fix on the kitchen list, where they bite. Whole rows are read and fields dropped in the endpoint: the saving is network bytes to a slow phone, not database work, and a huge field would also leave the `SELECT` — stated, with GraphQL named as the arc where field choice is the main event. Named limits: dishes sort by `name` and `priceNaira` only until a lesson models the created time on `Dish`; `available=maybe` is refused by framework binding whose exact body is a LIVE $170$ check; and `total` on a huge filtered menu costs a count per request — the honest price of telling a client how many pages exist.

## Before moving on
<!-- bite: a47bbf16-fc57-4709-85b3-5036701facbc -->

The menu can now be filtered, searched, sorted, trimmed to the fields a phone needs, and paged with page numbers — every value bound, every column name from our own allow-list. But the kitchen screen has a harder list. Orders arrive and get marked ready all the time while the cook works through them, and page numbers on a list that shifts underfoot will skip orders or repeat them. Part $2$ replaces the page number with a bookmark for exactly that list — and adds the list route the orders feature has never had.

**Next:** [[backend/frameworks/aspnet-core/03-designing-the-api-properly/020-listing-2|020 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]. Why page numbers lie on a changing list, and the bookmark that does not.

## Related
<!-- bite: b8e30fa6-08eb-4b0c-a8ce-b488f6674077 -->

- [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|Listing 1 in Express]] — the same contract over `pg`, where one schema validates every parameter
- [[backend/frameworks/aspnet-core/02-the-core-backend/013-data-with-postgres-2|013 — Data with PostgreSQL 2]] — the placeholders this listing's statements spend
- [[backend/frameworks/aspnet-core/02-the-core-backend/011-errors-2|011 — Errors and Structured Responses 2]] — the envelope and the binding door `available=maybe` meets

## About this lesson
<!-- bite: 4df0dcb0-99fa-426e-a2bd-486a5b3c2c65 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so `DynamicParameters` binding, `ListMenuQuery.Parse` refusals, the window-count mapping onto `DishRow`, the EF overload, and every HTTP answer are what they should do, modelled in `scripts/diagrams/aspnet_batch4.py` (pin held at $15$: $7$ reads $+$ $8$ writes; files $22 + 2 = 24$; migrations $3$; $37$ dishes paging $20$ and $17$ at offsets $0$ and $20$; the literal-percent escape) — asserted there before drawing, not observed framework behaviour. LIVE entry $170$ queues the query binding, the `available=maybe` door-$2$ body, and the empty-page fallback count among its first checks.
- **Scratch-verified (SQL):** the listing statement shapes exactly as printed — price and availability filters, escaped `ILIKE`, allow-listed sort columns with the `id` tie-breaker, `LIMIT`/`OFFSET` with `count(*) OVER ()` — were run on the labelled scratch PostgreSQL (verification image `postgres:16-alpine`; the lesson pins no tag) over a generated $37$-dish table: page $1$ and page $2$ carried total $37$ with $20$ and $17$ rows, page $3$ came back empty with the fallback count still answering $37$, and the escaped `100%` pattern matched exactly one row. The database half observed; the C# half modelled above.
- **Level:** Intermediate. Lesson $019$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $1$ of $2$ on listing — the query contract, allow-lists, safe Dapper SQL, offset pages with `total` in `meta`, and field selection.
- **Sources:** this stub's topic list (the query contract, allow-lists, safe SQL, offset pages, field selection), the subject list line for $019$, the Express and Spring Boot Listing $1$ lessons read for this batch, and lessons $011$–$018$ here for the envelope, placeholders and pin extended — with divergences pinned in the open: attribute ranges plus a factory door where Spring binds constraints at the parameter door, `DynamicParameters` named binds where Express counts placeholders, `createdAt` left out of the sort allow-list until `Dish` models it, and EF Core still built behind the seam and registered nowhere.
