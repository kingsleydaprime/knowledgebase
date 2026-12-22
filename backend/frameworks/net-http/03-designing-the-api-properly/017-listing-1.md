---
id: 5fee3439-949c-430c-8a44-be844541105c
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: Designing the Query and Checking It

**Pagination, filtering, searching, sorting and field selection are how a client asks for part of a long list, in the order it wants, without downloading everything.**

## Before you start
<!-- bite: d0e13c91-599e-4ba5-9710-21c6862615a4 -->

You should have:

1. Finished [[backend/frameworks/net-http/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]], so the menu and orders live in Postgres, every store method takes a context, and the routes from [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|Transactions and Isolation 1]] are in place.
2. Read [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]], if the idea of query parameters as "how you want it" is new.

After this lesson you will be able to:

1. Design the query parameters for a list, and decide each one's range and default.
2. Read them with a `Query` reader that collects every mistake — bad numbers, over-long text and parameters nobody recognises — into one 400.
3. Let clients sort by a field without ever putting their text into SQL, by looking it up in an allow-list.

## What pagination, filtering, searching, sorting and field selection are
<!-- bite: d3b19d69-8afa-4f37-b173-69095ee60df1 -->

Mama Put's data lives in Postgres now, but `GET /menu` still sends every dish at once, and the kitchen will soon have thousands of orders. So how does a client ask for only *part* of a list — and how do we check every parameter it sends before any of it gets near SQL? **Pagination gives one page at a time, filtering keeps only matching items, searching matches typed text, sorting chooses the order, and field selection sends only the fields asked for.** They're all query parameters on the same list routes, and in Go the work is turning those strings into checked values, then into SQL that's safe no matter what the client typed.

This is part 1 of 3 on lists. Here we design the parameters, build the reader that checks them, and make sorting safe. Part 2 turns the checked values into one SQL query for the menu and pages through it with page numbers. Part 3 shows why page numbers fail on the kitchen's busy order list, and gives it a cursor instead.

## Where we stopped
<!-- bite: 6d85b4eb-0d63-4a15-837d-56c132d65ba7 -->

[[backend/frameworks/net-http/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]] ended with the orders piling up. Picture Mama Put six months from now: thousands of orders, and the kitchen screen getting every one of them in a single response. Here's what different people actually want from those lists:

1. **The kitchen screen**: pending orders, oldest first, 20 at a time, and it must never skip or repeat an order while new ones keep arriving.
2. **A customer on the phone app**: dishes under ₦2,000, cheapest first.
3. **Someone searching**: "egusi".
4. **A slow phone on a bad network**: only each dish's name and price, nothing else.

Remember the rule from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]]: the path says **which thing**, the query says **how you want it**. All four wishes are "how", so they're all query parameters, on two routes: `GET /menu` and a new kitchen route, `GET /orders`.

## Think of it like this
<!-- bite: 3b79abce-e747-4867-9833-f05725750d31 -->

Mama's order notebook has hundreds of pages. When the kitchen asks "what's still waiting?", she doesn't read out the whole book. She flips to the waiting ones (filtering), starts from the oldest (sorting), reads twenty (a page), and puts her finger on the last one she read, so next time she carries on from there (a cursor).

**Where the picture stops working.** Mama's finger stays put while she talks. On a server, between "page one" and "page two" new orders keep arriving, and if you count pages by number instead of keeping a finger on the last one you read, the pages slide under you. That's part 3.

## Terms used in this lesson
<!-- bite: f3236595-6c1a-4055-bbc1-469e5d56d324 -->

1. **Pagination**: This means sending a long list one page at a time.
2. **Offset pagination**: This means asking for a page by how many items to skip: `limit=20&offset=40` is "items 41 to 60".
3. **Cursor pagination**: This is also called **keyset pagination**. Each page comes with a **cursor**, a bookmark meaning "the last item you saw", and the next request asks for items after it.
4. **Filter**: This is a condition that keeps only some items, like `maxPrice=2000`.
5. **Search**: This is matching items by text the user typed, like `q=egusi`.
6. **Sort**: This is the order items come back in, like `sort=-priceNaira`, where a minus sign means highest first.
7. **Field selection**: This is also called **sparse fieldsets**. The client lists the fields it wants, like `fields=name,priceNaira`, and gets only those.
8. **Allow-list**: This is a fixed list of values you accept. Anything not on it is refused. It's how client text gets near SQL safely.

## Step 1: decide the query parameters
<!-- bite: 710b0253-b51f-4c5e-a378-240764f55b57 -->

Before any code, the design. These are the parameters, and what each means:

