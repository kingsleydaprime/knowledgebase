---
id: 3fd09ac2-33dd-4ec9-bd4d-e04729907d1b
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages

**Pagination, filtering, searching, sorting and field selection are the five ways a client asks for *part* of a list instead of all of it.**

## Before you start
<!-- bite: 31fd3ca9-d7ca-48fa-84c5-4b11b1e16d89 -->

You should have Postgres working from [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], with the menu and orders in the database.

After this lesson you will be able to:

1. Write down a list's query parameters as a contract before any code.
2. Turn filter, search, sort and field query parameters into SQL without ever letting the client write SQL.
3. Page through the menu with offset pagination, with paging information in `meta`.

## What pagination, filtering, searching, sorting and field selection are
<!-- bite: 2aa7abbf-c4b7-49b3-ae1a-744ff9011135 -->

Mama Put's data lives in Postgres now, but `GET /menu` still sends every dish at once. So how does a client ask for only *part* of a list, the cheap rice dishes, sorted, 20 at a time, without ever writing SQL itself? **Pagination gives it a page at a time, filtering keeps only matching items, searching matches by text, sorting chooses the order, and field selection chooses which fields of each item come back.** You use them every day without thinking. Scrolling a shop's products 20 at a time, ticking "under ₦5,000", typing "rice" in a search box, choosing "newest first". Every one of those is a query parameter the backend has to understand.

This is part 1 of 2. Here we build all five for the menu, with page numbers. Part 2 shows where page numbers break, and builds bookmarks (cursors) for the kitchen's orders.

## Where we stopped
<!-- bite: 3e2cab34-dcb8-4215-9972-b3b42b6ddc35 -->

Data with PostgreSQL 3 ended with a picture of Mama Put six months from now: thousands of orders, and `GET /orders` sending every single one. Here's what different people actually want from those lists:

1. **The kitchen screen**: pending orders, oldest first, 20 at a time, and it must never skip or repeat an order while new ones keep arriving.
2. **A customer on the phone app**: rice dishes, under ₦2,000, cheapest first.
3. **Someone searching**: "egusi".
4. **A slow phone on bad network**: only each dish's name and price, nothing else.

Remember the rule from [[backend/frameworks/express/02-the-core-backend/003-routing|Routing]]: a path parameter says *which thing*, a query parameter says *how you want it*. All four wishes are "how", so all four are query parameters on the same two routes, `GET /menu` and `GET /orders`.

## Think of it like this
<!-- bite: 8c7db051-9086-42fb-a836-ca1df4964089 -->

Mama's notebook now has hundreds of pages of orders. When the kitchen asks "what's next?", she doesn't read them the whole book.

She opens to where they stopped, reads the next 20 (**pagination**). If they ask "only the pending ones" she skips the rest (**filtering**). "Anyone who ordered egusi?" she runs her finger down looking for the word (**searching**). "Oldest first" she reads from the top (**sorting**). And if they only need the dish name and quantity, she doesn't read out the customer's phone number (**field selection**).

**Where the picture stops working.** Mama can say "we stopped at page 12". With a list that keeps growing at the top, page 12 isn't the same page five minutes later. That's why the kitchen needs a bookmark, not a page number. We'll build both.

## Terms used in listing
<!-- bite: 6b96376b-63de-473b-81d7-fc28aad1670d -->

1. **Pagination**: This is splitting a long list into pages and returning one page per request.
2. **Limit**: This is how many items one page holds. The client chooses, within a maximum we set.
3. **Offset pagination**: This is also called **page-number pagination**. The client says "page 3" and we skip the first `(3 − 1) × limit` items. Easy to understand, and it lets you jump to any page.
4. **Filter**: This is a condition that keeps only some items, like `status=pending` or `maxPrice=2000`.
5. **Search**: This is matching items by text the user typed, like `q=egusi`.
6. **Sort**: This is the order items come back in, like `sort=-priceNaira` (a minus sign means highest first).
7. **Field selection**: This is also called **sparse fieldsets**. The client lists the fields it wants, like `fields=id,name,priceNaira`, and gets only those.
8. **Allow-list**: This is a fixed list of values we accept. Sort fields and selectable fields come from allow-lists, never straight from the client.

## Step 1: decide the query parameters
<!-- bite: 23cb2962-94c2-4c06-9126-f2c7b517788d -->

Write them down first, as a contract, before any code:

