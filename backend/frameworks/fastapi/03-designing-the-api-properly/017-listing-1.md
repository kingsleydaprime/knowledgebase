---
id: 098564c0-65b6-40bf-8302-608ece25c2c7
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages

**Pagination, filtering, searching, sorting and field selection are the five ways a client asks for *part* of a list instead of all of it.**

## Before you start
<!-- bite: e6ce4159-5adc-4007-828e-ab22fab21d7e -->

You should have Postgres working from [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], with the menu and orders in the database, and the transactions work from [[backend/frameworks/fastapi/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]].

After this lesson you will be able to:

1. Write down a list's query parameters as a contract before any code.
2. Turn filter, search, sort and field query parameters into SQL without ever letting the client write SQL.
3. Page through the menu with offset pagination, with paging information in `meta`.

## What pagination, filtering, searching, sorting and field selection are
<!-- bite: a2f82b46-e7d4-4d42-9ca0-5e6f06930ce7 -->

Mama Put's data lives in Postgres now, but `GET /menu` still sends every dish at once. So how does a client ask for only *part* of a list — the cheap rice dishes, sorted, 20 at a time — without ever writing SQL itself? **Pagination gives it a page at a time, filtering keeps only matching items, searching matches by text, sorting chooses the order, and field selection chooses which fields of each item come back.** You use them every day without thinking. Scrolling a shop's products 20 at a time, ticking "under ₦5,000", typing "rice" in a search box, choosing "newest first". Every one of those is a query parameter the backend has to understand.

This is part 1 of 2. Here we build all five for the menu, with page numbers. Part 2 shows where page numbers break, and builds bookmarks (cursors) for the kitchen's orders.

## Where we stopped
<!-- bite: af56f1f8-0a23-410a-bca9-e85957576625 -->

Transactions and Isolation 2 ended with a picture of Mama Put six months from now: thousands of orders, and `GET /orders` sending every single one. Here's what different people actually want from those lists:

1. **The kitchen screen**: pending orders, oldest first, 20 at a time, and it must never skip or repeat an order while new ones keep arriving.
2. **A customer on the phone app**: rice dishes, under ₦2,000, cheapest first.
3. **Someone searching**: "egusi".
4. **A slow phone on bad network**: only each dish's name and price, nothing else.

Remember the rule from [[backend/frameworks/fastapi/02-the-core-backend/003-routing|Routing]]: a path parameter says *which thing*, a query parameter says *how you want it*. All four wishes are "how", so all four are query parameters on the same two routes, `GET /menu` and `GET /orders`.

## Think of it like this
<!-- bite: edb3bbc5-6b8f-47e0-9b34-46abe6ca761f -->

Mama's notebook now has hundreds of pages of orders. When the kitchen asks "what's next?", she doesn't read them the whole book.

She opens to where they stopped, reads the next 20 (**pagination**). If they ask "only the pending ones" she skips the rest (**filtering**). "Anyone who ordered egusi?" she runs her finger down looking for the word (**searching**). "Oldest first" she reads from the top (**sorting**). And if they only need the dish name and quantity, she doesn't read out the customer's phone number (**field selection**).

**Where the picture stops working.** Mama can say "we stopped at page 12". With a list that keeps growing at the top, page 12 isn't the same page five minutes later. That's why the kitchen needs a bookmark, not a page number. We'll build both.

## Terms used in listing
<!-- bite: 9d17ba42-0562-4127-b942-186c60e4d49c -->

1. **Pagination**: This is splitting a long list into pages and returning one page per request.
2. **Limit**: This is how many items one page holds. The client chooses, within a maximum we set.
3. **Offset pagination**: This is also called **page-number pagination**. The client says "page 3" and we skip the first $(3 - 1) \times \text{limit}$ items. Easy to understand, and it lets you jump to any page.
4. **Filter**: This is a condition that keeps only some items, like `status=pending` or `max_price=2000`.
5. **Search**: This is matching items by text the user typed, like `q=egusi`.
6. **Sort**: This is the order items come back in, like `sort=-price_naira` (a minus sign means highest first).
7. **Field selection**: This is also called **sparse fieldsets**. The client lists the fields it wants, like `fields=id,name,price_naira`, and gets only those.
8. **Allow-list**: This is a fixed list of values we accept. Sort fields and selectable fields come from allow-lists, never straight from the client.

