---
id: b2174d1f-059c-4611-a4ae-1bf196d96259
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages

**These five are the ways a client asks for *part* of a list instead of all of it: pagination gives it a page at a time, filtering keeps only matching items, searching matches by text, sorting chooses the order, and field selection chooses which fields of each item come back.**

## Before you start
<!-- bite: 9352104b-d955-42cd-9e4d-74625561865d -->

You should have Postgres working from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]], with the menu and orders in the database, and the transactional rules from [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]] in place.

After this lesson you will be able to:

1. Write down a list's query parameters as a contract before any code.
2. Turn filter, search, sort and field query parameters into safe SQL without ever letting the client write SQL.
3. Page through the menu with offset pagination, with the paging information travelling in `meta`.

## What pagination, filtering, searching, sorting and field selection are
<!-- bite: 2884926b-6ff0-4801-a3a3-78293ab441e2 -->

Mama Put's data lives in Postgres now, but `GET /menu` still sends every dish at once. So how does a client ask for only *part* of a list — the cheap rice dishes, sorted, 20 at a time — without ever writing SQL itself? Every one of those is a query parameter the backend has to understand — scrolling a shop's products 20 at a time, ticking "under ₦2,000", typing "egusi" in a search box, choosing "newest first", asking for names and prices only on a slow phone.

This is part 1 of 2. Here we build all five for the menu, with page numbers. Part 2 shows where page numbers break, and builds bookmarks (cursors) for the kitchen's orders.

## Where we stopped
<!-- bite: a9d7b411-51f8-455d-b8b1-ed2fd04dc748 -->

Transactions and Isolation 2 ended with the orders keeping coming — soon thousands of them, while `GET /menu` and friends still send whole lists. Here is what different people actually want from those lists:

1. **The kitchen screen**: pending orders, oldest first, 20 at a time — and it must never skip or repeat an order while new ones keep arriving. (That one's hard enough to be part 2's whole subject.)
2. **A customer on the phone app**: rice dishes, under ₦2,000, cheapest first.
3. **Someone searching**: "egusi".
4. **A slow phone on bad network**: only each dish's name and price, nothing else.

Remember the rule from Routing: a path parameter says *which thing*, a query parameter says *how you want it*. All four wishes are "how", so all four are query parameters on the same routes, `GET /menu` and — in part 2 — `GET /orders`.

## Think of it like this
<!-- bite: 12bf28fd-0f4c-46ba-b850-6be78da2fcd9 -->

Mama's notebook now has hundreds of pages of orders. When the kitchen asks "what's next?", she does not read the whole book. She opens to where they stopped, reads the next 20 (**pagination**). "Only the pending ones" — she skips the rest (**filtering**). "Anyone who ordered egusi?" — she runs her finger down looking for the word (**searching**). "Oldest first" — she reads from the top (**sorting**). And if they only need the dish name and quantity, she does not read out anything else (**field selection**).

**Where the picture stops working.** Mama can say "we stopped at page 12". With a list that keeps growing at the top, page 12 is not the same page five minutes later. That is why the kitchen needs a bookmark, not a page number. We build both, in that order.

## Terms used in this lesson
<!-- bite: 0bc93dfe-a9dd-47b8-bf78-d905f443e2f0 -->

1. **Pagination**: This is splitting a long list into pages and returning one page per request.
2. **Limit**: This is how many items one page holds. The client chooses, within a maximum we set.
3. **Offset pagination**: This is also called **page-number pagination**. The client says "page 3" and we skip the first (3 − 1) × limit items. Easy to understand, and it lets you jump to any page.
4. **Filter**: This is a condition that keeps only some items, like `available=true` or `maxPrice=2000`.
5. **Search**: This is matching items by text the user typed, like `q=egusi`.
6. **Sort**: This is the order items come back in, like `sort=-priceNaira` (a minus sign means highest first).
7. **Field selection**: This is also called **sparse fieldsets**. The client lists the fields it wants, like `fields=id,name,priceNaira`, and gets only those.
8. **Allow-list**: This is a fixed list of values we accept. Sort fields and selectable fields come from allow-lists, never straight from the client.