| Parameter | Example | Meaning |
|---|---|---|
| `page` | `page=2` | which page (menu only) |
| `limit` | `limit=20` | items per page, 1–100, default 20 |
| `cursor` | `cursor=eyJ0Ij...` | "after this bookmark" (orders only) |
| `available` | `available=true` | only dishes Mama is selling now |
| `minPrice`, `maxPrice` | `maxPrice=2000` | price range in naira |
| `status` | `status=pending` | orders in that status |
| `q` | `q=egusi` | search dish names |
| `sort` | `sort=priceNaira,-name` | comma-separated, `-` means descending |
| `fields` | `fields=id,name,priceNaira` | only these fields |

And the answer always looks like this:

```json
{
  "data": [ { "id": "2", "name": "Beans and plantain", "priceNaira": 1200 } ],
  "meta": { "page": 1, "limit": 20, "total": 37, "totalPages": 2 }
}
```

That's the `{ data, meta }` envelope from [[backend/frameworks/express/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]] earning its keep: there's a place for paging information that doesn't get mixed up with the dishes.

## Step 2: validate the menu's query
<!-- bite: 37cc5fa2-1f23-45d6-a76d-cf59713eacc1 -->

Everything in a query string is text, and any of it could be nonsense, so it all goes through zod first. `src/menu/menu.schemas.ts`:

```ts
const DISH_SORT_FIELDS = ["name", "priceNaira", "createdAt"] as const;
const DISH_FIELDS = ["id", "name", "priceNaira", "available", "portionsLeft"] as const;

const sortList = <F extends string>(allowed: readonly F[]) =>
  z
    .string()
    .max(100)
    .transform((value) => value.split(",").map((part) => part.trim()).filter(Boolean))
    .pipe(
      z.array(
        z.string().refine((part) => allowed.includes(part.replace(/^-/, "") as F), {
          message: `Sort by one of: ${allowed.join(", ")}`,
        }),
      ),
    )
    .transform((parts) =>
      parts.map((part) => ({
        field: part.replace(/^-/, "") as F,
        direction: part.startsWith("-") ? ("desc" as const) : ("asc" as const),
      })),
    );

const fieldList = <F extends string>(allowed: readonly F[]) =>
  z
    .string()
    .max(200)
    .transform((value) => value.split(",").map((part) => part.trim()).filter(Boolean))
    .pipe(z.array(z.enum(allowed as unknown as [F, ...F[]])));

export const ListMenuQuerySchema = z
  .object({
    page: z.coerce.number().int().min(1).max(10_000).default(1),
    limit: z.coerce.number().int().min(1).max(100).default(20),
    available: z.stringbool().optional(),
    minPrice: z.coerce.number().int().min(0).optional(),
    maxPrice: z.coerce.number().int().min(0).optional(),
    q: z.string().trim().min(1).max(50).optional(),
    sort: sortList(DISH_SORT_FIELDS).default([{ field: "name", direction: "asc" }]),
    fields: fieldList(DISH_FIELDS).optional(),
  })
  .refine((query) => query.minPrice === undefined || query.maxPrice === undefined || query.minPrice <= query.maxPrice, {
    message: "minPrice can't be more than maxPrice",
    path: ["minPrice"],
  });

export type ListMenuQuery = z.infer<typeof ListMenuQuerySchema>;
```

That looks like a lot, so take it piece by piece:

1. **`page` and `limit`** use `z.coerce.number()`, because `"2"` arrives as text. Both have a **maximum**. Without `max(100)`, someone sends `limit=1000000` and your server tries to build a million-item response. Limits are protection, not decoration.
2. **`.default(...)`** fills in a value when the parameter is missing. Most requests won't say `page=1`, and that's fine.
3. **`sortList`** turns `"priceNaira,-name"` into `[{ field: "priceNaira", direction: "asc" }, { field: "name", direction: "desc" }]`. Each field is checked against the **allow-list**. `sort=password` or `sort=1;DROP TABLE` is a 400, not a query.
4. **`fieldList`** turns `"id,name"` into `["id", "name"]`, also against an allow-list.
5. **The `refine`** catches `minPrice=3000&maxPrice=1000`, which can't match anything. Saying so is kinder than silently returning nothing.

Why build `sortList` and `fieldList` as functions? Because orders need the same thing with different allowed fields. Write the idea once, use it twice.

## Step 3: offset pagination for the menu
<!-- bite: 33efd493-9f6b-404a-94db-043fc0b78e74 -->

The repository's `list` grows from "everything" to "the page you asked for". `src/menu/menu.types.ts`:

```ts
export type MenuListOptions = Omit<ListMenuQuery, "fields">;
export type Page<T> = { items: T[]; total: number };

export type MenuRepository = {
  list(options: MenuListOptions): Promise<Page<Dish>>;
  // ...findById, create, update, remove as before
};
```

And in `menu.pg-repository.ts`, the query is built from parts:

```ts
const SORT_COLUMNS = {
  name: "name",
  priceNaira: "price_naira",
  createdAt: "created_at",
} as const;

function escapeLike(text: string) {
  return text.replace(/[\\%_]/g, (char) => "\\" + char);
}

async list(options) {
  const where: string[] = [];
  const values: unknown[] = [];
  const add = (value: unknown) => {
    values.push(value);
    return `$${values.length}`;
  };

  if (options.available !== undefined) where.push(`available = ${add(options.available)}`);
  if (options.minPrice !== undefined) where.push(`price_naira >= ${add(options.minPrice)}`);
  if (options.maxPrice !== undefined) where.push(`price_naira <= ${add(options.maxPrice)}`);
  if (options.q) where.push(`name ILIKE ${add(`%${escapeLike(options.q)}%`)}`);

  const whereSql = where.length ? `WHERE ${where.join(" AND ")}` : "";
  const orderSql = options.sort
    .map((s) => `${SORT_COLUMNS[s.field]} ${s.direction === "desc" ? "DESC" : "ASC"}`)
    .concat("id ASC")
    .join(", ");

  const limit = add(options.limit);
  const offset = add((options.page - 1) * options.limit);

  const { rows } = await pool.query<DishRow & { total: string }>(
    `SELECT *, count(*) OVER () AS total
       FROM dishes
       ${whereSql}
      ORDER BY ${orderSql}
      LIMIT ${limit} OFFSET ${offset}`,
    values,
  );

  return { items: rows.map(toDish), total: rows[0] ? Number(rows[0].total) : 0 };
},
```

This is the same safe pattern as `update` in Data with PostgreSQL 2, grown up. Read it with the two rules in mind:

1. **Every value goes through `add()`**, which pushes it into `values` and gives back a placeholder like `$3`. The client's `maxPrice` or search text never touches the SQL text.
2. **Every column name comes from our own constant** (`SORT_COLUMNS`), looked up with a field that zod already checked against the allow-list. The client chooses *which of our words* to use, never the words themselves.

Three smaller things worth noticing:

1. **`ILIKE`** is Postgres's case-insensitive "contains". `%egusi%` matches "Pounded yam and egusi". But `%` and `_` are special inside `LIKE` (any text, any one character), so a search for `100%` would match far too much. `escapeLike` puts a backslash before them so they're treated as plain characters.
2. **`.concat("id ASC")`** adds a **tie-breaker**. If two dishes cost the same, Postgres may return them in any order, and a dish can then appear on page 1 *and* page 2, or on neither. Sorting by `id` last makes the order fully decided. Every paginated list needs a tie-breaker.
3. **`count(*) OVER ()`** returns the total number of matching rows on every row, in the same query, so we don't need a second `SELECT count(*)`. It's how we fill in `total` and `totalPages`.

The service passes it through, and the route builds `meta`:

```ts
// src/menu/menu.routes.ts
router.get("/", async (req, res) => {
  const { fields, ...options } = validate(ListMenuQuerySchema, req.query, "query");
  const page = await menuService.list(options);
  res.json({
    data: page.items.map((dish) => pick(dish, fields)),
    meta: {
      page: options.page,
      limit: options.limit,
      total: page.total,
      totalPages: Math.ceil(page.total / options.limit),
    },
  });
});
```

```bash
curl -s "http://localhost:3000/menu?maxPrice=2000&sort=priceNaira&limit=2"
curl -s "http://localhost:3000/menu?q=EGUSI"
curl -s "http://localhost:3000/menu?sort=password"     # 400, not a query
```

## Seeing offset pagination
<!-- bite: 77f6e203-44f7-4b15-8f1f-d5363093bb96 -->

Mama's menu has 37 dishes. Here are both pages at 20 per page.

![Offset pagination on 37 dishes, 20 per page: page 1 is OFFSET 0 LIMIT 20, page 2 is OFFSET 20 and holds the last 17, and meta says total 37 and totalPages 2](../../../images/ex-offset-page.svg)

## Step 4: field selection
<!-- bite: 10f8e0e2-0e9e-49e1-91f1-d4dba70990d4 -->