| Parameter | Example | Means | On |
|---|---|---|---|
| `limit` | `limit=20` | at most this many items (1 to 100, default 20) | both |
| `offset` | `offset=40` | skip this many first | menu |
| `cursor` | `cursor=eyJ0Ij...` | after this bookmark | orders |
| `available` | `available=true` | only dishes still available | menu |
| `special` | `special=true` | only today's specials | menu |
| `minPrice`, `maxPrice` | `maxPrice=2000` | a price range, in naira | menu |
| `q` | `q=egusi` | dish names containing this, any case | menu |
| `sort` | `sort=priceNaira,-name` | comma-separated, `-` for descending | menu |
| `fields` | `fields=name,priceNaira` | only these fields | menu |
| `status` | `status=pending` | only orders in this status | orders |

A few decisions are hidden in that table:

1. **Names use the API's words**, the same `priceNaira` the JSON uses, never the database's `price_naira`. Clients shouldn't know or care what the columns are called.
2. **`limit` has a maximum.** Without one, `limit=1000000` is the "send everything" request we're trying to get rid of.
3. **Every parameter is checked**, and an unknown one is a 400. `?maxprice=2000` with a small p would otherwise be silently ignored, and the customer would see dishes they can't afford and think the filter is broken. It's [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Validation 1]]'s `DisallowUnknownFields`, for the query.

And `GET /menu/specials` from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]] is now just `GET /menu?special=true`. Keep the old route for now (old clients use it); [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]] is about retiring routes properly.

The `cursor` and `status` rows are for the kitchen's `GET /orders`, which part 3 builds. Parts 1 and 2 are the menu.

## Step 2: a query reader that collects every mistake
<!-- bite: 2b89ca0f-9799-4c67-86e2-4e304955cb88 -->

In [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Validation 2]], `QueryBool` returned an error for one parameter. With ten parameters, ten `if err != nil` blocks would bury the handler, and the client would learn about one mistake per request.

Instead, a small reader that **remembers** its mistakes and reports them all at the end. It's a pattern you'll see in Go's own standard library (`bufio.Scanner` works this way), and a nice example of the Go saying "errors are values": an error is just data, so you can collect it, like any other data.

Make `internal/httpx/query.go`:

```go
package httpx

import (
	"net/http"
	"net/url"
	"slices"
	"strconv"
	"strings"

	"mamaput/internal/apperr"
)

// Query reads query parameters, collecting every problem instead of stopping at the first.
type Query struct {
	values url.Values
	used   map[string]bool
	errs   []apperr.FieldError
}

func NewQuery(r *http.Request) *Query {
	return &Query{values: r.URL.Query(), used: map[string]bool{}}
}

func (q *Query) get(name string) string {
	q.used[name] = true
	return q.values.Get(name)
}

func (q *Query) fail(name, message string) {
	q.errs = append(q.errs, apperr.FieldError{Field: name, Message: message})
}
```

`get` marks a name as read; `fail` writes a mistake down. Every reader below uses those two.

## Step 2: the readers for numbers
<!-- bite: 3c8f5fcc-82a6-4af9-967c-8af90b79adff -->

Two readers for numbers, in the same file:

```go
func (q *Query) Int(name string, def, min, max int) int {
	raw := q.get(name)
	if raw == "" {
		return def
	}
	n, err := strconv.Atoi(raw)
	if err != nil || n < min || n > max {
		q.fail(name, "must be a whole number from "+strconv.Itoa(min)+" to "+strconv.Itoa(max))
		return def
	}
	return n
}

// OptionalInt is like Int, but nil means "not sent".
func (q *Query) OptionalInt(name string, min, max int) *int {
	if q.values.Get(name) == "" {
		q.used[name] = true
		return nil
	}
	n := q.Int(name, 0, min, max)
	return &n
}
```

## Step 2: the readers for text, and Err
<!-- bite: f05cd8a1-f563-4e35-91e6-50f1e4fc5567 -->

Three more readers, and `Err`, which reports everything at the end:

```go
func (q *Query) Bool(name string) bool {
	raw := q.get(name)
	if raw == "" {
		return false
	}
	b, err := strconv.ParseBool(raw)
	if err != nil {
		q.fail(name, "must be true or false")
	}
	return b
}

func (q *Query) String(name string, maxLen int) string {
	raw := strings.TrimSpace(q.get(name))
	if len(raw) > maxLen {
		q.fail(name, "must be at most "+strconv.Itoa(maxLen)+" characters")
		return ""
	}
	return raw
}

func (q *Query) OneOf(name string, allowed ...string) string {
	raw := q.get(name)
	if raw != "" && !slices.Contains(allowed, raw) {
		q.fail(name, "must be one of: "+strings.Join(allowed, ", "))
		return ""
	}
	return raw
}

// Err reports every problem, including parameters nobody read.
func (q *Query) Err() error {
	for name := range q.values {
		if !q.used[name] {
			q.fail(name, "is not a parameter this address accepts")
		}
	}
	if len(q.errs) == 0 {
		return nil
	}
	return apperr.InvalidFields(q.errs)
}
```

