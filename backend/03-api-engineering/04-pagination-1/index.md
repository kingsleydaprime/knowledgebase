---
id: 72b28222-b600-402f-b721-3a264104a2a4
---

# Pagination 1: Page Numbers, and How They Go Wrong

**Pagination means sending a long list a page at a time, and the obvious way, page numbers, quietly shows some items twice and others never when the list changes.**

## What pagination is
<!-- bite: 1637c14c-94b1-4d61-9b7d-3a44185b510b -->

`GET /v2/orders` sends every order Mama Put has ever taken. With ten orders, that's fine. With two years of orders it's megabytes of JSON: slow on a phone, heavy on the database, and nobody scrolls that far anyway.

So the API sends a **page**: the first 20, then the next 20 when the client asks. The client has to say which page it wants, and there are two ways to say it. This lesson does the obvious one, page numbers (`?page=2&size=20`), and shows its two problems. [[backend/03-api-engineering/05-pagination-2/index|Pagination 2]] does the better one, cursors.

## Before you start
<!-- bite: b12abf14-50c4-4b85-876c-0672dba6c4d6 -->

You should have finished [[backend/03-api-engineering/03-versioning/index|Versioning]]: `api/` serves `/v2/orders`.

After this lesson you will be able to:

1. Turn `?page=` and `?size=` into a database `OFFSET` and `LIMIT`, and refuse bad values.
2. Say why a list needs a fixed sort order with a tie-breaker.
3. Show how offset pages repeat and skip items when the list changes.
4. Explain why deep offset pages get slower and slower.

## Where we stopped
<!-- bite: a29c96dd-9617-49b8-bf3c-b93a54fd4b5f -->

`api/` has orders, problem+json errors and two versions. `GET /v2/orders` still returns the whole list. Today we add `api/offset.ts` and send the kitchen screen its pending orders a page at a time.

## Think of it like this
<!-- bite: 5a39901c-6d71-42bf-bff9-08d97f9ad444 -->

You're reading the Mama Put noticeboard to a friend over the phone, three notices at a time. "Read me notices 4 to 6," they say. But while you were talking, someone pinned a new notice at the very top. Now notice 4 is the one you already read out as notice 3. Your friend hears it twice.

Or someone took a notice down from the top. Everything slides up by one, and the notice that was number 4 is now number 3, which your friend already "heard". They never hear it at all.

**Where the picture stops working.** On the phone, your friend might notice the repeat. A program won't. It shows the same order twice on the kitchen screen, or never shows one, and nobody knows until a customer asks where their food is.

## Terms used in pagination
<!-- bite: d5118698-b4d1-415a-a94c-d0483d4b4c1d -->

1. **Page**: This is one slice of a long list, such as orders 21 to 40.
2. **Page size** (or **limit**): This is how many items one page holds.
3. **Offset**: This is how many items to skip before the page starts. Page 3 of size 20 has offset 40.
4. **Sort order**: This is the rule that puts the list in order, such as newest first.
5. **Tie-breaker**: This is a second sort rule for items that are equal on the first, such as the order id when two orders have the same time.
6. **Total count**: This is how many items there are in all, needed for "page 3 of 40".

## Rule 1: a page needs a fixed order
<!-- bite: cb3efd0a-aeb4-4168-83f5-8539257a44cc -->

"The second page" only means something if the list is in the same order every time you ask. A database gives no promise about order unless you say `ORDER BY`. Without it, Postgres may return rows in a different order after an update or a vacuum, and pages overlap for no visible reason.

And the order must be **total**: no two items may tie. Two orders placed in the same second sort either way, and could swap between page 1 and page 2. So sort by time, then by id:

```sql
SELECT * FROM orders WHERE status = 'pending'
ORDER BY created_at DESC, id DESC
LIMIT 20 OFFSET 40;
```

`id` is unique, so the order is the same every time.

## Page numbers become OFFSET and LIMIT
<!-- bite: 6692e41e-b512-4921-b0d9-5e60b16a96be -->

The client asks for `?page=3&size=20`. The server works out `offset = (page − 1) × size = 40` and `limit = 20`, and passes them to the query above.

The server must refuse silly values before they reach the database: `page=0`, `page=two`, and above all `size=5000000`, which asks the database for everything at once and undoes the whole point. Pick a largest size (100 here) and refuse anything over it.

## Step 1: offset pages
<!-- bite: c7c3f534-4325-4f00-a360-12192324541e -->

In `api/`, create `offset.ts`. Instead of a real database it has a pretend table that keeps pending orders newest first and counts how many rows each query reads:

```ts
export type Order = { id: number; dish: string; createdAt: number };

// Newest first, like the kitchen screen. Equal times are broken by id, so the order never wobbles.
export function newestFirst(a: Order, b: Order): number {
  return b.createdAt - a.createdAt || b.id - a.id;
}

// A pretend table of pending orders that counts how many rows each query makes the database read.
export class OrderTable {
  rows: Order[] = [];
  rowsRead = 0;

  insert(o: Order): void {
    this.rows.push(o);
    this.rows.sort(newestFirst);
  }

  remove(id: number): void { // the order was paid, so it leaves the pending list
    this.rows = this.rows.filter((o) => o.id !== id);
  }

  // SELECT ... ORDER BY created_at DESC, id DESC LIMIT $limit OFFSET $offset
  offsetPage(offset: number, limit: number): Order[] {
    this.rowsRead += Math.min(offset + limit, this.rows.length); // it walks past every skipped row
    return this.rows.slice(offset, offset + limit);
  }
}

// ?page=2&size=20 -> offset 20. Refuse anything silly before it reaches the database.
export function parsePage(query: URLSearchParams): { offset: number; limit: number } | { error: string } {
  const page = Number(query.get("page") ?? "1");
  const size = Number(query.get("size") ?? "20");
  if (!Number.isInteger(page) || page < 1) return { error: "page must be a whole number from 1" };
  if (!Number.isInteger(size) || size < 1 || size > 100) return { error: "size must be a whole number from 1 to 100" };
  return { offset: (page - 1) * size, limit: size };
}
```

## Step 1: what each piece does
<!-- bite: 683b3133-2dc8-45fb-b188-8e1aa442080d -->

1. **`newestFirst`** is the sort order with its tie-breaker: newer time first, and for equal times, the bigger id first.
2. **`OrderTable`** stands in for the `orders` table. `insert` and `remove` are new orders arriving and orders being paid.
3. **`offsetPage`** is the `LIMIT ... OFFSET ...` query. The line that matters is the count: a database can't jump to the 41st row, it reads 40 rows and throws them away. More on that below.
4. **`parsePage`** turns the query string into an offset and limit, or an error message for a 400 problem.

## Problem 1: the list moves under you
<!-- bite: 9c1b29b5-cc3a-4023-9a0b-b8a883d739f4 -->

The kitchen screen loads page 1 (size 3): orders 10, 9 and 8. A minute later it asks for page 2, which is offset 3. What it gets depends on what happened in that minute:

![Offset pages drift: a new order 11 pushes 8 onto page 2 as well; order 9 being paid pulls 7 back onto page 1, so it is never shown](../../images/ba-offset-drift.svg)

1. **A new order arrived.** Everything slides one place down, so offset 3 is now order 8 again. The screen shows 8 twice.
2. **An order left the list** (9 was paid). Everything slides one place up, so offset 3 is now order 6. Order 7 was never on any page the screen fetched.

The second one is the dangerous one. On the kitchen screen it's a customer's order that no cook ever sees.

## Step 2: predict, then watch it happen
<!-- bite: 56d62a74-c68c-4080-a937-6e3739c6cc3d -->

Write a short script `drift.ts` that builds an `OrderTable` with orders 1 to 10 (`createdAt` = id × 60), prints page 1 of size 3, inserts order 11, and prints page 2. Then do it again, removing order 9 instead of inserting.

Before running it, write down the ids you expect on each page 2.

<details><summary>What you should see</summary>

Page 1 is `10, 9, 8` both times. After order 11 arrives, page 2 is `8, 7, 6`: 8 twice. After order 9 is paid, page 2 is `6, 5, 4`: 7 never shown.

</details>