`pick` is small, in `src/shared/pick.ts`:

```ts
export function pick<T extends { id: string }, K extends keyof T>(item: T, fields?: K[]) {
  if (!fields || fields.length === 0) return item;
  const result: Partial<T> = { id: item.id } as Partial<T>;
  for (const field of fields) result[field] = item[field];
  return result;
}
```

`GET /menu?fields=name,priceNaira` now answers `{ "id": "1", "name": "Jollof rice", "priceNaira": 1500 }` for each dish. We always keep `id`, because a client can't do much with an item it can't point back to.

Is this saving the database any work? No, we still read whole rows and drop fields at the end. For a dish with five small fields that's fine. The saving is in what travels over the network to a slow phone. If one field were huge (a long description, a photo), you'd also leave it out of the `SELECT`. And if clients choosing exactly the fields they want is the *main* thing your API does, that's GraphQL's whole idea, which we meet in [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|GraphQL 1]].

## The TypeScript in this lesson
<!-- bite: 8c818588-4e45-4874-a7dd-33df303d5950 -->

1. **`as const` on an array**: `["name", "priceNaira", "createdAt"] as const` makes the type exactly those three words, read-only. That's what lets zod and `SORT_COLUMNS` agree on the allowed fields.
2. **`readonly F[]`**: An array type that can't be changed. Arrays made with `as const` are read-only, so a function that receives one must say `readonly`.
3. **`const sortList = <F extends string>(allowed: readonly F[]) => ...`**: A generic arrow function. `F` is "whichever words you allowed". Called with the dish fields, `F` is `"name" | "priceNaira" | "createdAt"`; with order fields, something else.
4. **`.transform(...)` and `.pipe(...)` in zod**: `transform` changes the value after it passes (text into a list). `pipe` sends the changed value into another schema to be checked again (the list into "array of allowed words"). Text in, clean list out.
5. **`.filter(Boolean)`**: Drops empty parts, so `"name,,price"` or a trailing comma doesn't create an empty field. `Boolean` used as a function returns false for empty text.
6. **`part.replace(/^-/, "")`**: Removes a `-` only at the very start (`^`), turning `"-name"` into `"name"`.
7. **`("desc" as const)`**: Makes TypeScript keep the exact word `"desc"` instead of widening it to `string`, so `direction` is typed `"asc" | "desc"`.

## The TypeScript in this lesson, continued
<!-- bite: 840edfd2-6894-4e32-9312-f918e82235c9 -->

The rest of the TypeScript this lesson used.

8. **`z.enum(allowed as unknown as [F, ...F[]])`**: `z.enum` wants a list with at least one item, typed as "first item, then any more". Our list is typed more loosely, so we tell TypeScript to treat it that way. `as unknown as` is a two-step assertion for when TypeScript won't accept one step. Use it rarely, and only where you can see it's true.
9. **`Omit<ListMenuQuery, "fields">`**: The menu query without `fields`, because field selection happens in the route, not in the database.
10. **`type Page<T> = { items: T[]; total: number }`**: A generic **type**. `Page<Dish>` is a page of dishes; `Page<Order>`, a page of orders. One shape, any item.
11. **`const { fields, ...options } = ...`**: Destructuring with **rest**: take `fields` out by name, and put everything else into `options`.
12. **`const add = (value: unknown) => { ...; return `$${values.length}`; }`**: A small closure that remembers `values` and hands back the next placeholder.
13. **`K extends keyof T`** in `pick`: `K` must be one of the field names of `T`, so `pick(dish, ["password"])` is a type error.
14. **`Math.ceil(37 / 20)`**: Rounds up, so 37 dishes at 20 per page is 2 pages, not 1.85.

## Your project so far
<!-- bite: eb0f41d0-db43-4557-bfb2-27a4b6476c03 -->

```text
mama-put-api/
└── src/
    ├── menu/
    │   ├── menu.schemas.ts            ← ListMenuQuerySchema: page, limit, filters, q, sort, fields
    │   ├── menu.types.ts              ← MenuListOptions, Page<T>; list() takes options
    │   ├── menu.repository.ts         ← in-memory list() does the same filtering in plain code
    │   ├── menu.pg-repository.ts      ← list(): safe WHERE, ORDER BY with a tie-breaker, LIMIT/OFFSET, total
    │   └── menu.routes.ts             ← GET / returns { data, meta: { page, limit, total, totalPages } }
    └── shared/
        └── pick.ts                    ← NEW: field selection
```