## Step 1: decide the query parameters
<!-- bite: d6e106dd-2235-4179-a1ee-ce51a194627a -->

Write them down first, as a contract, before any code. For the menu, this lesson builds:

| Parameter | Example | Meaning |
|---|---|---|
| `page` | `page=2` | which page (1-based) |
| `limit` | `limit=20` | items per page, 1–100, default 20 |
| `available` | `available=true` | only dishes Mama is selling now |
| `minPrice`, `maxPrice` | `maxPrice=2000` | price range in naira |
| `q` | `q=egusi` | search dish names |
| `sort` | `sort=priceNaira,-name` | comma-separated, `-` means descending |
| `fields` | `fields=id,name,priceNaira` | only these fields |

Orders get their own contract in part 2 (status filter, cursor instead of page) — the shape of the parameters is deliberately the same, so the two lists read alike.

And the answer always looks like this — the `{ data, meta }` envelope from Errors and Structured Responses 2, finally carrying real paging information beside `data` instead of the seed `count`:

```json
{
  "data": [ { "id": 2, "name": "Beans and plantain", "priceNaira": 1200 } ],
  "meta": { "page": 1, "limit": 20, "total": 37, "totalPages": 2 }
}
```

`Envelope`'s type does not change — `meta` was always a map beside `data`; this lesson widens what lives in it. Note our ids are JSON numbers, as they have been since the records carried `long`: the sibling subjects' examples show text ids because their languages' numbers cannot hold every database id. Same menu, spelled for Java.

## Step 2: validate the menu's query
<!-- bite: a2f51b10-8f1b-4a36-8986-9cc686c7b73d -->

Everything in a query string is text, and any of it could be nonsense. In this subject the door has two halves, and this lesson uses both in their proper places: **Bean Validation constraints on the scalar parameters** (the parameter door Errors and Structured Responses 1 closed — a `400 invalid-request` with the offending `errors` list, no new code), and **allow-list parsing in Java** for the two parameters that are secretly lists (`sort`, `fields`), which no scalar constraint can express.

The controller carries the scalars, its class already carrying `@Validated` since Input Validation 1 switched the parameter door on — so these constraints fire through the handler Errors and Structured Responses 1 built for them:

```java
    @GetMapping
    public Envelope<List<?>> listMenu(
            @RequestParam(defaultValue = "1") @Min(1) @Max(10_000) int page,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @RequestParam(required = false) Boolean available,
            @RequestParam(required = false) @Min(0) Integer minPrice,
            @RequestParam(required = false) @Min(0) Integer maxPrice,
            @RequestParam(required = false) @Size(max = 50) String q,
            @RequestParam(defaultValue = "name") String sort,
            @RequestParam(required = false) String fields) {
        ListMenuQuery query = ListMenuQuery.of(page, limit, available, minPrice, maxPrice, q, sort, fields);
        Page<Dish> result = menuService.list(query);
        List<?> data = result.items().stream()
                .map(dish -> pick(dish, query.fields()))
                .toList();
        int totalPages = (int) ((result.total() + limit - 1) / limit);
        return new Envelope<>(data, Map.of(
                "page", page, "limit", limit,
                "total", result.total(), "totalPages", totalPages));
    }
```

Read the caps as protection, not decoration: without `@Max(100)` on `limit`, one client sends `limit=1000000` and the server tries to build a million-item answer. `page` is capped at 10,000 for the same reason — a page that far out is a bug in the client, and refusing it is kinder than computing a 200,000-row offset.

One honesty note carried from LIVE 150: what `?available=maybe` does through Boot's Boolean converter was left deliberately unsettled in Input Validation 2's print and is on that batch's live-check list. This lesson's contract says `available` is `true` or `false`; whether `maybe` is refused 400 or binds some other way is that list's to settle, and nothing below depends on the answer.

The list-shaped parameters become a small record in `menu/ListMenuQuery.java`, parsed once, against allow-lists, throwing the door's existing vocabulary when the client invents a field:

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;
import java.util.List;