**Done when** your script prints both page 2s, and you can point to the order that's repeated and the one that's lost.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py pagination-1/typescript` runs the tests and checks this page still shows the same code.

## Problem 2: deep pages get slower
<!-- bite: 97418cb6-0536-448c-8613-67ef0d6b9595 -->

`OFFSET 19980` doesn't mean "start at row 19,981". The database has no way to jump there: it walks through the index in order, counting rows, and throws the first 19,980 away. So page 1,000 reads 1,000 times more rows than page 1, to send the same 20:

![Rows the database reads for one page of 20: offset reads every row it skips (20, 2,000, 20,000); a cursor reads 20 at any depth](../../images/ba-rows-read.svg)

Real users rarely go to page 1,000. But scripts do: a partner syncing every order, a scraper, or your own export job walking page by page. Each page is slower than the one before, and the last pages can take seconds.

## Problem 3: the total count
<!-- bite: f0f536e7-f03e-4760-80d6-1449c52529da -->

"Page 3 of 2,500" needs to know there are 50,000 orders, which is a `SELECT COUNT(*)` with the same `WHERE`. On a big table that count reads every matching row, on every page load. Many APIs drop the total, or send an estimate, or count only up to a limit ("1,000+").

## When page numbers are still fine
<!-- bite: c0adb48c-8a11-4045-a909-66683542945a -->

Page numbers aren't wrong everywhere. They suit:

1. **Lists that hardly change while someone reads them**, such as last month's orders in an admin table.
2. **Short lists**, where deep pages never happen.
3. **Screens that need "jump to page 7"** or "page 3 of 40". Cursors can't do those.

For a live list like the kitchen's pending orders, or anything a program walks to the end, use a cursor.

## Step 3: page the orders list
<!-- bite: 596d35b0-c4f0-4bf6-bfe5-2feef4f1e70a -->

In `orders.ts`, read the page from the query string for `GET /v2/orders`:

```ts
const page = parsePage(new URL(req.url ?? "/", "http://x").searchParams);
if ("error" in page) return sendProblem(res, problems.badPage(page.error));
const items = table.offsetPage(page.offset, page.limit).map(toV2);
res.writeHead(200, { "Content-Type": "application/json" }).end(JSON.stringify({ items }));
```

Add `badPage` to `problems` in `problem.ts`: status 400, `type` ending `bad-page`, with the message as `detail`. It's 400, not 422, because the request line itself is wrong, not the fields of an order.

Notice the response is now an object, `{ "items": [...] }`, not a bare list. That leaves room to add `next` links or a total later without breaking clients, which is an additive change from [[backend/03-api-engineering/03-versioning/index|Versioning]].

**Done when** `?page=2&size=3` returns three orders, and `?size=5000` and `?page=0` return 400 problems.

## Check your understanding
<!-- bite: 5a25fecb-3f87-4223-907e-ea24a17def9d -->

Try each one before you open the answer.

1. <!-- q: exact id="d27a5c91" answer="60" -->
   A client asks for `?page=4&size=20`. What `OFFSET` does the server use?

   <details><summary>Answer</summary>

   60: offset = (page − 1) × size = 3 × 20.

   </details>

2. <!-- q: mcq id="8f31b0e6" -->
   The kitchen screen has loaded page 1 (size 5) of pending orders, newest first. Before it asks for page 2, two of the orders on page 1 are paid and leave the list. What happens on page 2?

   - [ ] nothing changes
   - [ ] the first two orders of page 2 are shown twice
   - [x] two orders that should have been on page 2 are never shown
   - [ ] the server answers 409

   <details><summary>Answer</summary>

   Two orders are skipped. Everything slides up two places, so the first two orders that were on page 2 move onto page 1, which the screen has already loaded.

   </details>

3. <!-- q: mcq id="4c0e9a73" -->
   Why add `id` after `created_at` in `ORDER BY created_at DESC, id DESC`?

   - [ ] it makes the query faster
   - [x] two orders with the same time would otherwise sort either way, and could swap between pages
   - [ ] Postgres refuses `ORDER BY` on a single column
   - [ ] so the newest id comes last

   <details><summary>Answer</summary>

   It's the tie-breaker. `id` is unique, so the order is the same every time, and no two orders can swap places between page loads.

   </details>

4. <!-- q: exact id="b9e40d25" answer="10000" accept="10,000" -->
   With page size 50, how many rows does the database read to serve page 200 with `LIMIT 50 OFFSET 9950`?

   <details><summary>Answer</summary>

   10,000: it reads the 9,950 rows it skips, then the 50 it sends.

   </details>

5. <!-- q: open id="61ad8f02" -->
   An admin screen shows last year's orders with "page 3 of 40" and a box to jump to any page. Would you use page numbers or cursors? Give a reason.

   <details><summary>Answer</summary>

   Page numbers. Last year's orders don't change while someone reads them, so nothing repeats or goes missing; 40 pages isn't deep; and "page 3 of 40" and jumping to a page need offsets, which cursors can't give. The total count can be cached, since the data doesn't change.

   </details>

## Before moving on
<!-- bite: e131bd62-38cb-43d0-86a7-c092655211e0 -->

Both problems come from the same place: an offset is a **position** in the list, and positions move when the list changes. What if the client said "give me the orders after order 8" instead of "skip the first 3"? Order 8 stays order 8 however many orders arrive or leave. In [[backend/03-api-engineering/05-pagination-2/index|Pagination 2]] that idea becomes a cursor, and deep pages become as fast as the first.

## Related
<!-- bite: 4a03768c-8334-4775-a06c-ca07745d1c36 -->

- [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|Express: listing]] · [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-1|net/http: listing]]: pagination with filtering, sorting and field selection on the full Mama Put API.
- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: what the database walks when it counts past an offset.

## About this lesson
<!-- bite: 960a35ae-8681-45c2-b862-4a9929ab93aa -->

- **Level:** intermediate. Part 1 of 2 on pagination, in backend section 03.
- **Checked:** the lab shows page 2 repeating order 8 after a new order and skipping order 7 after a payment, reads 20, 2,000 and 20,000 rows for pages 1, 100 and 1,000 of 20 in a table of 100,000, and refuses `page=0`, `page=two` and `size=5000`; `scripts/diagrams/backend_api.py` works out the same pages and row counts for the pictures. The row counts are the model in `offsetPage`, which matches how Postgres runs `OFFSET` over an index; a real database also pays for reading each row's data.
