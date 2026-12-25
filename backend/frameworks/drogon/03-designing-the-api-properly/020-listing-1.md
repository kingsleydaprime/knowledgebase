---
id: ca89291a-4e46-4c6f-bcef-a5123fe50b54
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages

**Pagination, filtering, searching, sorting and field selection are how a client asks for part of a long list, in the order it wants.**

## Before you start
<!-- bite: 138b7386-e61e-4515-afa4-715631a56ac0 -->

You should have the menu's Postgres store from [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|014 — Data with PostgreSQL 2]], `Validation.h` and `ValidationError` from [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1]], and the routes from [[backend/frameworks/drogon/02-the-core-backend/019-transactions-and-isolation-2|019 — Transactions and Isolation 2]].

After this lesson you will be able to:

1. Write down a list's query parameters, with a range and a default for each.
2. Read them all, and report every mistake in one 400.
3. Build the SQL from fixed pieces, with every value sent separately.
4. Return one page of dishes and the facts about it.

## What these five things are
<!-- bite: 98a91319-3927-430d-82e5-726dabb15dde -->

Mama's menu has grown to $47$ dishes, and `GET /menu` still sends all of them. A customer on a slow phone waits for the whole list, then scrolls past everything they can't afford.

What they want is usually a smaller question: "rice dishes under ₦2000, cheapest first, just the names and prices". That one sentence has all five:

1. **Searching**: "rice".
2. **Filtering**: "under ₦2000".
3. **Sorting**: "cheapest first".
4. **Field selection**: "just the names and prices".
5. **Pagination**: twenty at a time, not all forty-seven.

The path says **which thing** you want. These say **how** you want it, so they all go after the `?`.

## Think of it like this
<!-- bite: 33bd8e36-1210-47af-aa96-76395a5238e4 -->

You walk up to a supplier with a big catalogue. You don't say "read me the whole book". You say, "rice, under two thousand, cheapest first, and only the first page".

A good supplier also stops you when you ask for something strange. If you say "sort by colour" and there is no colour, they tell you. They don't quietly read you the book in any order.

**Where the picture stops working:** the supplier understands what you mean. Your API only gets text, and some people send text that's trying to be SQL.

## Terms used in this lesson
<!-- bite: 659cf98d-4c62-4544-8f6d-fa8c0e3f8497 -->

1. **Offset pagination**: This is asking for a page by how many rows to skip first.
2. **Allow-list**: This is a fixed list of values you accept. Anything else is refused.
3. **Default**: This is the value you use when the client sends nothing.
4. **Tie-breaker**: This is a last sort column that is never equal in two rows, so the order is always the same.
5. **`ILIKE`**: This is Postgres's text match that ignores capital letters. `%` stands for any text.

## Step 1: write the contract first
<!-- bite: 2b265e55-b161-4573-b1ba-ce3d94ea90b9 -->

| Parameter | Example | Meaning |
|---|---|---|
| `page` | `page=2` | which page, from $1$. Default $1$ |
| `limit` | `limit=20` | dishes per page, $1$ to $100$. Default $20$ |
| `available` | `available=true` | only dishes on sale |
| `minPrice`, `maxPrice` | `maxPrice=2000` | a price range, in naira |
| `q` | `q=rice` | the name contains this |
| `sort` | `sort=priceNaira,-name` | in this order; `-` means highest first |
| `fields` | `fields=name,priceNaira` | only these fields, and always the `id` |

1. **`limit` has a maximum.** Without one, `limit=1000000` brings the problem back.
2. **A name we don't know is a 400.** If `maxprice` were ignored, the filter would look broken.

The answer's `meta` changes from a `count` to `{"page":2,"limit":20,"total":47,"totalPages":3}`.

## Step 2: a reader that remembers mistakes
<!-- bite: 238aefb4-297f-4c9c-83b5-e43626fa7f91 -->

With eight parameters, stopping at the first mistake would be annoying. So `src/shared/Query.h` holds a small class that writes each one down:

```cpp
class QueryReader
{
public:
    explicit QueryReader(const drogon::HttpRequestPtr &req) : params_(req->getParameters()) {}

    std::string text(const std::string &name, size_t maxLength);
    std::optional<int> number(const std::string &name, int min, int max);
    std::optional<bool> yesNo(const std::string &name);
    void fail(const std::string &name, const std::string &message);  // writes an Issue down
    void finish();  // throws if anything went wrong

private:
    std::string raw(const std::string &name);  // marks the name as known
    const drogon::SafeStringMap<std::string> &params_;
    std::set<std::string> known_;
    std::vector<Issue> issues_;
};
```