public record ListMenuQuery(
        int page, int limit, Boolean available, Integer minPrice, Integer maxPrice,
        String q, List<SortSpec> sort, List<String> fields) {

    private static final List<String> SORT_FIELDS = List.of("name", "priceNaira", "createdAt");
    private static final List<String> DISH_FIELDS =
            List.of("id", "name", "priceNaira", "available", "portionsLeft");

    public static ListMenuQuery of(int page, int limit, Boolean available, Integer minPrice,
                                   Integer maxPrice, String q, String sortText, String fieldsText) {
        if (minPrice != null && maxPrice != null && minPrice > maxPrice) {
            throw new BadListQueryException("minPrice can't be more than maxPrice");
        }
        String search = q == null ? null : q.trim();
        if (search != null && search.isEmpty()) {
            search = null;
        }
        return new ListMenuQuery(page, limit, available, minPrice, maxPrice, search,
                parseSort(sortText), parseFields(fieldsText));
    }

    private static List<SortSpec> parseSort(String sortText) {
        if (sortText == null || sortText.isBlank()) {
            return List.of(new SortSpec("name", false));
        }
        return splitChecked(sortText, SORT_FIELDS, "sort").stream()
                .map(part -> new SortSpec(
                        part.startsWith("-") ? part.substring(1) : part, part.startsWith("-")))
                .toList();
    }

    private static List<String> parseFields(String fieldsText) {
        if (fieldsText == null || fieldsText.isBlank()) {
            return null;
        }
        return splitChecked(fieldsText, DISH_FIELDS, "fields");
    }

    private static List<String> splitChecked(String text, List<String> allowed, String paramName) {
        if (text.length() > 200) {
            throw new BadListQueryException(paramName + " is too long");
        }
        List<String> parts = List.of(text.split(",")).stream()
                .map(String::trim)
                .filter(part -> !part.isEmpty())
                .toList();
        for (String part : parts) {
            String field = part.startsWith("-") ? part.substring(1) : part;
            if (!allowed.contains(field)) {
                throw new BadListQueryException(
                        paramName + " can only use: " + String.join(", ", allowed));
            }
        }
        return parts;
    }
}
```

With its two companions in the same package — `SortSpec(String field, boolean descending)`, and `BadListQueryException` following the established shape (kind `INVALID`, code `invalid-request`, so a bad sort word answers exactly like a bad scalar does at the parameter door):

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadListQueryException extends ApiException {

    public BadListQueryException(String message) {
        super(ErrorKind.INVALID, "invalid-request", message);
    }
}
```

Take the pieces slowly. `sort=password` or `sort=1;DROP TABLE dishes` never becomes a query: the word is checked against `SORT_FIELDS` and refused 400 with the allowed list named in the detail. `fields=` with a blank part (`name,,priceNaira`) drops the empties rather than refusing — trailing commas are a client wart, not an attack. The `minPrice > maxPrice` check lives here rather than in a constraint annotation because it relates two parameters, and the door records cannot say it alone; saying so beats silently returning nothing. And `createdAt` is sortable although `Dish` does not expose it: the column exists in the table (V001), sorting by it is a database-side decision, and the allow-list is ours to write — the sibling subjects list it the same way.

`Page` is one generic record in `shared/`:

```java
package com.mamaput.mamaput.shared;

import java.util.List;

public record Page<T>(List<T> items, long total) {
}
```

## Step 3: offset pagination for the menu
<!-- bite: 12d78d6d-bd41-49db-8e60-a825c1a38aab -->

The repository's `list` grows from "everything" to "the page you asked for". `MenuRepository` gains an overload — the no-argument `list()` stays, because `specials()` and the service's internal reads still want the whole menu, and overloading by parameter type keeps both contracts explicit:

```java
    Page<Dish> list(ListMenuQuery query);
```

In `PgMenuRepository`, the query is built from named binds and our own constants — part 2's injection rule, grown up:

```java
    private static final Map<String, String> SORT_COLUMNS = Map.of(
            "name", "name",
            "priceNaira", "price_naira",
            "createdAt", "created_at");

    private static String escapeLike(String text) {
        return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_");
    }

    @Override
    public Page<Dish> list(ListMenuQuery query) {
        Map<String, Object> params = new HashMap<>();
        List<String> where = new ArrayList<>();
        if (query.available() != null) {
            where.add("available = :available");
            params.put("available", query.available());
        }
        if (query.minPrice() != null) {
            where.add("price_naira >= :minPrice");
            params.put("minPrice", query.minPrice());
        }
        if (query.maxPrice() != null) {
            where.add("price_naira <= :maxPrice");
            params.put("maxPrice", query.maxPrice());
        }
        if (query.q() != null) {
            where.add("name ILIKE :q");
            params.put("q", "%" + escapeLike(query.q()) + "%");
        }
        String whereSql = where.isEmpty() ? "" : "WHERE " + String.join(" AND ", where);

        String orderSql = query.sort().stream()
                .map(step -> SORT_COLUMNS.get(step.field()) + (step.descending() ? " DESC" : " ASC"))
                .collect(Collectors.joining(", ", "", ", id ASC"));
        params.put("limit", query.limit());
        params.put("offset", (query.page() - 1) * query.limit());

        long[] totalHolder = {0};
        List<Dish> items = jdbc.query(
                "SELECT " + COLUMNS + ", count(*) OVER () AS total FROM dishes " + whereSql
                        + " ORDER BY " + orderSql + " LIMIT :limit OFFSET :offset",
                params,
                (rs, rowNum) -> {
                    totalHolder[0] = rs.getLong("total");
                    return toDish(rs);
                });
        long total = items.isEmpty()
                ? jdbc.queryForObject("SELECT count(*) FROM dishes " + whereSql, params, Long.class)
                : totalHolder[0];
        return new Page<>(items, total);
    }
```

The window count rides on every returned row, parked in `totalHolder` by the mapper (Java in this lesson, item 5). The fallback count matters: a page past the end must still answer the true `total`, or `totalPages` lies exactly when a client scrolls too far — and it runs only when the page came back empty. Read the whole method with the two rules from part 2 in mind:

1. **Every value goes through the parameter map.** `maxPrice`, the search text, the limit and offset are binds (`:maxPrice`, `:q`, `:limit`) — the client's bytes never touch the SQL text.
2. **Every column name comes from our own constant.** `SORT_COLUMNS` is looked up with a field `ListMenuQuery.of` already checked against the allow-list. The client chooses *which of our words* to use, never the words themselves. `ORDER BY ${sort}` from a request would be SQL injection; `ORDER BY` built from a checked lookup is not.

Three smaller things. **`ILIKE`** is Postgres's case-insensitive "contains": `%egusi%` matches "Pounded yam and egusi". But `%` and `_` are wildcards inside `LIKE` (any text, any one character), so an unescaped search for `100%` would match far too much — `escapeLike` backslashes them (backslash first, or you would escape your own escapes). **The `id ASC` tie-breaker** ends every `ORDER BY`: two dishes at the same price may come back in any order Postgres pleases, and without a decided final key a dish can appear on page 1 *and* page 2, or on neither. **`count(*) OVER ()`** returns the matching total on every row in the same query — no second count on the happy path.

The in-memory implementation does the same filtering, sorting and slicing in plain code (case-insensitive literal `contains` for `q` — no wildcards exist in a Java string, which is exactly the escaped-`LIKE` result), and `MenuService.list(query)` is a pass-through. The route above already builds `meta`; `totalPages` uses integer arithmetic, `(total + limit - 1) / limit`, so 37 dishes at 20 per page give `(37 + 19) / 20 = 2` pages without ever touching floating point.

```bash
curl -s "http://localhost:8080/menu?maxPrice=2000&sort=priceNaira&limit=2"
curl -s "http://localhost:8080/menu?q=EGUSI"
curl -s "http://localhost:8080/menu?sort=password"     # 400 invalid-request, not a query
```

## Seeing offset pagination
<!-- bite: 68a5e894-54cc-475f-86bc-21cc933f0a5d -->

The picture models a 37-dish menu (the development seed holds 3; the SQL behind every number below was exercised on a 37-row scratch table while writing). Here are both pages at 20 per page.