## Step 1: decide the query parameters
<!-- bite: a98da9e3-23e7-4d47-852e-8b8639fa868a -->

Write them down first, as a contract, before any code:

| Parameter | Example | Meaning |
|---|---|---|
| `page` | `page=2` | which page (menu only) |
| `limit` | `limit=20` | items per page, 1–100, default 20 |
| `cursor` | `cursor=eyJ0Ij...` | "after this bookmark" (orders only, part 2) |
| `available` | `available=true` | only dishes Mama is selling now |
| `min_price`, `max_price` | `max_price=2000` | price range in naira |
| `status` | `status=pending` | orders in that status (part 2) |
| `q` | `q=egusi` | search dish names |
| `sort` | `sort=price_naira,-name` | comma-separated, `-` means descending |
| `fields` | `fields=id,name,price_naira` | only these fields |

And the answer always looks like this:

```json
{
  "data": [ { "id": 2, "name": "Beans and plantain", "price_naira": 1200 } ],
  "meta": { "page": 1, "limit": 20, "total": 37, "totalPages": 2 }
}
```

That's the `{ data, meta }` envelope from [[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] earning its keep: there's a place for paging information that doesn't get mixed up with the dishes.

## Step 2: validate the menu's query
<!-- bite: be79ec61-3157-4e1d-92fa-b61bba204131 -->

Everything in a query string is text, and any of it could be nonsense, so it all goes through a model first. In FastAPI the model *is* the parameter declaration: `Annotated[ListMenuQuery, Query()]` tells FastAPI to fill one model from the query string, field by field, with the same door refusals as a body. In `app/menu/models.py`:

```python
from pydantic import BaseModel, ConfigDict, Field, field_validator

SORT_FIELDS = ("name", "price_naira", "created_at")
DISH_FIELDS = ("id", "name", "price_naira", "available", "portions_left")

SORT_COLUMNS = {
    "name": "name",
    "price_naira": "price_naira",
    "created_at": "created_at",
}

def _split(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]

class ListMenuQuery(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    page: int = Field(1, ge=1, le=10_000)
    limit: int = Field(20, ge=1, le=100)
    available: bool | None = None
    min_price: int | None = Field(default=None, ge=0)
    max_price: int | None = Field(default=None, ge=0)
    q: str | None = Field(default=None, min_length=1, max_length=50)
    sort: str = "name"
    fields: str | None = Field(default=None, max_length=200)

    @field_validator("sort")
    @classmethod
    def _sort_allowed(cls, value: str) -> str:
        for part in _split(value):
            if part.lstrip("-") not in SORT_FIELDS:
                raise ValueError(f"Sort by one of: {', '.join(SORT_FIELDS)}")
        return value

    @field_validator("fields")
    @classmethod
    def _fields_allowed(cls, value: str | None) -> str | None:
        if value is None:
            return value
        for part in _split(value):
            if part not in DISH_FIELDS:
                raise ValueError(f"Fields must be among: {', '.join(DISH_FIELDS)}")
        return value

    @field_validator("max_price")
    @classmethod
    def _max_ge_min(cls, value: int | None, info) -> int | None:
        minimum = info.data.get("min_price")
        if value is not None and minimum is not None and value < minimum:
            raise ValueError("max_price can't be less than min_price")
        return value
```

Take it piece by piece:

1. **`page` and `limit`** arrive as text (`"2"`); the `int` annotations coerce them, and both have a **maximum**. Without `le=100` on limit, someone sends `limit=1000000` and your server tries to build a million-item response. Limits are protection, not decoration.
2. **Defaults fill in** when a parameter is missing. Most requests won't say `page=1`, and that's fine.
3. **The sort validator** checks every comma-separated part, minus its optional `-`, against `SORT_FIELDS` — our **allow-list**. `sort=password` or `sort=1;DROP TABLE` is a 422 at the door, not a query. (422, not Express's 400: the door decision from Input Validation 1 applies to query models exactly as to bodies.)
4. **The fields validator** does the same for `fields`.
5. **The cross-field check** uses `info.data` (the fields parsed so far) to catch `min_price=3000&max_price=1000`, which can't match anything. Saying so — naming `max_price` in the query — is kinder than silently returning nothing.

Two smaller pieces complete the picture: the parsed sort specs and the options the repository receives. Still in `app/menu/models.py`:

```python
def parse_sort(text: str) -> list[tuple[str, str]]:
    specs = []
    for part in _split(text):
        direction = "desc" if part.startswith("-") else "asc"
        specs.append((SORT_COLUMNS[part.lstrip("-")], direction))
    return specs

class MenuListOptions(BaseModel):
    page: int = 1
    limit: int = 20
    available: bool | None = None
    min_price: int | None = None
    max_price: int | None = None
    q: str | None = None
    sort: list[tuple[str, str]] = [("name", "asc")]
```

`parse_sort` can only be called on a validated string (the route calls it after the door has checked the allow-list), so its `SORT_COLUMNS[...]` lookup cannot fail — the client chose *which of our words* to use, never the words themselves. `MenuListOptions` is the repository's input: the query model minus `fields` (field selection happens in the route, in Step 4), with `sort` already parsed into `(column, direction)` pairs. And a `Page` result joins the repository module:

```python
# app/menu/repository.py
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")

@dataclass
class Page(Generic[T]):
    items: list[T]
    total: int
```

The protocol's `list` becomes `async def list(self, options: MenuListOptions) -> Page[Dish]`. The in-memory repository implements the same options in plain code (filter, sort, slice — see the Practice), so tests keep working without a database.

## Step 3: offset pagination for the menu
<!-- bite: 74005619-6bb6-4e8e-9bed-df432f2fa1ab -->

The Postgres repository's `list` grows from "everything" to "the page you asked for". In `app/menu/pg_repository.py`, `list` is replaced by a query built from parts:

```python
def escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

async def list(self, options: MenuListOptions) -> Page[Dish]:
    where: list[str] = []
    values: list = []

    def add(value) -> str:
        values.append(value)
        return f"${len(values)}"

    if options.available is not None:
        where.append(f"available = {add(options.available)}")
    if options.min_price is not None:
        where.append(f"price_naira >= {add(options.min_price)}")
    if options.max_price is not None:
        where.append(f"price_naira <= {add(options.max_price)}")
    if options.q:
        where.append(f"name ILIKE {add('%' + escape_like(options.q) + '%')}")

    where_sql = f"WHERE {' AND '.join(where)}" if where else ""
    order_sql = ", ".join(
        f"{column} {direction.upper()}" for column, direction in options.sort
    ) + ", id ASC"

    async with self._pool.acquire() as conn:
        rows = await conn.fetch(
            f"""SELECT *, count(*) OVER () AS total
                  FROM dishes
                  {where_sql}
                 ORDER BY {order_sql}
                 LIMIT {add(options.limit)} OFFSET {add((options.page - 1) * options.limit)}""",
            *values,
        )
    total = rows[0]["total"] if rows else 0
    return Page(items=[to_dish(row) for row in rows], total=total)
```

This is the same safe pattern as `update` in Data with PostgreSQL 2, grown up. Read it with the two rules in mind:

1. **Every value goes through `add()`**, which appends it to `values` and hands back its placeholder (`$3`). The client's `max_price` or search text never touches the SQL text — the f-string interpolates only placeholders and our own column words.
2. **Every column name comes from our own constant** (`SORT_COLUMNS`, via the validated sort specs), never from the request.

Three smaller things worth noticing:

1. **`ILIKE`** is Postgres's case-insensitive "contains". `%egusi%` matches "Pounded yam and egusi". But `%` and `_` are special inside `LIKE` (any text, any one character), so a search for `50%` would match far too much. `escape_like` backslashes them — in the Python source above the replacements are written out character by character, because getting them wrong silently changes what searches mean.
2. **`, id ASC` at the end** is a **tie-breaker**. If two dishes cost the same, Postgres may return them in any order, and a dish can then appear on page 1 *and* page 2, or on neither. Sorting by `id` last makes the order fully decided. Every paginated list needs a tie-breaker.
3. **`count(*) OVER ()`** returns the total number of matching rows on every row, in the same query, so we don't need a second `SELECT count(*)`. It's how we fill in `total` and `totalPages`. (On an empty page there are no rows to carry it, so `total` reads 0 there — a known wart of the one-query trick, accepted until the Indexes lessons make a separate count cheap.)

The route builds `meta` (the service's `list` is now a pass-through taking options; `specials()` is re-expressed through it with `max_price=1499`):

```python
# app/menu/routes.py
import math
from typing import Annotated

from fastapi import Query

@menu_router.get("")
async def list_menu(query: Annotated[ListMenuQuery, Query()]):
    options = MenuListOptions(
        page=query.page,
        limit=query.limit,
        available=query.available,
        min_price=query.min_price,
        max_price=query.max_price,
        q=query.q,
        sort=parse_sort(query.sort),
    )
    page = await menu_service.list(options)
    fields = _split(query.fields) if query.fields else None
    return {
        "data": [pick(dish, fields) for dish in page.items],
        "meta": {
            "page": query.page,
            "limit": query.limit,
            "total": page.total,
            "totalPages": math.ceil(page.total / query.limit),
        },
    }
```

```bash
curl -s "http://127.0.0.1:8000/menu?max_price=2000&sort=price_naira&limit=2"
curl -s "http://127.0.0.1:8000/menu?q=EGUSI"
curl -s "http://127.0.0.1:8000/menu?sort=password"     # 422 validation_failed, not a query
```

## Seeing offset pagination
<!-- bite: 76b96bff-027c-4d48-8b59-809fceaf53b6 -->

Mama's menu has 37 dishes. Here are both pages at 20 per page.

![Offset pagination on 37 dishes, 20 per page: page 1 is OFFSET 0 LIMIT 20, page 2 is OFFSET 20 and holds the last 17, and meta says total 37 and totalPages 2](../../../images/fa-offset-page.svg)

## Step 4: field selection
<!-- bite: 9518cfb6-1600-4815-9160-25cfcf25e8bc -->

`pick` is small, in `app/shared/pick.py`:

```python
def pick(item, fields: list[str] | None) -> dict:
    data = item.model_dump() if hasattr(item, "model_dump") else dict(item)
    if not fields:
        return data
    picked = {"id": data["id"]}
    for field in fields:
        picked[field] = data[field]
    return picked
```

`GET /menu?fields=name,price_naira` now answers `{ "id": 1, "name": "Jollof rice", "price_naira": 1500 }` for each dish. We always keep `id`, because a client can't do much with an item it can't point back to.

Is this saving the database any work? No, we still read whole rows and drop fields at the end. For a dish with five small fields that's fine. The saving is in what travels over the network to a slow phone. If one field were huge (a long description, a photo), you'd also leave it out of the `SELECT`. And if clients choosing exactly the fields they want is the *main* thing your API does, that's GraphQL's whole idea, which we meet in [[backend/frameworks/fastapi/06-other-ways-to-talk/052-graphql-1|GraphQL 1]].

## The Python in this lesson
<!-- bite: 67c182bd-436f-41df-9cb4-9107b7d779f1 -->

1. **`Annotated[ListMenuQuery, Query()]`**: The parameter annotation plus metadata. `Query()` marks the model as filled from the query string, field by field; each field's own `Field(...)` constraints (types, ranges, defaults) become the door's rules, exactly as a body model behaves.
2. **`@field_validator("sort")`**: A classmethod validator hook: it receives the raw value, raises `ValueError` to refuse (Pydantic collects it as an issue at that field), or returns the value to keep. Validators run after built-in type checks and before cross-field checks.
3. **`info.data` in the `max_price` validator**: `ValidationInfo.data` holds the values parsed *so far* — including `min_price`, declared earlier. That is how a one-field validator expresses a two-field rule while keeping the error located at `max_price` in the query.
4. **`list[tuple[str, str]]` for sort specs**: A list of (column, direction) pairs, direction exactly `"asc"` or `"desc"` by construction in `parse_sort`. The repository interpolates only these two-word vocabularies into `ORDER BY`.
5. **`def add(value) -> str:` returning `f"${len(values)}"`**: A closure that remembers `values` and hands back the next placeholder. Every value in the query passes through it, so numbering can never be miscounted by hand.
6. **`count(*) OVER ()`**: A window function: the total over the filtered set, repeated on every returned row. One query answers both "this page" and "how many pages exist".

## The Python in this lesson, continued
<!-- bite: c8b32992-a2e0-4d93-8cb5-0f64f820f6e0 -->

The rest of the Python this lesson used.

7. **`@dataclass class Page(Generic[T])`**: A generic dataclass: `Page[Dish]` is a page of dishes with the same shape for any item type. `@dataclass` generates the constructor; `Generic[T]` ties `items` and the caller's type together for readers and checkers.
8. **`math.ceil(page.total / query.limit)`**: Rounds up, so 37 dishes at 20 per page is 2 pages, not 1.85.
9. **`hasattr(item, "model_dump")` in `pick`**: Duck-typing at the boundary: Pydantic models dump themselves; anything mapping-like converts with `dict(...)`. The helper stays honest about accepting either.
10. **`_split` reused for sort and fields**: One parsing habit (comma, trim, drop empties) behind both validators — write the idea once, use it twice, as orders will in part 2.

## Your project so far
<!-- bite: 685d40c7-6d6c-449e-8508-6359b6724f3f -->

```text
mama-put/
└── app/
    ├── menu/
    │   ├── models.py             ← ListMenuQuery (page/limit/filters/q/sort/fields + validators),
    │   │                            SORT/DISH allow-lists, parse_sort, MenuListOptions
    │   ├── repository.py         ← Page[T]; list(options) on the protocol; in-memory does
    │   │                            the same filtering in plain code
    │   ├── pg_repository.py      ← list(): safe WHERE, ORDER BY with tie-breaker,
    │   │                            LIMIT/OFFSET placeholders, count(*) OVER ()
    │   ├── service.py            ← list(options) pass-through; specials via max_price
    │   └── routes.py             ← GET / returns { data, meta: { page, limit, total, totalPages } }
    └── shared/
        └── pick.py               ← NEW: field selection (id always kept)
```

Only the changed files are shown. Orders still list everything; part 2 fixes that.

## Common mistakes
<!-- bite: 74918c59-6e27-4eb3-910b-b5a6da932d5e -->

1. **No maximum `limit`.** One request for a million rows can take the server down. Cap it.
2. **No tie-breaker in `ORDER BY`.** Items jump between pages. Always end with a unique column like `id`.
3. **Sort fields straight from the client.** `ORDER BY {sort}` with the client's text is SQL injection. Allow-list, then look up your own column name.
4. **Forgetting to escape `%` and `_` in searches.** The search works, just wrongly.
5. **A different list shape on each route.** Every list is `{ data, meta }` — and note the menu's old `available`/`max_price` params from Routing/Input Validation are subsumed by `ListMenuQuery` now; retire them from the handler signature rather than leaving two contracts.

## Check your understanding
<!-- bite: 3f073318-c092-47d3-9956-0d836d49bf5a -->

Try each one before you open the answer.

1. <!-- q: mcq id="ca3495e5" -->
   Why does Mama Put cap `limit` at 100?

   - [x] To protect the server and database from one huge request
   - [ ] Because Postgres can't return more than 100 rows
   - [ ] Because JSON can't hold more than 100 items
   - [ ] To make clients page faster

   <details><summary>Answer</summary>

   Without a cap, one request could ask for every row there is and tie up the server and the database.

   </details>

2. <!-- q: open id="c68a11a9" -->
   The menu is sorted by `price_naira`, and three dishes cost ₦1,500. What can go wrong without `id ASC` at the end of the `ORDER BY`?

   <details><summary>Answer</summary>

   Postgres may return those three in a different order each time, so one can appear on two pages, or be skipped. `id` makes the order fully decided.

   </details>

3. <!-- q: mcq id="6c2ee4d2" -->
   A client sends `GET /menu?sort=-price_naira`. The allow-list has `name`, `price_naira` and `created_at`. What happens?

   - [x] The menu comes back sorted by price, highest first
   - [ ] 422: price_naira isn't on the allow-list
   - [ ] The menu comes back unsorted
   - [ ] 500: Postgres rejects the column

   <details><summary>Answer</summary>

   `price_naira` is the API's own name on the allow-list; the leading `-` means descending, and the column word in the SQL comes from our `SORT_COLUMNS` lookup, never from the client. (Sending a name *not* listed, like `sort=password`, is the 422 case.)

   </details>

4. <!-- q: exact id="db44b5d3" answer="2" accept="two" -->
   The menu has 37 dishes and the client asks for `limit=20`. What is `meta.totalPages`?

   <details><summary>Answer</summary>

   2: twenty on page 1 and seventeen on page 2 — `math.ceil(37 / 20)`.

   </details>

5. <!-- q: exact id="6d77af4a" answer="60" -->
   With offset pagination and `limit=20`, how many rows does `page=4` skip (the OFFSET)?

   <details><summary>Answer</summary>

   $(4 - 1) \times 20 = 60$.

   </details>

## Practice
<!-- bite: c0d007bb-bb1b-424a-80c4-c0d60746be8f -->

1. Add a customer-facing filter `GET /menu?ids=1,3,7` that returns just those dishes (useful for showing a cart). Cap it at 50 ids, allow only digits in each (a validator on a new `ids` field of `ListMenuQuery`, parsed to `list[int]` on `MenuListOptions`), and filter with `id = ANY($n)` taking the whole list as one placeholder value in the Postgres repository (plain membership in the in-memory one).
2. Search for `q=50%` and check you get dishes with "50%" in the name, not every dish.

**Done when** `ids=1,3` returns those two dishes, `ids=1,abc` gets a 422 naming `ids`, and `q=50%` doesn't match everything.

## Before moving on
<!-- bite: 0ecdd7d1-f23a-4b58-8c34-22284645ec40 -->

The menu can now be filtered, searched, sorted, trimmed to the fields a phone needs, and paged with page numbers.

But the kitchen screen has a harder list. Orders arrive and get marked ready all the time, and the cook must never skip or repeat one.

**Next:** [[backend/frameworks/fastapi/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]. Why page numbers lie on a changing list, and the bookmark that doesn't.

## Related
<!-- bite: 633e5cb6-fed2-43e7-ad36-01a14d9fb7fb -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing resources and their query parameters
- [[backend/frameworks/fastapi/02-the-core-backend/016-transactions-and-isolation-2|Previous: Transactions and Isolation 2]]

## About this lesson
<!-- bite: a7497cdb-6279-4b36-95e2-eba139a36071 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]] in FastAPI/Pydantic idiom, and not run. Query validation is one `Annotated[ListMenuQuery, Query()]` model (allow-list validators included), so bad sorts/fields answer the door's 422 `validation_failed`, not a 400. Live-check risks: model-as-query-params support in the installed FastAPI version, `info.data` availability in the cross-field validator, `count(*) OVER ()` coming back as `int` from asyncpg, and the empty-page `total` wart noted in Step 3.
- **Level:** Intermediate. Lesson 17, part 1 of 2 on listing, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the query-parameter contract, validating list queries with allow-lists, safe dynamic `WHERE` and `ORDER BY` with numbered placeholders, escaping `LIKE` searches, offset pagination with `total`, and field selection.
