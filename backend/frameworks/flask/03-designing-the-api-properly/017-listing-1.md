---
id: 5aaa271a-3b90-46fc-bbc0-d388c2f33165
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages

**Pagination, filtering, searching, sorting and field selection are the five ways a client asks for *part* of a list instead of all of it.**

## Before you start
<!-- bite: 6394a43e-31bd-4f06-83bc-fa502507c57f -->

You should have Postgres working from [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], with the menu and orders in the database, and the door models from [[backend/frameworks/flask/02-the-core-backend/007-validation-1|Input Validation 1]].

After this lesson you will be able to:

1. Write down a list's query parameters as a contract before any code.
2. Turn filter, search, sort and field query parameters into SQL without ever letting the client write SQL — including the one place identifiers need psycopg's `sql.Identifier`, because names can never be bound parameters.
3. Page through the menu with offset pagination, with paging information in `meta`.

## What pagination, filtering, searching, sorting and field selection are
<!-- bite: 453fa9af-a942-48b0-a13e-5034e31bfb1c -->

Mama Put's data lives in Postgres now, but `GET /menu` still sends every dish at once. So how does a client ask for only *part* of a list — the cheap rice dishes, sorted, 20 at a time — without ever writing SQL itself? **Pagination gives it a page at a time, filtering keeps only matching items, searching matches by text, sorting chooses the order, and field selection chooses which fields of each item come back.** You use them every day without thinking. Scrolling a shop's products 20 at a time, ticking "under ₦5,000", typing "rice" in a search box, choosing "newest first". Every one of those is a query parameter the backend has to understand.

This is part 1 of 2. Here we build all five for the menu, with page numbers. Part 2 shows where page numbers break, and builds bookmarks (cursors) for the kitchen's orders.

## Where we stopped
<!-- bite: fd2a44eb-9eec-465f-a038-1646ad3750f6 -->

Data with PostgreSQL 3 ended with a picture of Mama Put six months from now: thousands of orders, and `GET /orders` sending every single one. Here's what different people actually want from those lists:

1. **The kitchen screen**: pending orders, oldest first, 20 at a time, and it must never skip or repeat an order while new ones keep arriving.
2. **A customer on the phone app**: rice dishes, under ₦2,000, cheapest first.
3. **Someone searching**: "egusi".
4. **A slow phone on bad network**: only each dish's name and price, nothing else.

Remember the rule from [[backend/frameworks/flask/02-the-core-backend/003-routing|Routing]]: a path parameter says *which thing*, a query parameter says *how you want it*. All four wishes are "how", so all four are query parameters on the same two routes, `GET /menu` and `GET /orders`.

## Think of it like this
<!-- bite: 3c839a5b-c57f-41cb-bc4a-90ad46128203 -->

Mama's notebook now has hundreds of pages of orders. When the kitchen asks "what's next?", she doesn't read them the whole book.

She opens to where they stopped, reads the next 20 (**pagination**). If they ask "only the pending ones" she skips the rest (**filtering**). "Anyone who ordered egusi?" she runs her finger down looking for the word (**searching**). "Oldest first" she reads from the top (**sorting**). And if they only need the dish name and quantity, she doesn't read out the customer's phone number (**field selection**).

**Where the picture stops working.** Mama can say "we stopped at page 12". With a list that keeps growing at the top, page 12 isn't the same page five minutes later. That's why the kitchen needs a bookmark, not a page number. We'll build both.

## Terms used in listing
<!-- bite: 859daed8-d1fd-4f4e-85f1-d167c9d7844e -->

1. **Pagination**: This is splitting a long list into pages and returning one page per request.
2. **Limit**: This is how many items one page holds. The client chooses, within a maximum we set.
3. **Offset pagination**: This is also called **page-number pagination**. The client says "page 3" and we skip the first `(3 − 1) × limit` items. Easy to understand, and it lets you jump to any page.
4. **Filter**: This is a condition that keeps only some items, like `status=pending` or `max_price=2000`.
5. **Search**: This is matching items by text the user typed, like `q=egusi`.
6. **Sort**: This is the order items come back in, like `sort=-price_naira` (a minus sign means highest first).
7. **Field selection**: This is also called **sparse fieldsets**. The client lists the fields it wants, like `fields=id,name,price_naira`, and gets only those.
8. **Allow-list**: This is a fixed list of values we accept. Sort fields and selectable fields come from allow-lists, never straight from the client.
9. **Identifier**: This is a column or table *name* in SQL, as opposed to a value. Bound parameters (`%s`) carry values only — Postgres will never accept a column name through one — so names are composed with psycopg's `sql.Identifier`, from allow-listed words only.