`getParameters()` gives every query parameter as text. An empty `std::optional` will mean "not sent".

## Step 2: numbers and unknown names
<!-- bite: 3f0dbfef-95a9-4408-a318-4c9b942b76c9 -->

```cpp
inline std::optional<int> QueryReader::number(const std::string &name, int min, int max)
{
    const std::string value = raw(name);
    if (value.empty()) return std::nullopt;
    int n = 0;
    const char *end = value.data() + value.size();
    const auto [stop, error] = std::from_chars(value.data(), end, n);
    if (error == std::errc{} && stop == end && n >= min && n <= max) return n;
    fail(name, name + " must be a whole number from " + std::to_string(min) + " to " + std::to_string(max));
    return std::nullopt;
}

inline void QueryReader::finish()
{
    for (const auto &[name, value] : params_)
        if (!known_.contains(name)) fail(name, "there is no parameter called " + name);
    if (!issues_.empty()) throw ValidationError(issues_);
}
```

`stop == end` matters. Without it, `limit=20abc` would be read as $20$.

`raw` adds the name to `known_` and returns its text, or an empty string. `text` checks the length. `yesNo` accepts only `true` and `false`.

## Step 3: sort by a list you wrote
<!-- bite: 07c3a1b0-8d9b-4883-924c-dbd5782fa585 -->

A value can travel as `$1`. A **column name** can't. So the client's word never goes into the SQL. We use it to look up a word of our own:

```cpp
const std::map<std::string, std::string> kSortable = {
    {"id", "id"}, {"name", "name"}, {"priceNaira", "price_naira"}};

std::string orderBy(shared::QueryReader &query)
{
    std::string sql;
    std::stringstream keys(query.text("sort", 100));
    for (std::string key; std::getline(keys, key, ',');)
    {
        const bool down = key.starts_with('-');
        const auto found = kSortable.find(down ? key.substr(1) : key);
        if (found != kSortable.end()) sql += found->second + (down ? " DESC, " : ", ");
        else query.fail("sort", "you can sort by id, name or priceNaira");
    }
    return sql + "id";  // the tie-breaker
}
```

Why the last `id`? Without it, two dishes at ₦1500 can swap places, and one could appear on two pages.

## Step 3: collect the conditions
<!-- bite: fdb87cff-9aa2-4f01-8be6-2776497cf90b -->

Each filter is optional, so the `WHERE` keeps changing. This struct, in `src/shared/SqlParts.h`, holds the pieces:

```cpp
struct SqlParts
{
    std::vector<std::string> conditions;
    std::vector<std::string> values;

    std::string add(std::string value)  // returns "$1", "$2", ...
    {
        values.push_back(std::move(value));
        return "$" + std::to_string(values.size());
    }

    std::string where() const
    {
        std::string sql;
        for (const auto &condition : conditions)
            sql += (sql.empty() ? " WHERE " : " AND ") + condition;
        return sql;
    }
};
```

The SQL gets the mark, and the value goes in the list. They never touch.

## Step 3: turn the question into conditions
<!-- bite: 6590cef3-d501-4820-9c20-6fb53c185148 -->

```cpp
shared::SqlParts partsFor(const DishQuery &query)
{
    shared::SqlParts parts;
    if (query.available)
        parts.conditions.push_back("available = " + parts.add(*query.available ? "true" : "false"));
    if (query.minPrice)
        parts.conditions.push_back("price_naira >= " + parts.add(std::to_string(*query.minPrice)));
    if (query.maxPrice)
        parts.conditions.push_back("price_naira <= " + parts.add(std::to_string(*query.maxPrice)));
    if (!query.search.empty())
        parts.conditions.push_back("name ILIKE " + parts.add("%" + likeText(query.search) + "%"));
    return parts;
}
```

`DishQuery` is a plain struct in `Dish.h`: `page`, `limit`, the four filters, `orderBy`, and `fields`.