Only the changed files are shown. Orders still list everything; part 2 fixes that.

## Common mistakes
<!-- bite: c732b42d-89a3-4683-824a-bd554a7b6372 -->

1. **No maximum `limit`.** One request for a million rows can take the server down. Cap it.
2. **No tie-breaker in `ORDER BY`.** Items jump between pages. Always end with a unique column like `id`.
3. **Sort fields straight from the client.** `ORDER BY ${req.query.sort}` is SQL injection. Allow-list, then look up your own column name.
4. **Forgetting to escape `%` and `_` in searches.** The search works, just wrongly.
5. **A different list shape on each route.** Every list is `{ data, meta }`.

## Check your understanding
<!-- bite: 5db6ce8a-e842-4e28-9ebe-74bf0adb0308 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5ac77782" -->
   Why does Mama Put cap `limit` at 100?

   - [x] To protect the server and database from one huge request
   - [ ] Because Postgres can't return more than 100 rows
   - [ ] Because JSON can't hold more than 100 items
   - [ ] To make clients page faster

   <details><summary>Answer</summary>

   Without a cap, one request could ask for every row there is and tie up the server and the database.

   </details>

2. <!-- q: open id="8868eefd" -->
   The menu is sorted by `priceNaira`, and three dishes cost ₦1,500. What can go wrong without `id ASC` at the end of the `ORDER BY`?

   <details><summary>Answer</summary>

   Postgres may return those three in a different order each time, so one can appear on two pages, or be skipped. `id` makes the order fully decided.

   </details>

3. <!-- q: mcq id="cfbe78af" -->
   A client sends `GET /menu?sort=-price_naira`. The allow-list has `name`, `priceNaira` and `createdAt`. What happens?

   - [x] 400: price_naira isn't on the allow-list
   - [ ] The menu comes back sorted by price, highest first
   - [ ] The menu comes back unsorted
   - [ ] 500: Postgres rejects the column

   <details><summary>Answer</summary>

   The client only ever uses the API's names; the database's names stay hidden, and nothing it sends reaches the SQL as text.

   </details>

4. <!-- q: exact id="df77ab68" answer="2" accept="two" -->
   The menu has 37 dishes and the client asks for `limit=20`. What is `meta.totalPages`?

   <details><summary>Answer</summary>

   `Math.ceil(37 / 20)` = 2: twenty on page 1 and seventeen on page 2.

   </details>

5. <!-- q: exact id="8bc28b91" answer="60" -->
   With offset pagination and `limit=20`, how many rows does `page=4` skip (the OFFSET)?

   <details><summary>Answer</summary>

   `(4 − 1) × 20` = 60.

   </details>

## Practice
<!-- bite: f1646edd-2a21-44a9-a320-2f5cb150ae45 -->

1. Add a customer-facing filter `GET /menu?ids=1,3,7` that returns just those dishes (useful for showing a cart). Cap it at 50 ids, and allow only digits in each.
2. Search for `q=50%` and check you get dishes with "50%" in the name, not every dish.

**Done when** `ids=1,3` returns those two dishes, `ids=1,abc` gets a 400, and `q=50%` doesn't match everything.

## Before moving on
<!-- bite: 7e4d70e7-3a72-4760-a613-155063564616 -->

The menu can now be filtered, searched, sorted, trimmed to the fields a phone needs, and paged with page numbers.

But the kitchen screen has a harder list. Orders arrive and get marked ready all the time, and the cook must never skip or repeat one.

**Next:** [[backend/frameworks/express/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]. Why page numbers lie on a changing list, and the bookmark that doesn't.

## Related
<!-- bite: d40310ba-ab6a-40a5-b3ae-444559850a2a -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: designing resources and their query parameters
- [[backend/frameworks/express/02-the-core-backend/016-transactions-and-isolation-2|Previous: Transactions and Isolation 2]]

## About this lesson
<!-- bite: e55df494-a00d-4cd3-9511-9e06c19ae1c2 -->

**Level:** Intermediate. Lesson 17, part 1 of 2 on listing, in [[backend/frameworks/express/index|Express]]. Covers the query-parameter contract, validating list queries with allow-lists, safe dynamic `WHERE` and `ORDER BY`, escaping `LIKE` searches, offset pagination with `total`, and field selection. Split from the single "Pagination, Filtering, Searching, Sorting and Field Selection" lesson on 2026-12-09.

