---
id: 5fee3439-949c-430c-8a44-be844541105c
---

# Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages

Mama Put's data lives in Postgres now, but `GET /menu` still sends every dish at once, and the kitchen will soon have thousands of orders. So how does a client ask for only *part* of a list, the cheap rice dishes, sorted, 20 at a time, without ever writing SQL itself?

## Before you start
<!-- bite: d0e13c91-599e-4ba5-9710-21c6862615a4 -->

You should have:

1. Finished [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-2|Transactions and Isolation 2]], so the menu and orders live in Postgres, every store method takes a context, and the routes from [[backend/frameworks/net-http/02-the-core-backend/014-transactions-and-isolation-1|Transactions and Isolation 1]] are in place.
2. Read [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]], if the idea of query parameters as "how you want it" is new.

After this lesson you will be able to:

1. Design the query parameters for a list, and check every one of them, including ones the client misspelled.
2. Build a `WHERE` clause from optional filters, with every value in a placeholder.
3. Let clients sort by a field without ever putting their text into SQL.
4. Page through a quiet list, the menu, with offset pagination and a total.
5. Send only the fields a client asks for.

## What pagination, filtering, searching, sorting and field selection are
<!-- bite: d3b19d69-8afa-4f37-b173-69095ee60df1 -->

**These five are how a client asks for part of a long list, in the order it wants, without downloading everything: pagination gives one page at a time, filtering keeps only matching items, searching matches typed text, sorting chooses the order, and field selection sends only the fields asked for.** They're all query parameters on the same list routes, and in Go the work is turning those strings into checked values, then into SQL that's safe no matter what the client typed.

This is part 1 of 2. Here we build all five for the menu, with page numbers. Part 2 shows why page numbers fail on the kitchen's busy order list, and gives it a cursor instead.

## Where we stopped
<!-- bite: 6d85b4eb-0d63-4a15-837d-56c132d65ba7 -->

[[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-2|Transactions and Isolation 2]] ended with the orders piling up. Picture Mama Put six months from now: thousands of orders, and the kitchen screen getting every one of them in a single response. Here's what different people actually want from those lists:

1. **The kitchen screen**: pending orders, oldest first, 20 at a time, and it must never skip or repeat an order while new ones keep arriving.
2. **A customer on the phone app**: dishes under ₦2,000, cheapest first.
3. **Someone searching**: "egusi".
4. **A slow phone on a bad network**: only each dish's name and price, nothing else.

Remember the rule from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]]: the path says **which thing**, the query says **how you want it**. All four wishes are "how", so they're all query parameters, on two routes: `GET /menu` and a new kitchen route, `GET /orders`.

## Think of it like this
<!-- bite: 3b79abce-e747-4867-9833-f05725750d31 -->

Mama's order notebook has hundreds of pages. When the kitchen asks "what's still waiting?", she doesn't read out the whole book. She flips to the waiting ones (filtering), starts from the oldest (sorting), reads twenty (a page), and puts her finger on the last one she read, so next time she carries on from there (a cursor).

**Where the picture stops working.** Mama's finger stays put while she talks. On a server, between "page one" and "page two" new orders keep arriving, and if you count pages by number instead of keeping a finger on the last one you read, the pages slide under you. That's part 2.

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

And `GET /menu/specials` from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]] is now just `GET /menu?special=true`. Keep the old route for now (old clients use it); [[backend/frameworks/net-http/03-designing-the-api-properly/020-versioning-1|Versioning 1]] is about retiring routes properly.

The `cursor` and `status` rows are for the kitchen's `GET /orders`, which part 2 builds. This part is the menu.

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

Two methods are still missing, `Sort` and `Fields`, because they're about safety more than parsing. They come in step 3 and step 6.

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

## Step 4: the menu's list, in SQL
<!-- bite: 7c84c97b-df57-4abc-a9bc-ca1018154e41 -->

Now the menu's own types. In `internal/menu/menu.go`, replace `ListFilter` with:

```go
type ListQuery struct {
	OnlyAvailable bool
	OnlySpecials  bool
	MinPrice      *int
	MaxPrice      *int
	Search        string
	Sort          []listing.SortField
	Limit, Offset int
}

// SortableFields maps the API's field names to columns.
var SortableFields = map[string]string{
	"id":         "id",
	"name":       "name",
	"priceNaira": "price_naira",
	"createdAt":  "created_at",
}
```

The store interface's `List` becomes `List(ctx context.Context, q ListQuery) ([]Dish, int, error)`: the page of dishes, the total that match, and an error.

## Step 4: building the WHERE
<!-- bite: b6c5a7ec-3497-44a4-91d4-187cf06574fb -->

The Postgres version, in `internal/menu/postgres.go`, starts by turning each filter into a condition:

```go
var likeEscaper = strings.NewReplacer(`\`, `\\`, `%`, `\%`, `_`, `\_`)

func (s *PostgresStore) List(ctx context.Context, q ListQuery) ([]Dish, int, error) {
	var where []string
	var args []any
	add := func(condition string, value any) {
		args = append(args, value)
		where = append(where, fmt.Sprintf(condition, len(args)))
	}

	if q.OnlyAvailable {
		where = append(where, "available")
	}
	if q.OnlySpecials {
		where = append(where, "special")
	}
	if q.MinPrice != nil {
		add("price_naira >= $%d", *q.MinPrice)
	}
	if q.MaxPrice != nil {
		add("price_naira <= $%d", *q.MaxPrice)
	}
	if q.Search != "" {
		add("name ILIKE '%%' || $%d || '%%'", likeEscaper.Replace(q.Search))
	}

	whereSQL := ""
	if len(where) > 0 {
		whereSQL = " WHERE " + strings.Join(where, " AND ")
	}

	// ... continued below
```

## Step 4: counting, sorting and the page
<!-- bite: cf483004-1ff9-4dba-90c1-48a5a0fdf1bf -->

The same function carries on: count the matches, build the `ORDER BY` from the allow-listed columns, then fetch one page:

```go
	var total int
	if err := s.pool.QueryRow(ctx, "SELECT count(*) FROM dishes"+whereSQL, args...).Scan(&total); err != nil {
		return nil, 0, fmt.Errorf("count dishes: %w", err)
	}

	order := make([]string, 0, len(q.Sort)+1)
	for _, f := range q.Sort {
		if f.Desc {
			order = append(order, f.Column+" DESC")
		} else {
			order = append(order, f.Column)
		}
	}
	order = append(order, "id") // always last, so the order is the same every time

	args = append(args, q.Limit, q.Offset)
	sql := "SELECT " + dishColumns + " FROM dishes" + whereSQL +
		" ORDER BY " + strings.Join(order, ", ") +
		fmt.Sprintf(" LIMIT $%d OFFSET $%d", len(args)-1, len(args))

	rows, err := s.pool.Query(ctx, sql, args...)
	if err != nil {
		return nil, 0, fmt.Errorf("list dishes: %w", err)
	}
	defer rows.Close()

	dishes := []Dish{}
	for rows.Next() {
		d, err := scanDish(rows)
		if err != nil {
			return nil, 0, err
		}
		dishes = append(dishes, d)
	}
	return dishes, total, rows.Err()
}
```

## Step 4: how the SQL comes out
<!-- bite: 612df2b3-4051-41fa-9238-47c115d431e3 -->

The heart of it is the little `add` function. Each optional filter appends its **value** to `args`, and its **condition** to `where`, with the placeholder number filled in from how many values there are so far. So `maxPrice=2000&q=rice` builds:

```sql
SELECT ... FROM dishes WHERE price_naira <= $1 AND name ILIKE '%' || $2 || '%'
 ORDER BY id LIMIT $3 OFFSET $4
```

with `args` = `[2000, "rice", 20, 0]`. Every value is in a placeholder. The only text joined into the SQL is text in this file: conditions, column names from the allow-list, and numbers like `$3` that we counted ourselves. `fmt.Sprintf` here only ever formats **our own** numbers into **our own** strings. (The `%%` is how you write a literal `%` inside `Sprintf`.)

## Step 4: three details
<!-- bite: ccb293da-7e6e-41be-af8f-51abbd519e33 -->