`likeText` puts a backslash before every `%`, `_` and `\` the customer typed. Otherwise a search for `%` would match every dish.

## Step 3: the two queries
<!-- bite: 627da296-2fcd-42bc-b6dd-abfb36a01e9b -->

One query counts every match, and one fetches the page:

```cpp
drogon::Task<DishPage> PostgresMenuStore::find(DishQuery query)
{
    auto parts = partsFor(query);
    const auto counted = co_await shared::db()->execSqlCoro(
        "SELECT count(*) AS total FROM dishes" + parts.where(), std::as_const(parts.values));

    const std::string where = parts.where();
    const std::string limit = parts.add(std::to_string(query.limit));
    const std::string offset = parts.add(std::to_string((query.page - 1) * query.limit));
    const auto rows = co_await shared::db()->execSqlCoro(
        "SELECT " + kColumns + " FROM dishes" + where + " ORDER BY " + query.orderBy +
        " LIMIT " + limit + " OFFSET " + offset, std::as_const(parts.values));

    DishPage page{{}, counted[0]["total"].as<int64_t>()};
    for (const auto &row : rows)
        page.dishes.push_back(dishFrom(row));
    co_return page;
}
```

`OFFSET` is how many rows to skip. Page $1$ skips none.

## Why the values are all text here
<!-- bite: 2f1b69af-b40e-45e3-81fc-ec93b1c24f82 -->

In [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|lesson 014]] we said an `int` can't go to a `bigint`. Here everything is a `std::string`, even the prices. Why does that work?

`execSqlCoro` has a second form that takes one `std::vector`, for when you don't know how many values there'll be. Drogon sends strings as text, and Postgres reads the text as whatever type the column needs. `"2000"` becomes an `integer`, and `"true"` becomes a `boolean`.

Look at `std::as_const`. C++ picks that second form only for a **constant** vector. Pass a plain one and the compiler tries to send the whole vector as `$1`, and you get a long error about `SqlBinder`.

It's still safe. The values never join the SQL, whatever type they are.

## Step 4: the handler
<!-- bite: 805cae14-e458-49eb-a0d3-fbbd1cbf88db -->

```cpp
drogon::Task<> MenuController::listMenu(
    drogon::HttpRequestPtr req,
    std::function<void(const drogon::HttpResponsePtr &)> callback)
{
    const DishQuery query = menu::parseDishQuery(req);  // throws one 400
    const DishPage page = co_await menuService().find(query);

    Json::Value json;
    json["data"] = Json::Value(Json::arrayValue);
    for (const auto &dish : page.dishes)
        json["data"].append(shared::keepFields(shared::dishJson(dish), query.fields));
    json["meta"] = shared::pageMeta(query.page, query.limit, page.total);
    callback(drogon::HttpResponse::newHttpJsonResponse(json));
}
```

1. **`parseDishQuery`** calls the reader once for each parameter, then `finish()`. It replaces `parseAvailableQuery`.
2. **`keepFields`** copies `id` and the named fields, or everything if none were named. The parser has already refused names that aren't fields.
3. **`pageMeta`** writes the four numbers. Total pages is the total divided by the limit, rounded up: `(total + limit - 1) / limit`.

## Seeing one request
<!-- bite: 9d681dec-e899-44d6-bd69-de4dfa6c8cff -->

![One menu request goes through the reader, which gives one 400 with every mistake, then through SqlParts to a count and a page](../../../images/drogon4-listing.svg)

```bash
curl -s "localhost:8080/menu?q=rice&maxPrice=2000&sort=priceNaira&fields=name,priceNaira"
curl -s "localhost:8080/menu?limit=500&sort=colour&maxprice=2000"
```

**Done when** the first gives rice dishes, cheapest first, with three fields each. The second gives one 400 with **three** entries in `errors`: `limit`, `sort` and `maxprice`.

There's no new route, so the API still has $15$ operations.

## Worked example 1: how many pages?
<!-- bite: 1de641aa-50ef-4642-bd9e-069c0a2152a7 -->

**What we know.** There are $47$ dishes, and $20$ go on a page.

**Unknown.** The number of pages, and the dishes on the last one $= ?$

$$
\begin{aligned}
\text{pages} &= (47 + 20 - 1) \div 20 = 66 \div 20 = 3.3 \to \mathbf{3} \\
\text{last page} &= 47 - 2 \times 20 = \mathbf{7}
\end{aligned}
$$

![47 dishes at 20 a page make two full pages and a last page of 7](../../../images/drogon4-pages.svg)

**In words.** C++ throws away what's after the point when it divides whole numbers. Adding $19$ first turns that into rounding up.

## Worked example 2: which number goes where?
<!-- bite: 8a84ddb0-3b9d-46c7-bd4c-da54c3a1eb3c -->

The request is `?available=true&maxPrice=2000&page=3&limit=10`. Each mark's value $= ?$

| Mark | Piece of SQL | Value |
|---|---|---|
| `$1` | `available = $1` | `true` |
| `$2` | `price_naira <= $2` | `2000` |
| `$3` | `LIMIT $3` | `10` |
| `$4` | `OFFSET $4` | $(3 - 1) \times 10 = \mathbf{20}$ |

![Two filters take marks 1 and 2, then the limit takes 3 and the offset takes 4](../../../images/drogon4-marks.svg)

**In words.** A filter that wasn't sent leaves no gap.

## Worked example 3: where is dish number 58?
<!-- bite: 8e944f28-509a-49b6-a161-fb9668cd61a5 -->

**What we know.** A list shows $15$ on a page. You want the $58$th item.

**Unknown.** Its page, and its place on that page $= ?$

$$
\begin{aligned}
\text{before it} &= 58 - 1 = 57 \\
\text{full pages} &= 57 \div 15 = 3.8 \to 3 \\
\text{page} &= 3 + 1 = \mathbf{4} \\
\text{place} &= 57 - 3 \times 15 + 1 = \mathbf{13}
\end{aligned}
$$

![57 items come before the 58th, which fills 3 pages of 15 and leaves 12, so it is 13th on page 4](../../../images/drogon4-place.svg)

**In words.** Page $4$ skips $45$ rows, and the item is $13$th after that: $45 + 13 = 58$.

## Common mistakes
<!-- bite: 7a48e25d-d5ee-4b0c-b239-4031c2cd84b9 -->

1. **Joining the client's `sort` into the SQL.** That's SQL injection with a different name. Look it up in your own list.
2. **No tie-breaker.** Equal prices can swap places between pages, so a dish appears twice or never.
3. **Ignoring unknown parameters.** A typing mistake then looks like a broken filter.
4. **Forgetting `std::as_const`.** The build fails with an error that never mentions `const`.
5. **Counting the page instead of the matches.** `total` is every dish that matches, not the $20$ you sent.

## Check your understanding
<!-- bite: eda9acd6-bfa7-4f8c-aa51-d754559a34d1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d50b8e72" -->
   A book API lets clients choose the sort column. What is the safe way to do it?

   - [ ] Put the client's word in the SQL as `$1`
   - [ ] Remove quotes from the client's word, then join it
   - [x] Use the client's word to look up a column name in your own list
   - [ ] Join it, but only for logged-in clients

   <details><summary>Answer</summary>

   A column name can't be a placeholder, and cleaning text always misses something. With a lookup, only words you wrote reach the SQL.

   </details>

2. <!-- q: mcq id="18e3f9ac" -->
   In Drogon, `std::vector<std::string> values` holds an unknown number of query values. Which call sends them as `$1`, `$2` and so on?

   - [ ] `db->execSqlCoro(sql, values)`
   - [x] `db->execSqlCoro(sql, std::as_const(values))`
   - [ ] `db->execSqlCoro(sql + values)`
   - [ ] `db->execSqlCoro(values, sql)`

   <details><summary>Answer</summary>

   The form that takes a vector takes a constant one. With a plain vector, C++ prefers the general form and tries to send the whole vector as a single value.

   </details>

3. <!-- q: mcq id="7f6a02db" -->
   A list of songs is sorted by year. Many songs share a year, and some appear on both page 1 and page 2. What fixes it?

   - [ ] A bigger page
   - [x] Adding the song's `id` as the last sort column
   - [ ] Counting the songs first
   - [ ] Sorting by year twice

   <details><summary>Answer</summary>

   Songs from the same year can come back in any order. A last column that's never equal makes the order the same every time.

   </details>

4. <!-- q: gap id="c94d17e0" answers="LIMIT;OFFSET" -->
   For page 2 of a list with 30 on each page, the SQL ends with `___ 30 ___ 30`.

   <details><summary>Answer</summary>

   `LIMIT 30 OFFSET 30`. It returns at most $30$ rows, after skipping the first $30$.

   </details>

5. <!-- q: open id="3b75ac61" -->
   A shop's API ignores query parameters it doesn't know. A client sends `?colour=red`, but the real name is `color`. What does the client see, and why is a 400 kinder?

   <details><summary>Answer</summary>

   They get every product in every colour, with a 200, so it looks as if the filter works and the shop has labelled things wrongly. A 400 that names `colour` tells them about the mistake in the first minute.

   </details>

## Check your understanding: worked problems
<!-- bite: bb37971f-1ccc-4a7e-8aa6-43a9bfb2d084 -->

1. <!-- q: exact id="a2f6d835" answer="6" -->
   A catalogue has $128$ products, with $25$ on a page. How many pages are there?

   <details><summary>Answer</summary>

   $(128 + 25 - 1) \div 25 = 152 \div 25 = 6.08$, which C++ makes $\mathbf{6}$.

   </details>

2. <!-- q: exact id="e71c4b09" answer="96" -->
   A request asks for `page=5&limit=24`. What `OFFSET` should the SQL use?

   <details><summary>Answer</summary>

   Skip the pages before it: $(5 - 1) \times 24 = \mathbf{96}$.

   </details>

3. <!-- q: exact id="5d08e2fa" answer="5" -->
   A query is built with a helper that gives each value the next `$` number. A request sends three filters, a limit and an offset. Which number does the offset get?

   <details><summary>Answer</summary>

   The filters take $1$ to $3$, the limit takes $4$, and the offset takes $\mathbf{5}$.

   </details>

4. <!-- q: exact id="96b3f7c4" answer="8" -->
   A list has $68$ songs, with $12$ on a page. How many songs are on the last page?

   <details><summary>Answer</summary>

   $68 \div 12 = 5.7$, so five pages are full: $5 \times 12 = 60$. The last one has $68 - 60 = \mathbf{8}$.

   </details>

## Practice
<!-- bite: 5036366c-c083-4341-bb68-ce9d2a1c2b94 -->

1. **Sort by plates.** Let staff sort by `portionsLeft`. How many lines did you change?
2. **Check the range.** Make `minPrice=3000&maxPrice=1000` a 400 that explains itself. Use `fail`.
3. **Attack it.** Try `sort=price_naira;DROP TABLE dishes`, `q=%` and `limit=20abc`. Predict each answer first.

**Done when** the new sort needs one line, the backwards range is refused, and none of the three attacks does anything but give a 400 or an honest search.

## Your project so far
<!-- bite: 59259bd4-327c-4b6f-b534-31d88656c078 -->

```text
mama-put-api/src/
├── shared/
│   ├── Query.h                  ← NEW: QueryReader
│   ├── SqlParts.h               ← NEW: conditions and their values
│   └── Responses.h              ← gains keepFields and pageMeta
└── menu/
    ├── Dish.h                   ← DishQuery and DishPage
    ├── MenuStore.h              ← find in the interface; list stays for specials
    ├── PostgresMenuStore.*      ← partsFor and find
    ├── MenuSchemas.*            ← parseDishQuery with kSortable
    └── MenuService.*, MenuController.*   ← GET /menu returns one page
```

Only the changed files are shown. There's no new migration and no new route.

## Before moving on
<!-- bite: 84b5766a-97c0-48c4-be21-78e500231040 -->

Page numbers suit the menu, because it hardly changes while you read it. The kitchen's list of orders changes every few seconds. What happens to "page 2" when three orders leave page 1?

**Next:** [[backend/frameworks/drogon/03-designing-the-api-properly/021-listing-2|021 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]].

## Related
<!-- bite: 53374d3f-ce3a-4d0e-a984-ee95607fa689 -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|The same step in Go]] — the same reader, which also collects its mistakes
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/019-listing-1|The same step in ASP.NET Core]] — attributes check the ranges
- [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|014 — Data with PostgreSQL 2]] — why placeholders stop SQL injection

## About this lesson
<!-- bite: 7e0f5805-99f9-4d59-aef1-0d7a09369d9f -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`DbClient.h`, where `execSqlCoro` has a form for a constant `std::vector`; `SqlBinder.cc`, which sends strings as text; `HttpRequest.h`). Still to check: the code compiles, a plain vector really fails to compile, Postgres reads the text values as each column's type, and the second `curl` lists three mistakes. The numbers are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]. Covers the query contract, allow-lists, safe SQL, offset pages and field selection.