![Offset pagination on 37 dishes, 20 per page: page 1 is OFFSET 0 LIMIT 20, page 2 is OFFSET 20 and holds the last 17, and meta says total 37 and totalPages 2.](../../../images/sb3-offset-page.svg)

## Step 4: field selection
<!-- bite: aba47dda-163d-4f0f-a109-c5680473eb5b -->

`pick` is small, and it lives in the controller — field selection is a presentation decision (what this answer carries), not a storage one, so the repository still reads whole rows:

```java
    private static Object pick(Dish dish, List<String> fields) {
        if (fields == null || fields.isEmpty()) {
            return dish;
        }
        Map<String, Object> picked = new LinkedHashMap<>();
        picked.put("id", dish.id());
        for (String field : fields) {
            switch (field) {
                case "name" -> picked.put("name", dish.name());
                case "priceNaira" -> picked.put("priceNaira", dish.priceNaira());
                case "available" -> picked.put("available", dish.available());
                case "portionsLeft" -> picked.put("portionsLeft", dish.portionsLeft());
                default -> { /* id already present; unknown words were refused in Step 2 */ }
            }
        }
        return picked;
    }
```

`GET /menu?fields=name,priceNaira` now answers `{"id":1,"name":"Jollof rice","priceNaira":1500}` for each dish. `id` is always kept, because a client can do little with an item it cannot point back to — and the `switch` is exhaustive over the allow-list by construction, so a new dish field joins `DISH_FIELDS`, the record, and this switch in the same change or not at all. (Unreachable-by-construction `default` is written empty on purpose; the parser, not this switch, is the door.)

Is this saving the database any work? No — whole rows are read and fields dropped at the end. For a dish with five small fields that is fine. The saving is in what travels over the network to a slow phone. If one field were huge (a long description, a photo), you would also leave it out of the `SELECT`. And if clients choosing exactly the fields they want is the *main* thing your API does, that is GraphQL's whole idea — a later arc, linked in Related below.

## The Java in this lesson
<!-- bite: e581cd61-960e-485e-8159-dde544058f17 -->

1. **`@Validated` on the controller**: Method-parameter constraints (`@Min`, `@Max`, `@Size` on `@RequestParam`s) are checked by Spring MVC only when the handler bean opts in; the violations arrive through Errors and Structured Responses 1's parameter door as the same `400 invalid-request` with an `errors` list as a bad body. One door, two transports.
2. **A record with a static `of` factory**: `ListMenuQuery.of(...)` is where raw parameters become a checked query — allow-lists, the min/max relation, blank handling — before any SQL exists. The canonical constructor stays the plain record; the factory is the door. (Existence of the factory is also why the controller signature stays readable: eight parameters, one conversion line.)
3. **`Map<String, Object>` built incrementally**: The named template takes a parameter source; a mutable map filled only for the filters actually present is the named-spelling equivalent of Express's placeholder counter, with the same rule — values bound, names from our code.
4. **`Collectors.joining(", ", "", ", id ASC")`**: Builds the `ORDER BY` list with the tie-breaker appended as the final key. The empty-prefix form reads oddly until you see it as "last element is the tie-breaker", which is the point: an `ORDER BY` without a unique final key is a pagination bug waiting for equal prices.
5. **`totalHolder[0]` in the row mapper**: A one-element array as a mutable cell the lambda can write — Java lambdas capture effectively-final variables only, so the window count is parked in an array. Slightly homely, entirely explicit about where the total came from.
6. **`(total + limit - 1) / limit`**: Integer ceiling division. No floating point, no rounding mode to remember: 37 dishes, limit 20, `(37 + 19) / 20 = 2` pages, and an exact multiple (40 dishes) gives `(40 + 19) / 20 = 2`, not 3.

