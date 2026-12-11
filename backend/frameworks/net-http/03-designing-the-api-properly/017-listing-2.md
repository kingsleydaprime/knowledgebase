---
id: 193b6197-eaea-412c-845a-1b26111517e1
---

---
---

# Pagination, Filtering, Searching, Sorting and Field Selection 2: The Menu's List in SQL, Pages and Picked Fields

The query reader now checks everything a client sends, and `Sort` hands back allow-listed columns. But checked values are not a query. So how do they become one SQL statement that returns one page — and the total that match — without any client text getting in?

## Before you start
<!-- bite: 553d4fe7-196b-4aba-afca-354a63fde39c -->

You should have:

1. Finished [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Pagination, Filtering, Searching, Sorting and Field Selection 1: Designing the Query and Checking It]], so `httpx.Query` reads and checks every parameter and `Sort` returns `listing.SortField` values.
2. Read [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], for the pool, the menu store and the placeholders rule.

After this lesson you will be able to:

1. Build a `WHERE` clause from optional filters, with every value in a numbered placeholder.
2. Count the matches with the same `WHERE`, and always end the sort with `id`.
3. Answer one offset page of the menu, with the page details in `meta`.
4. Send only the fields a client asks for, with `Pick` — and say why that saves network, not queries.

## What building a list query is
<!-- bite: 1a68f9dc-3e51-4107-a5d1-5ed6dad3f2fe -->

**Building a list query is turning checked filter, sort and page values into one SQL query that returns one page, plus the total number that match.** The filters become conditions with placeholders, the sort becomes `ORDER BY` text from your own allow-list, and the limit and offset go last. This is part 2 of 3 on lists: part 1 designed and checked the parameters, this part runs them, and part 3 gives the kitchen's orders a cursor instead of page numbers.

## Where we stopped
<!-- bite: 9bfdcbcd-366b-4301-92d0-658be4991408 -->

Part 1 ended with checked values and nothing running them: a `ListQuery` of filters, a `[]listing.SortField`, a limit and an offset. The menu store still returns every dish it has, and `GET /menu` has no page to send. Now the checked values have to become SQL.

## Think of it like this
<!-- bite: fae580e0-b36b-4ee0-be99-344dd80a5eae -->

Mama takes an order slip and pins condition slips to it as customers ask: "under ₦2,000", "contains rice", "cheapest first". Each slip is one condition, pinned in the order it arrived, so the kitchen reads them top to bottom. Before she tears off one page for the cook, she counts every slip that matched — that count is the total, and it is counted with the same slips, not a fresh look.

**Where the picture stops working.** A condition slip carries its own words with it. In SQL the words (the condition) and the values travel separately: the condition says `price_naira <= $1` and the value `2000` rides along in a list, numbered by where it was added. That separation is what keeps a typed value from ever becoming SQL.

## Terms used in this lesson
<!-- bite: 0b9e1a14-f0f1-4af8-a570-15268cf81a4c -->

1. **Placeholder**: This is a numbered slot in the SQL text, like `$1` or `$2`, where a value is put at the moment the query runs. The value never becomes part of the SQL text.
2. **`add` closure**: This is the little function inside `List` that appends one value to the argument list and its condition, with the right placeholder number, to the `WHERE` being built.
3. **Total**: This is how many rows match the filters, counted with the same `WHERE` before any limit, so a client knows how many pages there are.
4. **Offset pagination**: This is asking for a page by how many items to skip: `limit=20&offset=40` is "items 41 to 60". Part 3 is where it breaks.
5. **`meta`**: This is the part of the response envelope beside `data` that carries the page details: here `limit`, `offset` and `total`.
6. **Field selection**: This is also called **sparse fieldsets**. The client lists the fields it wants, like `fields=name,priceNaira`, and gets only those. `Pick` does the trimming.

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
<!-- bite: 0c929635-17d7-4cd6-934b-2a79f3c82975 -->

1. **`add := func(condition string, value any) { ... }`**: A function stored in a variable, inside another function. It's a closure, so it can append to `where` and `args`.
2. **`fmt.Sprintf("price_naira >= $%d", len(args))`** and **`%%`**: `%d` drops a number into the text; `%%` writes a single `%`.
3. **`args...`**: Passing a slice to a variadic parameter. `Query(ctx, sql, args...)` spreads the slice out as separate arguments.
4. **`strings.NewReplacer(old1, new1, old2, new2, ...)`**: Builds a replacer that swaps all those pairs in one pass. Safe to share between goroutines.
5. **`func Pick[T any](items []T, fields []string) any`**: A generic function. `T` is whatever item type the caller passes, so one `Pick` works for dishes and, later, orders.
6. **`json.RawMessage`**: A `[]byte` holding JSON exactly as it was. Decoding into `map[string]json.RawMessage` splits an object into its keys without touching the values.
7. **`delete(all, key)`**: Removes a key from a map. Deleting while ranging over the same map is allowed in Go.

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