Three details in that `List` are worth stopping on:

1. **Search escaping.** In `ILIKE`, `%` means "anything" and `_` means "any one character". A customer searching for `100%` would match far more than they meant. `likeEscaper` puts a `\` before each of them (and before `\` itself), so the search text is matched literally. It's not a security hole (the value is still a placeholder), it's correctness.
2. **The count runs with the same `WHERE` and the same `args`**, before the limit and offset are added. So `total` is how many dishes match the filters, not how many exist.
3. **`id` is always the last sort.** Sorting by price alone, two dishes at ₦1,500 could come back in either order, and could swap between page 1 and page 2, so one appears twice and the other never. Ending every `ORDER BY` with a unique column makes the order the same every time.

## Step 5: the menu handler, and offset pagination
<!-- bite: 3d386dea-b7ea-4f98-bd28-06e9a256249a -->

The response needs somewhere to put the page details. That's what `meta` in the envelope from [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors 2]] was for. Add to `internal/httpx/json.go`:

```go
func WriteList(w http.ResponseWriter, data, meta any) error {
	body, err := json.Marshal(envelope{Data: data, Meta: meta})
	if err != nil {
		return fmt.Errorf("encode response: %w", err)
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	w.Write(body)
	return nil
}
```

The handler reads the query, calls the service, and sends the page:

```go
type pageMeta struct {
	Limit  int `json:"limit"`
	Offset int `json:"offset"`
	Total  int `json:"total"`
}

func (h *Handler) list(w http.ResponseWriter, r *http.Request) error {
	q := httpx.NewQuery(r)
	lq := ListQuery{
		OnlyAvailable: q.Bool("available"),
		OnlySpecials:  q.Bool("special"),
		MinPrice:      q.OptionalInt("minPrice", 1, 1_000_000),
		MaxPrice:      q.OptionalInt("maxPrice", 1, 1_000_000),
		Search:        q.String("q", 50),
		Sort:          q.Sort("sort", SortableFields),
		Limit:         q.Int("limit", 20, 1, 100),
		Offset:        q.Int("offset", 0, 0, 10_000),
	}
	fields := q.Fields("fields", dishFieldNames)
	if err := q.Err(); err != nil {
		return err
	}

	dishes, total, err := h.svc.List(r.Context(), lq)
	if err != nil {
		return err
	}
	return httpx.WriteList(w, httpx.Pick(dishes, fields), pageMeta{Limit: lq.Limit, Offset: lq.Offset, Total: total})
}
```

## Step 5: trying the menu list
<!-- bite: 54758129-3f52-41db-bff9-ab9bd084b750 -->

Read the handler as a form being filled in: one line per parameter, then **one** check. Every mistake in the request comes back together:

```bash
curl -s "localhost:8080/menu?limit=500&sort=password&maxprice=2000"
# {"type":".../problems/invalid-fields","status":400,...,"errors":[
#   {"field":"sort","message":"password is not a field you can sort by"},
#   {"field":"limit","message":"must be a whole number from 1 to 100"},
#   {"field":"maxprice","message":"is not a parameter this address accepts"}]}

curl -s "localhost:8080/menu?maxPrice=2000&sort=priceNaira&limit=2"
# {"data":[{"id":"2","name":"Beans and plantain","priceNaira":1200,...},
#          {"id":"1","name":"Jollof rice","priceNaira":1500,...}],
#  "meta":{"limit":2,"offset":0,"total":2}}

curl -s "localhost:8080/menu?q=EGUSI"
```

Did `Offset` get a maximum, 10,000? Yes, and here's why. To answer `OFFSET 10000`, Postgres has to find the first 10,000 rows and throw them away. That gets slower the deeper you go, and it's a cheap way for someone to make your database work hard. A menu never has 10,000 dishes, so for the menu that limit costs nothing.

`h.svc.List` is a one-line pass-through in `menu.Service` today. It's still worth having: it's where a rule like "customers never see hidden dishes" would go.

## Seeing offset pagination
<!-- bite: 64ea804a-75ae-49d8-a598-3dcbf104a661 -->

Five dishes under ₦3,000, sorted by price, two to a page.

![GET /menu?maxPrice=3000&sort=priceNaira&limit=2 over five dishes: sorted by price, then id, Beans and plantain 1200, Jollof rice 1500 (id 1), Fried rice 1500 (id 3), Pepper soup 2000, Egusi 2500; offset=0 gives the first two, offset=2 the next two, offset=4 the last one, and every page carries meta.total 5; the two 1500 dishes always come back in id order, so neither repeats or vanishes between pages](../../../images/nh-offset-pages.svg)

## Step 6: field selection
<!-- bite: 938bc2b7-38cd-411a-805e-5ba0cf61342c -->

`fields=name,priceNaira` should send `{"id":"1","name":"Jollof rice","priceNaira":1500}` for each dish. In JavaScript you'd just copy some keys. In Go, a `Dish` is a struct with all its fields, always. So for field selection we turn each dish into a **map**, keep the keys asked for, and send the maps.

First the reader, in `query.go`:

```go
// Fields reads "name,priceNaira", checking each against the allowed names.
func (q *Query) Fields(name string, allowed []string) []string {
	raw := q.get(name)
	if raw == "" {
		return nil // nil means "every field"
	}
	fields := strings.Split(raw, ",")
	for _, f := range fields {
		if !slices.Contains(allowed, f) {
			q.fail(name, f+" is not a field of this resource")
			return nil
		}
	}
	return fields
}
```

## Step 6: picking the fields
<!-- bite: 6b68a7e2-4fd9-44de-8047-0a7e5a6e00a9 -->

The picker, in `json.go`:

```go
// Pick turns each item into a map holding only the given fields, plus "id".
// With no fields, it returns the items unchanged.
func Pick[T any](items []T, fields []string) any {
	if len(fields) == 0 {
		return items
	}
	keep := map[string]bool{"id": true}
	for _, f := range fields {
		keep[f] = true
	}
	out := make([]map[string]json.RawMessage, 0, len(items))
	for _, item := range items {
		b, err := json.Marshal(item)
		if err != nil {
			return items
		}
		var all map[string]json.RawMessage
		json.Unmarshal(b, &all)
		for key := range all {
			if !keep[key] {
				delete(all, key)
			}
		}
		out = append(out, all)
	}
	return out
}
```

It encodes each item to JSON, decodes that into a map, and deletes the keys not wanted. `json.RawMessage` means "keep this value as the exact JSON it was", so numbers, dates and the `"id":"1"` string come out precisely as they went in. It always keeps `id`, because a client can't do much with an item it can't point back to.

In `menu.go`, the allowed names:

```go
var dishFieldNames = []string{"id", "name", "priceNaira", "available", "special", "portionsLeft", "createdAt"}
```

Encoding twice costs a little time, and only when `fields` is used, on a page of at most 100 items. That's a good trade for code this simple. Notice also what field selection does **not** do: it doesn't change the SQL. The database still reads every column, which for a seven-column table is nothing. Field selection here saves **network**, which is what the slow phone needed.

## The Go in this lesson
<!-- bite: fab2ec4d-4ba4-4675-9383-ae21fa3484eb -->

1. **`url.Values`**: The type `r.URL.Query()` returns: a `map[string][]string`, since a name can appear more than once (`?a=1&a=2`). `.Get` gives the first value.
2. **A struct that collects errors** (`Query` with `errs` and `Err()`): Errors are ordinary values, so you can keep them in a slice and report them later. `bufio.Scanner` in the standard library does the same.
3. **`map[string]bool{}`** used as a **set**: The key is what matters; reading a missing key gives `false`, so `q.used[name]` is "has this been read?".
4. **`strconv.Atoi`**: Text to `int` ("ASCII to integer"), with an error if it isn't one.
5. **`*int` for "maybe a number"**: `OptionalInt` returns `nil` when the parameter wasn't sent, the same trick as PATCH's pointer fields.
6. **`allowed ...string`** and **`slices.Contains`**: A variadic parameter, then the standard check "is this value in the slice?".
7. **`for name := range q.values`**: `range` over a map gives each key, in a random order. Never rely on the order.

## The Go in this lesson, continued
<!-- bite: 0c929635-17d7-4cd6-934b-2a79f3c82975 -->

8. **`add := func(condition string, value any) { ... }`**: A function stored in a variable, inside another function. It's a closure, so it can append to `where` and `args`.
9. **`fmt.Sprintf("price_naira >= $%d", len(args))`** and **`%%`**: `%d` drops a number into the text; `%%` writes a single `%`.
10. **`args...`**: Passing a slice to a variadic parameter. `Query(ctx, sql, args...)` spreads the slice out as separate arguments.
11. **`strings.NewReplacer(old1, new1, old2, new2, ...)`**: Builds a replacer that swaps all those pairs in one pass. Safe to share between goroutines.
12. **`func Pick[T any](items []T, fields []string) any`**: A generic function. `T` is whatever item type the caller passes, so one `Pick` works for dishes and, later, orders.
13. **`json.RawMessage`**: A `[]byte` holding JSON exactly as it was. Decoding into `map[string]json.RawMessage` splits an object into its keys without touching the values.
14. **`delete(all, key)`**: Removes a key from a map. Deleting while ranging over the same map is allowed in Go.

## Your project so far
<!-- bite: 47cac7a0-9c15-403c-9f1e-bc4242b77a06 -->

```text
mama-put/
└── internal/
    ├── httpx/
    │   ├── json.go              ← WriteList (data + meta), Pick[T] for field selection
    │   └── query.go             ← NEW: Query: Int, OptionalInt, Bool, String, OneOf, Sort, Fields, Err
    ├── listing/
    │   └── listing.go           ← NEW: SortField
    └── menu/
        ├── menu.go              ← ListQuery replaces ListFilter; SortableFields, dishFieldNames
        ├── postgres.go          ← List builds WHERE, ORDER BY, LIMIT and OFFSET safely, and counts
        ├── service.go           ← Store.List(ctx, ListQuery) returns dishes and a total
        └── handlers.go          ← list reads ten parameters, answers with meta
```

Only the new and changed files are shown. `menu.MemoryStore` needs the new `List` too (see the practice).

## Common mistakes
<!-- bite: dd7d8bc2-ce17-44fe-87cc-f49cbb7235e2 -->

1. **Client text in SQL.** `"ORDER BY " + r.URL.Query().Get("sort")` is SQL injection. Look the text up in an allow-list, and use what the list gives back.
2. **No maximum `limit`.** `limit=1000000` is "send everything" again.
3. **Ignoring unknown parameters.** A misspelled filter that silently does nothing looks like a broken app. Answer 400.
4. **Sorting without a unique last column.** Ties come back in any order, and items repeat or vanish between pages. End with `id`.
5. **Counting with different filters than the page.** The count and the page must use the same `WHERE` and the same values.
6. **Forgetting `%` and `_` in search.** They're wildcards in `LIKE`. Escape them.

## Check your understanding
<!-- bite: 42888c83-5cd3-4616-8372-ff3265737506 -->

Try each one before you open the answer.

1. <!-- q: open id="e0e2583d" -->
   A client sends `GET /menu?sort=-price_naira`. What happens, and why is that the right answer even though the column really is called `price_naira`?

   <details><summary>Answer</summary>

   A 400: `price_naira is not a field you can sort by`. The allow-list is keyed by the API's names (`priceNaira`). Clients should never need to know, or be able to use, the database's names, so a column can be renamed without breaking anyone.

   </details>

2. <!-- q: mcq id="214f82e2" -->
   `maxPrice=2000&q=rice&limit=20` reaches the menu's `List` with no offset sent. What is `args` when the page query runs?

   - [x] `[2000, "rice", 20, 0]`
   - [ ] `[20, 0]`, because filters are written straight into the SQL
   - [ ] `["price_naira <= 2000", "rice", 20, 0]`
   - [ ] `[2000, "%rice%", 20]`

   <details><summary>Answer</summary>

   `[2000, "rice", 20, 0]`. Each filter appends only its value; its condition goes into `where` with a counted placeholder. The `%` signs are in the SQL text (`'%' || $2 || '%'`), not in the value, and the limit and offset are added last.

   </details>

3. <!-- q: open id="86926e73" -->
   A customer searches `q=50%`. What value does Postgres receive, and what does it match?

   <details><summary>Answer</summary>

   The value `50\%`, inside `'%' || $1 || '%'`, so the pattern is `%50\%%`. It matches names containing the literal text "50%", not "50 followed by anything".

   </details>

4. <!-- q: exact id="cbc788cf" answer="3" -->
   The menu has 7 dishes, and a client pages through them with `limit=3`, starting at `offset=0`. How many requests does it need to see all 7? Answer with a number.

   <details><summary>Answer</summary>

   3: offsets 0, 3 and 6. The last page, `offset=6`, holds just 1 dish, and `meta.total` (7) tells the client there's nothing after it.

   </details>

5. <!-- q: mcq id="f2f7ad67" -->
   Two dishes cost ₦1,500, and the menu is sorted with `sort=priceNaira`. Why does the store add `id` to the end of every `ORDER BY`?

   - [x] So the two always come back in the same order, and none repeats or vanishes between pages
   - [ ] Because Postgres refuses `ORDER BY` without a unique column
   - [ ] So cheaper dishes come first
   - [ ] So `meta.total` is right

   <details><summary>Answer</summary>

   Without it, Postgres may return the two ₦1,500 dishes in either order, and the order can change between page 1 and page 2, so one appears twice and the other never. `id` is unique, so it settles every tie the same way each time.

   </details>

6. <!-- q: open id="c85a4dac" -->
   Why does `Pick` always keep `id`, even when `fields=name,priceNaira` doesn't ask for it?

   <details><summary>Answer</summary>

   Because a client needs it to do anything with an item: open it, change it, order it. A list of names with no IDs is a dead end.

   </details>

## Practice
<!-- bite: 1e078af2-4f4b-4272-8a2a-3a162c4c6c77 -->

1. Change `GET /menu/specials` to call the same `list` code with `OnlySpecials: true`, so it gets paging and sorting too. Then check it still answers exactly as before when called with no parameters.
2. Update `menu.MemoryStore` to the new `List(ctx, ListQuery)`, filtering and sorting in Go, so the service tests still compile and pass.
3. Write `internal/httpx/query_test.go`: a table of URLs and the field errors you expect. Include an unknown parameter, `limit=0`, `limit=abc`, `sort=-name,password`, and a URL with no problems.

**Done when** `make test` passes, and `GET /menu?maxPrice=2000&sort=-priceNaira&fields=name,priceNaira&limit=2` gives two small objects with `meta.total`.

## Before moving on
<!-- bite: 1392c3e1-ea4e-40ee-b5db-32d276781e9c -->

Mama Put's menu now does what each client needs: filtered, searched, sorted, paged and trimmed, with every parameter checked and every value safely in a placeholder.

The menu changes a few times a day, so page numbers suit it. The kitchen's order list changes every minute, and there, "page 2" can quietly skip a customer.

**Next:** [[backend/frameworks/net-http/03-designing-the-api-properly/017-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]. Why page numbers lie on a changing list, and the bookmark that doesn't.

## Related
<!-- bite: 4e91fbc9-0952-40c9-8aaf-29263d3dd3c7 -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — query parameters as "how you want it"
- [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — why values go in placeholders
- [[backend/frameworks/express/03-designing-the-api-properly/016-listing-1|The same lesson in Express]] — the same design with zod
- [[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-2|Previous: Transactions and Isolation 2]]

## About this lesson
<!-- bite: cd075c0b-f5d7-4378-b3f4-2eb25ccc5b50 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, pictures, quiz) without running the code again.
- **Level:** Intermediate. Lesson 16, part 1 of 2 on lists, in [[backend/frameworks/net-http/index|net/http]]. Covers designing list query parameters, a `Query` reader that collects every mistake, sorting through an allow-list, a `WHERE` built from optional filters with counted placeholders, search escaping, offset pagination with a total, and field selection with `Pick`. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17.
- **History:** split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10; brought to the standard on 2026-12-11.