## Step 1: decide the query parameters
<!-- bite: d0056033-4045-4ccd-b7f1-069a1b7cce94 -->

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

That's the `{ data, meta }` envelope from [[backend/frameworks/flask/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] earning its keep: there's a place for paging information that doesn't get mixed up with the dishes.

## Step 2: validate the menu's query
<!-- bite: ef6bc10c-5adc-4e93-b65d-cda3457992b1 -->

Everything in a query string is text, and any of it could be nonsense, so it all goes through the door model first — there is no framework schema here, which is exactly why the model in Input Validation 1 had to be *our* choice, stated aloud. `app/menu/schemas.py`:

```python
from pydantic import Field, field_validator, model_validator

DISH_SORT_FIELDS = ("name", "price_naira", "created_at")
DISH_FIELDS = ("id", "name", "price_naira", "available", "portions_left")


def _parse_sort(value):
    parts = [part.strip() for part in value.split(",") if part.strip()]
    parsed = []
    for part in parts:
        descending = part.startswith("-")
        field = part[1:] if descending else part
        if field not in DISH_SORT_FIELDS:
            raise ValueError(f"Sort by one of: {', '.join(DISH_SORT_FIELDS)}")
        parsed.append((field, "desc" if descending else "asc"))
    return parsed


def _parse_fields(value):
    fields = [part.strip() for part in value.split(",") if part.strip()]
    for field in fields:
        if field not in DISH_FIELDS:
            raise ValueError(f"Fields must be among: {', '.join(DISH_FIELDS)}")
    return fields


class ListMenuQuery(BaseModel):
    model_config = ConfigDict(extra="ignore")

    page: int = Field(default=1, ge=1, le=10_000)
    limit: int = Field(default=20, ge=1, le=100)
    available: bool | None = None
    min_price: int | None = Field(default=None, ge=0)
    max_price: int | None = Field(default=None, ge=0)
    q: str | None = Field(default=None, min_length=1, max_length=50)
    sort: list[tuple[str, str]] = Field(default=[("name", "asc")])
    fields: list[str] | None = None

    @field_validator("sort", mode="before")
    @classmethod
    def parse_sort(cls, value):
        return _parse_sort(value) if isinstance(value, str) else value

    @field_validator("fields", mode="before")
    @classmethod
    def parse_fields(cls, value):
        return _parse_fields(value) if isinstance(value, str) else value

    @model_validator(mode="after")
    def price_range(self):
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price can't be more than max_price")
        return self
```

Take it piece by piece:

1. **`page` and `limit`** are lax ints (query text *should* coerce here, per Input Validation 1's rule: strict for bodies, coercion for URLs). Both have a **maximum**. Without `le=100` on limit, someone sends `limit=1000000` and your server tries to build a million-item response. Limits are protection, not decoration.
2. **Defaults** fill in when the parameter is missing. Most requests won't say `page=1`, and that's fine.
3. **`_parse_sort`** turns `"price_naira,-name"` into `[("price_naira", "asc"), ("name", "desc")]`. Each field is checked against the **allow-list** before it becomes a term. `sort=password` or `sort=1;DROP` is a 400 at the door (`ValueError` inside a validator becomes a pydantic issue at `sort`), not a query.
4. **`_parse_fields`** turns `"id,name"` into a list, also against an allow-list.
5. **The `model_validator`** catches `min_price=3000&max_price=1000`, which can't match anything. Saying so is kinder than silently returning nothing.

Why helpers instead of inline checks? Because orders need the same parsing with different allowed words. Write the idea once, use it twice.

## Step 3: offset pagination for the menu
<!-- bite: 2d58df96-9258-4416-b528-b6a9cf43411d -->

The repository's `list` grows from "everything" to "the page you asked for" — signature `list(options) -> (items, total)`, where `options` is the validated model. In `app/menu/pg_repository.py` the query is composed, and this is where the identifier lesson lives:

```python
from psycopg import sql

SORT_COLUMNS = {
    "name": "name",
    "price_naira": "price_naira",
    "created_at": "created_at",
}
SELECT_COLUMNS = ("id", "name", "price_naira", "available", "portions_left")


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def list(self, options):
    where_parts = []
    params = []
    if options.available is not None:
        where_parts.append(sql.SQL("available = %s"))
        params.append(options.available)
    if options.min_price is not None:
        where_parts.append(sql.SQL("price_naira >= %s"))
        params.append(options.min_price)
    if options.max_price is not None:
        where_parts.append(sql.SQL("price_naira <= %s"))
        params.append(options.max_price)
    if options.q:
        where_parts.append(sql.SQL("name ILIKE %s"))
        params.append(f"%{_escape_like(options.q)}%")

    order_terms = [
        sql.SQL("{} {}").format(
            sql.Identifier(SORT_COLUMNS[field]), sql.SQL(direction.upper())
        )
        for field, direction in options.sort
    ]
    order_terms.append(sql.SQL("id ASC"))

    where_sql = (
        sql.SQL("WHERE {}").format(sql.SQL(" AND ").join(where_parts))
        if where_parts
        else sql.SQL("")
    )
    query = sql.SQL(
        "SELECT {}, count(*) OVER () AS total FROM dishes {} ORDER BY {} LIMIT %s OFFSET %s"
    ).format(
        sql.SQL(", ").join(sql.Identifier(column) for column in SELECT_COLUMNS),
        where_sql,
        sql.SQL(", ").join(order_terms),
    )
    params.extend([options.limit, (options.page - 1) * options.limit])

    with self._pool.connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params)
            rows = cur.fetchall()

    total = rows[0].pop("total") if rows else 0
    return rows, total
```

Read it with the two rules in mind:

1. **Every value goes through the params list**, beside `%s` placeholders. The client's `max_price` or search text never touches the SQL text.
2. **Every column name comes from our own constant**, wrapped in `sql.Identifier`. And here is *why identifiers need their own mechanism*: Postgres binds **values**, never names. `ORDER BY %s` with the string `"price_naira"` would ask Postgres to sort by a constant string — legal, useless, and a classic misunderstanding. `col = %s` works because the *value* travels separately; a column name is part of the statement's structure, so it must be composed as structure — an `Identifier` built from an allow-listed word, never from raw client text. `sort=password` never gets this far: the door model refused it in Step 2. Two locks, same door, as always.

Three smaller things worth noticing:

1. **`ILIKE`** is Postgres's case-insensitive "contains". `%egusi%` matches "Pounded yam and egusi". But `%` and `_` are special inside `LIKE` (any text, any one character), so a search for `100%` would match far too much. `_escape_like` backslash-escapes them (and the escape character itself) so they're treated as plain characters.
2. **The `id ASC` tie-breaker.** If two dishes cost the same, Postgres may return them in any order, and a dish can then appear on page 1 *and* page 2, or on neither. Sorting by `id` last makes the order fully decided. Every paginated list needs a tie-breaker.
3. **`count(*) OVER ()`** returns the total number of matching rows on every row, in the same query, so we don't need a second `SELECT count(*)`. It's how we fill in `total` and `totalPages`. (An empty page has no rows to carry it, hence the `else 0`.)

The service passes the validated options through (the in-memory repository does the same filtering in plain code for tests), and the route builds `meta`:

```python
    @menu_bp.get("")
    def list_menu():
        query = parse_query(ListMenuQuery)
        items, total = menu_service.list(query)
        return ok(
            [pick(item, query.fields) for item in items],
            meta={
                "page": query.page,
                "limit": query.limit,
                "total": total,
                "totalPages": -(-total // query.limit),
            },
        )
```

```bash
curl -s "http://127.0.0.1:5000/menu?max_price=2000&sort=price_naira&limit=2"
curl -s "http://127.0.0.1:5000/menu?q=EGUSI"
curl -s "http://127.0.0.1:5000/menu?sort=password"     # 400, not a query
```

## Seeing offset pagination
<!-- bite: f81a8b40-7cb2-4a4f-add7-723d54a31701 -->

Mama's menu has 37 dishes. Here are both pages at 20 per page.

![Offset pagination on 37 dishes, 20 per page: page 1 is OFFSET 0 LIMIT 20, page 2 is OFFSET 20 and holds the last 17, and meta says total 37 and totalPages 2](../../../images/fl-offset-page.svg)

## Step 4: field selection
<!-- bite: b0b55113-96a8-4335-a898-79e9c383b4ad -->

`app/shared/pick.py`:

```python
def pick(item: dict, fields: list[str] | None) -> dict:
    if not fields:
        return item
    picked = {"id": item["id"]}
    for field in fields:
        picked[field] = item[field]
    return picked
```

`GET /menu?fields=name,price_naira` now answers `{ "id": 1, "name": "Jollof rice", "price_naira": 1500 }` for each dish. We always keep `id`, because a client can't do much with an item it can't point back to.

Is this saving the database any work? No, we still read whole rows and drop fields at the end. For a dish with five small fields that's fine. The saving is in what travels over the network to a slow phone. If one field were huge (a long description, a photo), you'd also leave it out of the `SELECT`. And if clients choosing exactly the fields they want is the *main* thing your API does, that's GraphQL's whole idea, which we meet in [[backend/frameworks/flask/06-other-ways-to-talk/052-graphql-1|GraphQL 1]].

## The Python in this lesson
<!-- bite: 4a80e373-198e-425a-8033-2b4400dd96c4 -->

1. **`@field_validator("sort", mode="before")`**: Runs *before* pydantic's own checking, receiving the raw query text. It turns `"price_naira,-name"` into the parsed list — or raises `ValueError`, which pydantic records as an issue at `sort`. The `isinstance(value, str)` guard lets the already-parsed default pass through untouched on later validations.
2. **`list[tuple[str, str]]` as a field type**: The annotation is documentation the validator enforces by construction — after validation, `options.sort` really is pairs of (field, direction), both from our allow-lists.
3. **`sql.Identifier(column)`**: psycopg's wrapper marking text as a *name*, quoted correctly. It is the only client-adjacent text allowed into statement structure, and only built from allow-listed words.
4. **`sql.SQL(...).format(...)`**: Composes a query from trusted fragments and identifiers. Values still travel in the separate params sequence — composition is for *structure*, binding is for *data*, and psycopg keeps the two channels distinct.
5. **`-(-total // limit)`**: Ceiling division without importing `math`: floor-divide the negation. 37 dishes at 20 per page is 2 pages, not 1.
6. **`rows[0].pop("total")`**: `OVER ()` put the count on every row; the first row's copy is read and removed so items don't carry a stray `total` field into responses.

## Your project so far
<!-- bite: 7d488ccc-dfd9-4af3-aa4d-e0c7da0e0956 -->

```text
mama-put/
└── app/
    ├── menu/
    │   ├── schemas.py            ← ListMenuQuery: page, limit, filters, q, sort, fields (allow-listed)
    │   ├── repository.py         ← protocol: list(options) -> (items, total); in-memory filters in plain code
    │   ├── pg_repository.py      ← list(): safe WHERE, composed ORDER BY with tie-breaker, LIMIT/OFFSET, total
    │   ├── service.py
    │   └── routes.py             ← GET / returns { data, meta: { page, limit, total, totalPages } }
    └── shared/
        └── pick.py               ← NEW: field selection
```

Only the changed files are shown. Orders still list everything; part 2 fixes that.

## Common mistakes
<!-- bite: a7f8f0ab-c03e-4579-a902-aadb9ebaf1b2 -->

1. **No maximum `limit`.** One request for a million rows can take the server down. Cap it.
2. **No tie-breaker in `ORDER BY`.** Items jump between pages. Always end with a unique column like `id`.
3. **Binding a sort column as `%s` — or pasting it.** `%s` sorts by a constant; pasting is injection. Allow-list the word, compose it as an `Identifier`.
4. **Forgetting to escape `%` and `_` in searches.** The search works, just wrongly.
5. **A different list shape on each route.** Every list is `{ data, meta }`.

## Check your understanding
<!-- bite: e09ac9d4-804a-4a65-80fd-4a99c1835091 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8e1e8926" -->
   Why does Mama Put cap `limit` at 100?

   - [x] To protect the server and database from one huge request
   - [ ] Because Postgres can't return more than 100 rows
   - [ ] Because JSON can't hold more than 100 items
   - [ ] To make clients page faster

   <details><summary>Answer</summary>

   Without a cap, one request could ask for every row there is and tie up the server and the database building the answer.

   </details>

2. <!-- q: open id="59bfdd36" -->
   The menu is sorted by `price_naira`, and three dishes cost ₦1,500. What can go wrong without `id ASC` at the end of the `ORDER BY`?

   <details><summary>Answer</summary>

   Postgres may return those three in a different order each time, so one can appear on two pages, or be skipped. `id` makes the order fully decided.

   </details>

3. <!-- q: mcq id="2f9b7a75" -->
   A client sends `GET /menu?sort=password`. The allow-list has `name`, `price_naira` and `created_at`. What happens?

   - [x] 400: `password` isn't on the allow-list, refused by the door model before any SQL exists
   - [ ] The menu comes back sorted by a password column
   - [ ] The menu comes back unsorted
   - [ ] 500: Postgres rejects the column

   <details><summary>Answer</summary>

   The client only ever chooses among our words; the database's structure is composed from our constants. Nothing the client sends reaches the SQL as text — not as a value, and not as an identifier either.

   </details>

4. <!-- q: exact id="46ac598d" answer="2" accept="two" -->
   The menu has 37 dishes and the client asks for `limit=20`. What is `meta.totalPages`?

   <details><summary>Answer</summary>

   2: twenty on page 1 and seventeen on page 2 — ceiling division, `-(-37 // 20)`.

   </details>

5. <!-- q: exact id="bb8c748d" answer="60" -->
   With offset pagination and `limit=20`, how many rows does `page=4` skip (the OFFSET)?

   <details><summary>Answer</summary>

   `(4 − 1) × 20` = 60.

   </details>

6. <!-- q: open id="a802c24c" -->
   Why can't the sort column be sent to Postgres as a `%s` parameter like the filter values are?

   <details><summary>Answer</summary>

   Bound parameters carry *values*; identifiers are part of the statement's structure. `ORDER BY %s` with `"price_naira"` would sort by that constant string for every row — legal and useless. Column names must be composed structurally, which is what psycopg's `sql.Identifier` is for — built only from allow-listed words.

   </details>

## Practice
<!-- bite: ab4eda5c-2dfc-4a9e-b4ad-e1f4d3e2b864 -->

1. Add a customer-facing filter `GET /menu?ids=1,3,7` that returns just those dishes (useful for showing a cart). Cap it at 50 ids, and allow only digits in each.
2. Search for `q=50%` and check you get dishes with "50%" in the name, not every dish.

**Done when** `ids=1,3` returns those two dishes, `ids=1,abc` gets a 400, and `q=50%` doesn't match everything.

## Before moving on
<!-- bite: 9331b59c-2555-4d89-887c-59651ad4d98f -->

The menu can now be filtered, searched, sorted, trimmed to the fields a phone needs, and paged with page numbers.

But the kitchen screen has a harder list. Orders arrive and get marked ready all the time, and the cook must never skip or repeat one.

**Next:** [[backend/frameworks/flask/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]. Why page numbers lie on a changing list, and the bookmark that doesn't.

## Related
<!-- bite: 47fefbbd-99c4-44c7-947f-43c731a718b3 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: designing resources and their query parameters
- [[backend/frameworks/flask/02-the-core-backend/016-transactions-and-isolation-2|Previous: Transactions and Isolation 2]]

## About this lesson
<!-- bite: 7d2e5492-b16f-4887-b51d-c230d4666c99 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1]] in Flask idiom (door-model field validators for sort/fields allow-lists, psycopg `sql.Composed`/`Identifier` where Express interpolates allow-listed names), and not run as a whole. Verified in scratch while writing on a scratch Postgres: allow-list refusals at the door, `Identifier` composition for sort columns, `count(*) OVER ()` totals, tie-breaker paging, and `ILIKE` escaping. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Intermediate. Lesson 17, part 1 of 2 on listing, in [[backend/frameworks/flask/index|Flask]]. Covers the query-parameter contract, validating list queries with allow-lists in door models, safe dynamic `WHERE` and composed `ORDER BY` (identifiers vs bound values), escaping `LIKE` searches, offset pagination with `total`, and field selection.