1. <!-- q: mcq id="214f82e2" -->
   `maxPrice=2000&q=rice&limit=20` reaches the menu's `List` with no offset sent. What is `args` when the page query runs?

   - [x] `[2000, "rice", 20, 0]`
   - [ ] `[20, 0]`, because filters are written straight into the SQL
   - [ ] `["price_naira <= 2000", "rice", 20, 0]`
   - [ ] `[2000, "%rice%", 20]`

   <details><summary>Answer</summary>

   `[2000, "rice", 20, 0]`. Each filter appends only its value; its condition goes into `where` with a counted placeholder. The `%` signs are in the SQL text (`'%' || $2 || '%'`), not in the value, and the limit and offset are added last.

   </details>

2. <!-- q: open id="86926e73" -->
   A customer searches `q=50%`. What value does Postgres receive, and what does it match?

   <details><summary>Answer</summary>

   The value `50\%`, inside `'%' || $1 || '%'`, so the pattern is `%50\%%`. It matches names containing the literal text "50%", not "50 followed by anything".

   </details>

3. <!-- q: exact id="cbc788cf" answer="3" -->
   The menu has 7 dishes, and a client pages through them with `limit=3`, starting at `offset=0`. How many requests does it need to see all 7? Answer with a number.

   <details><summary>Answer</summary>

   3: offsets 0, 3 and 6. The last page, `offset=6`, holds just 1 dish, and `meta.total` (7) tells the client there's nothing after it.

   </details>

4. <!-- q: mcq id="f2f7ad67" -->
   Two dishes cost ₦1,500, and the menu is sorted with `sort=priceNaira`. Why does the store add `id` to the end of every `ORDER BY`?

   - [x] So the two always come back in the same order, and none repeats or vanishes between pages
   - [ ] Because Postgres refuses `ORDER BY` without a unique column
   - [ ] So cheaper dishes come first
   - [ ] So `meta.total` is right

   <details><summary>Answer</summary>

   Without it, Postgres may return the two ₦1,500 dishes in either order, and the order can change between page 1 and page 2, so one appears twice and the other never. `id` is unique, so it settles every tie the same way each time.

   </details>

5. <!-- q: open id="c85a4dac" -->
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
<!-- bite: 85b98864-9ede-4c51-9e91-c1cb0abe0279 -->

Mama Put's menu now does what each client needs: filtered, searched, sorted, paged and trimmed, with every parameter checked and every value safely in a placeholder.

The menu changes a few times a day, so page numbers suit it. The kitchen's order list changes every minute, and there, "page 2" can quietly skip a customer.

**Next:** [[backend/frameworks/net-http/03-designing-the-api-properly/018-listing-3|Pagination, Filtering, Searching, Sorting and Field Selection 3: Cursors for the Kitchen]]. Why page numbers lie on a changing list, and the bookmark that doesn't.

## Related
<!-- bite: 867ff491-318b-4e87-9504-1e7751a8bcc9 -->

- [[backend/03-api-engineering/04-pagination-1/index|Pagination 1]] — offset pages, in the core backend course
- [[backend/frameworks/net-http/03-designing-the-api-properly/016-listing-1|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 1]]
- [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — why values go in placeholders
- [[backend/frameworks/express/03-designing-the-api-properly/016-listing-1|The same lesson in Express]] — the same steps with zod and SQL

## About this lesson
<!-- bite: 75cce251-7ee0-4e9a-9ecb-fe9677a7dc6c -->

- **Not run yet:** split on 2026-12-11 and brought to the standard the same day (question line, pictures, quiz) without running the code again.
- **Level:** Intermediate. Lesson 17, part 2 of 3 on lists, in [[backend/frameworks/net-http/index|net/http]]. Covers building a `WHERE` from optional filters with counted placeholders, counting with the same `WHERE`, `ORDER BY` from the allow-list with `id` last, search escaping, offset pagination with a total in `meta`, and field selection with `Pick`. Written for Go 1.24 or later, pgx v5 and PostgreSQL 17.
- **History:** split from the old lesson *Pagination, Filtering, Searching, Sorting and Field Selection* on 2026-12-10, brought to the standard on 2026-12-11, then split again on 2026-12-11 (his call: "Split 016") so the SQL-and-handler half stands alone. The old lesson's id stayed with part 1.