## Your project so far
<!-- bite: c3c55b5c-aecb-4da3-b8c1-dfe4d7609f18 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   └── Page.java                    ← NEW: generic Page<T>(items, total)
    └── menu/
        ├── ListMenuQuery.java           ← NEW: allow-list parsing (sort, fields), min<=max
        ├── SortSpec.java                ← NEW: (field, descending)
        ├── BadListQueryException.java   ← NEW: INVALID invalid-request
        ├── MenuRepository.java          ← + list(ListMenuQuery); list() kept for specials
        ├── PgMenuRepository.java        ← binds + SORT_COLUMNS + OVER count + fallback count
        ├── InMemoryMenuRepository.java  ← same filtering/sorting/slicing in plain code
        ├── MenuService.java             ← list(query) pass-through
        └── MenuController.java          ← @Validated params; Envelope with paging meta; pick()
```

Only the changed and new files are shown. Orders still list everything; part 2 fixes that, with cursors.

## Common pitfalls
<!-- bite: de00c4cf-d0da-4038-afc8-e4111d02cb23 -->

1. **No maximum `limit`.** One request for a million rows takes the server (and the page) down. Cap it at the door.
2. **No tie-breaker in `ORDER BY`.** Equal prices shuffle between pages; a dish appears twice or not at all. End every paginated sort with a unique column.
3. **Sort fields straight from the client.** `ORDER BY` built from request text is injection. Allow-list, then look up your own column name.
4. **Forgetting to escape `%` and `_` in searches.** The search "works" — it just matches wrongly, and only for the unlucky search terms.
5. **Trusting the window count on an empty page.** `count(*) OVER ()` rides on returned rows; zero rows means zero chances to read it. The fallback count is what keeps `total` honest past the end.
6. **A different list shape on each route.** Every list is `{ data, meta }` with the same meta keys, or clients write one parser per endpoint.

## Check your understanding
<!-- bite: b5794a54-e37e-44ef-b3e4-a7e497bc2c7f -->

Try each one before you open the answer.

1. <!-- q: exact id="839b750d" answer="2" accept="two" -->
   The menu has 37 matching dishes and the client asks for `limit=20`. What is `meta.totalPages`?

   <details><summary>Answer</summary>

   `2`: `(37 + 20 − 1) / 20 = 2` — twenty on page 1, seventeen on page 2. The ceiling is the whole formula; 37/20 = 1.85 pages is not an answer a client can fetch.

   </details>

2. <!-- q: exact id="aa549247" answer="60" -->
   With offset pagination and `limit=20`, how many rows does `page=4` skip (the `OFFSET`)?

   <details><summary>Answer</summary>

   `(4 − 1) × 20 = 60`. Page 1 skips 0, page 2 skips 20 — the offset is always one page-count behind the page number.

   </details>

3. <!-- q: mcq id="266a72df" -->
   Why does Mama Put cap `limit` at 100?

   - [x] To protect the server and database from one huge request
   - [ ] Because Postgres cannot return more than 100 rows
   - [ ] Because JSON cannot hold more than 100 items
   - [ ] To make clients page faster by force of habit

   <details><summary>Answer</summary>

   Without a cap, one request can ask for every row there is and tie up a Tomcat thread building the answer. The cap is a door decision (`@Max(100)`), enforced before any SQL runs.

   </details>

4. <!-- q: gap id="fbf452a1" answers="id" -->
   Every paginated `ORDER BY` ends with `__ ASC` as the tie-breaker, so equal-priced dishes cannot shuffle between pages.

   <details><summary>Answer</summary>

   `id` — any unique column works; `id` is the one every table here already has. Without it, Postgres is free to reorder ties between requests.

   </details>

5. <!-- q: mcq id="484eabbf" -->
   A client sends `GET /menu?sort=-price_naira`. The allow-list holds `name`, `priceNaira` and `createdAt`. What happens?

   - [x] 400 `invalid-request`: `price_naira` is not on the allow-list, and nothing from the client reached the SQL
   - [ ] The menu comes back sorted by price, highest first
   - [ ] The menu comes back unsorted, with a warning header
   - [ ] 500: Postgres rejects the column name

   <details><summary>Answer</summary>

   The client only ever uses the API's names; the database's names stay hidden behind `SORT_COLUMNS`. The refusal happens in `ListMenuQuery.of`, before the repository is called — the sort word is checked against our list, never pasted.

   </details>

6. <!-- q: open id="981e6c73" -->
   A client asks for `page=9` on a 3-dish menu. Walk the answer: `data`, `total`, `totalPages` — and which line of repository code saves `total` from being 0.

   <details><summary>Answer</summary>

   `data` is empty, `total` is `3`, `totalPages` is `1`. The window count has no row to ride on, so the repository's fallback `SELECT count(*)` with the same `WHERE` supplies the total — without it, meta would claim an empty menu that has three dishes.

   </details>

7. <!-- q: exact id="785e031e" answer="40" -->
   A filtered menu has 41 dishes. The client asks for page 3 at `limit=20`. What `OFFSET` does the SQL use?

   <details><summary>Answer</summary>

   `(3 − 1) × 20 = 40` — the last matching dish, alone on page 3 of `(41 + 19) / 20 = 3` pages.

   </details>

8. <!-- q: mcq id="feca6a25" -->
   `fields=name,priceNaira` still returns each dish's `id`. Why is `id` exempt from field selection?

   - [x] A client can do little with an item it cannot point back to; `id` is the handle every follow-up request needs
   - [ ] Jackson cannot serialize a record without its first component
   - [ ] `id` is too small to save any bandwidth
   - [ ] The database `SELECT` includes it, so dropping it would be dishonest

   <details><summary>Answer</summary>

   Field selection trims payload for slow connections; `id` is the one field that makes the trimmed item usable (fetch it, order it, link it). Everything else the client asked to omit is omitted.

   </details>

## Practice
<!-- bite: 58eddd4f-556f-40f4-8f62-db1b343d63fb -->

1. Search for `q=100%` against a dish named `100% rice special` (add it with the staff key if your seed lacks it). Confirm it matches that dish alone — and temporarily remove the backslash escaping to watch it match promiscuously, then put the escaping back.
2. Add a customer-facing filter `GET /menu?ids=1,3,7` that returns just those dishes (useful for showing a cart). Cap it at 50 ids, digits only, each checked the way `fields` is; `ids=1,abc` must answer 400 `invalid-request`.

**Done when** `ids=1,3` returns those two dishes in one page, `ids=1,abc` is refused 400, and `q=100%` matches the literal dish only.

## Before moving on
<!-- bite: ae753137-14d6-4db9-9769-3628c9347dfa -->

The menu can now be filtered, searched, sorted, trimmed to the fields a phone needs, and paged with page numbers — every value bound, every column name from our own allow-list.

But the kitchen screen has a harder list. Orders arrive and get marked ready all the time while the cook works through them, and page numbers on a list that shifts underfoot will skip orders or repeat them. Part 2 replaces the page number with a bookmark for exactly that list.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/019-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]. Why page numbers lie on a changing list, and the bookmark that does not.

## Related
<!-- bite: 65b74346-c234-43be-9f3c-4c0c9153c854 -->

- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Previous: Transactions and Isolation 2]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: designing resources and their query parameters
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/054-graphql-1|GraphQL 1]]: field selection as the main event, when the choosing itself is the API

## About this lesson
<!-- bite: 498b00b8-6435-4e1f-ba52-7f8906591896 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|Listing 1]] in Spring idiom (validated `@RequestParam` scalars at the parameter door plus allow-list parsing in a record factory, where Express validates one zod schema; a named-bind parameter map where Express counts `$n` placeholders; `pick` writing a `LinkedHashMap` in the controller), against the transactional state Transactions and Isolation 2 created, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 as the full tree of this lesson's end state, pure query-building logic (sort and field parsing, escaping, tie-breaker and offset arithmetic) was executed in a scratch harness, and the SQL shapes were exercised on the labelled scratch `postgres:16-alpine` over a 37-row seed (pages of 20 and 17, total 37 on both the window count and the empty-page fallback, literal-percent search matching one row) — `@Validated` parameter handling, the Boolean converter's answer to `available=maybe`, and every HTTP answer are not observed and are on this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 18, part 1 of 2 on listing, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the query-parameter contract, validating list queries with allow-lists at the door, safe dynamic `WHERE` and `ORDER BY` with named binds, escaping `LIKE` searches, offset pagination with `total` in `meta`, and field selection.