Each method reads one parameter, checks it, and on a problem **writes it down** (`q.fail`) and returns a safe default, so the handler carries on. `Err` at the end turns everything written down into one `Invalid` error with a list of fields, the same shape as a bad body from Validation 2.

The `used` map is how unknown parameters are caught: every method marks the name it read, and `Err` complains about anything in the URL that nothing read.

`Sort` is still missing, because it's about safety more than parsing. It comes next, in step 3. (`Fields` comes in part 2's step 6, the same way.)

## Step 3: sorting, without putting client text into SQL
<!-- bite: f943154a-8cb4-44a6-a350-2e5d4a870a28 -->

Here is the most dangerous query parameter in the lesson. The client sends `sort=priceNaira`, and SQL needs `ORDER BY price_naira`. A **column name** can't go in a placeholder: `ORDER BY $1` sorts by a constant value, which means not at all. So the column name has to be part of the SQL text.

[[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]'s rule was: the only things joined into SQL text are things **you** wrote. An **allow-list** keeps that rule. The client's text is never used as SQL; it's only used to **look up** text you wrote.

The result of reading a sort is a list of "which column, which way". The menu store will need that type, and so will `httpx`, which reads it. If it lived in `httpx`, the store deep down would import an HTTP helper package: it would compile, but the dependency would point the wrong way. So it gets a tiny package of its own, `internal/listing/listing.go`, which knows nothing about HTTP or about any feature:

```go
// Package listing holds the shared pieces of list queries.
package listing

// SortField is one part of a sort: which column, and which way.
type SortField struct {
	Column string // SQL text from an allow-list, never from the client
	Desc   bool
}
```

Small packages with one job are cheap in Go; use them. Now the reader, in `query.go` (add `"mamaput/internal/listing"` to its imports):

```go
// Sort reads "priceNaira,-name" using allowed, a map from API names to SQL columns.
func (q *Query) Sort(name string, allowed map[string]string) []listing.SortField {
	raw := q.get(name)
	if raw == "" {
		return nil
	}
	var out []listing.SortField
	for _, part := range strings.Split(raw, ",") {
		desc := strings.HasPrefix(part, "-")
		column, ok := allowed[strings.TrimPrefix(part, "-")]
		if !ok {
			q.fail(name, strings.TrimPrefix(part, "-")+" is not a field you can sort by")
			return nil
		}
		out = append(out, listing.SortField{Column: column, Desc: desc})
	}
	return out
}
```

`sort=price_naira`, `sort=password_hash` and `sort=1;DROP TABLE dishes` all fail the map lookup and become a 400. Nothing the client sends can reach the SQL, because the only strings that can come out of `Sort` are the map's values, which live in your code.

## Seeing the allow-list
<!-- bite: 0b6348f4-92d9-4596-ba11-b06c204363d4 -->

Three sort requests, and what each one can turn into.

![Sort requests go through the SortableFields map: sort=-priceNaira is found and becomes the SQL text price_naira DESC, then id is added, giving ORDER BY price_naira DESC, id; sort=price_naira and sort=1;DROP TABLE dishes are not keys in the map, so they never reach SQL and the client gets 400 with the message that they are not fields you can sort by](../../../images/nh-sort-allow-list.svg)

## The Go in this lesson
<!-- bite: fab2ec4d-4ba4-4675-9383-ae21fa3484eb -->

1. **`url.Values`**: The type `r.URL.Query()` returns: a `map[string][]string`, since a name can appear more than once (`?a=1&a=2`). `.Get` gives the first value.
2. **A struct that collects errors** (`Query` with `errs` and `Err()`): Errors are ordinary values, so you can keep them in a slice and report them later. `bufio.Scanner` in the standard library does the same.
3. **`map[string]bool{}`** used as a **set**: The key is what matters; reading a missing key gives `false`, so `q.used[name]` is "has this been read?".
4. **`strconv.Atoi`**: Text to `int` ("ASCII to integer"), with an error if it isn't one.
5. **`*int` for "maybe a number"**: `OptionalInt` returns `nil` when the parameter wasn't sent, the same trick as PATCH's pointer fields.
6. **`allowed ...string`** and **`slices.Contains`**: A variadic parameter, then the standard check "is this value in the slice?".
7. **`for name := range q.values`**: `range` over a map gives each key, in a random order. Never rely on the order.

## Check your understanding
<!-- bite: 97fc576a-f9da-49b0-aed5-d702dba67f92 -->

Try each one before you open the answer.

1. <!-- q: open id="e0e2583d" -->
   A client sends `GET /menu?sort=-price_naira`. What happens, and why is that the right answer even though the column really is called `price_naira`?

   <details><summary>Answer</summary>

   A 400: `price_naira is not a field you can sort by`. The allow-list is keyed by the API's names (`priceNaira`). Clients should never need to know, or be able to use, the database's names, so a column can be renamed without breaking anyone.

   </details>

2. <!-- q: mcq id="4af88f99-272f-40a4-9ce7-e07415900e0a" -->
   A client sends `GET /menu?maxprice=2000&limit=20` — a small p where `maxPrice` was meant. What happens?

   - [x] One 400 that lists `maxprice` as not a parameter this address accepts
   - [ ] The menu comes back unfiltered, and nobody is told
   - [ ] The filter still applies, because names are matched without case
   - [ ] A 400 about `limit`, since 20 is checked first

   <details><summary>Answer</summary>

   One 400 naming `maxprice`. No reader ever reads that name, so `Err()` reports it as unknown. Silently ignoring a misspelled filter would show the customer dishes they can't afford and look like a broken app.

   </details>

3. <!-- q: open id="515e288f-927b-4cb4-89ae-e5afdc8f8176" -->
   A client sends `GET /menu?limit=abc&sort=password&available=yes`. How many field errors come back, and on which fields?

   <details><summary>Answer</summary>

   Three, together in one 400: `limit` (not a whole number from 1 to 100), `sort` (`password` is not a field you can sort by) and `available` (must be true or false — `strconv.ParseBool` rejects `yes`). The readers write each mistake down and carry on, so the client fixes all three at once instead of one trip per mistake.

   </details>

4. <!-- q: mcq id="53707b6f-6b69-48a4-b845-e4534c422bb3" -->
   With the menu's allow-list, `sort=-priceNaira,name` reaches `Sort`. What does it return?

   - [x] Two sort fields: `price_naira` descending, then `name` ascending
   - [ ] The text `-priceNaira,name`, ready to join into the SQL
   - [ ] Two sort fields named `priceNaira` and `name`, exactly as sent
   - [ ] Nothing, because a minus sign means the parameter is missing

   <details><summary>Answer</summary>

   Two `listing.SortField` values: the map lookups turn `priceNaira` into `price_naira` (descending, from the `-`) and `name` into `name`. Only strings written in your code can come out — that is the whole point of the allow-list.

   </details>

5. <!-- q: open id="f44995d5-bd2c-4079-93be-381469c9f503" -->
   Why does `Err()` check the `used` map as well as the errors the readers already collected?

   <details><summary>Answer</summary>

   Because the readers only ever see the names the handler asks for. A parameter nobody read — a misspelling like `maxprice`, or one this address simply doesn't have — would otherwise pass silently. `Err()` compares what arrived with what was read, and reports the difference.

   </details>

## Before moving on
<!-- bite: 1392c3e1-ea4e-40ee-b5db-32d276781e9c -->
<!-- bite: 02d5d8f7-b37b-4fa6-bff0-d6cff28bef26 -->

The query contract is designed and checked: every parameter has a range, a default or an allow-list, and a bad request comes back as one 400 listing everything wrong. Nothing has touched SQL yet — checked numbers and a list of sort fields are not a query.

**Next:** [[backend/frameworks/net-http/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2: The Menu's List in SQL, Pages and Picked Fields]]. Turning the checked values into one safe query, counting what matches, and sending one page.

## Related
<!-- bite: 4e91fbc9-0952-40c9-8aaf-29263d3dd3c7 -->
<!-- bite: 38324a69-e1f6-4852-a1ae-899f1c644837 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — query parameters as "how you want it"
- [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — why values go in placeholders
- [[backend/frameworks/express/03-designing-the-api-properly/017-listing-1|The same lesson in Express]] — the same design with zod
- [[backend/frameworks/net-http/02-the-core-backend/016-transactions-and-isolation-2|Previous: Transactions and Isolation 2]]

## About this lesson
<!-- bite: cd075c0b-f5d7-4378-b3f4-2eb25ccc5b50 -->
<!-- bite: d694fab0-849d-4e57-a520-2fe628dc442c -->

- **Not run yet:** split on 2026-12-11 and brought to the standard the same day (question line, pictures, quiz) without running the code again.
- **Level:** Intermediate. Lesson 17, part 1 of 3 on lists, in [[backend/frameworks/net-http/index|net/http]]. Covers designing list query parameters, a `Query` reader that collects every mistake (including parameters nobody read), and sorting through an allow-list. Written for Go 1.24 or later.
- **History:** split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10, brought to the standard on 2026-12-11, then split again on 2026-12-11 (his call: "Split 016") so the checked-query half stands alone.
