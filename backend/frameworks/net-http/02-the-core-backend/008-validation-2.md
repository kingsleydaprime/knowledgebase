---
id: 914c73ee-014d-43b5-a957-09d43c06d7ee
---

# Input Validation 2: Checking Every Request

In part 1 we built a strict decoder and wrote the rules as tags, but no handler uses them yet. So how does every handler check its body, its path and its query in one line, and which checks belong at the door rather than in Mama's rules?

## Before you start
<!-- bite: d85dc703-723b-4b1f-9b8d-f561514a4358 -->

You should have `decodeJSON`, `Decode[T]` and the `validate` tags from [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Input Validation 1]].

After this lesson you will be able to:

1. Check every body through `Decode`, and answer 400 with every bad field listed.
2. Parse path and query values into real types, and refuse bad ones.
3. Say which checks belong at the door (400) and which belong in the service (404, 409, 422).

## What checking every request means
<!-- bite: 2a01883d-0b3e-4688-b074-5c39536cbe8d -->

**Checking every request means each handler runs everything the client sent (the body, the path values, the query string) through the door's checks before it does anything else, and stops with a 400 if any of it is wrong.**

This is part 2 of 2 on validation. We put `Decode` into every handler, add two small helpers for path and query values, and then draw the line between a request that's badly formed and one that's fine but breaks one of Mama's rules.

## Where we stopped
<!-- bite: 11313812-f32d-44dd-bd6f-5b01e9c36292 -->

Part 1 ended with checks that protect nothing yet. This still gets through `POST /menu`, because the handler decodes the old way:

```bash
curl -s -X POST localhost:8080/menu -H "X-Staff-Key: mama-secret" \
  -H "Content-Type: application/json" -d '{"name":"","priceNaira":-5}'
```

By the end of this lesson it gets a 400 that names both fields, and nothing reaches the service.

## Step 3: handlers that use it
<!-- bite: d93776e4-5c59-4692-9b89-df66aa484ddb -->

The `add` handler in `internal/menu/handlers.go` becomes:

```go
func (h *Handler) add(w http.ResponseWriter, r *http.Request) {
	in, err := httpx.Decode[NewDish](w, r)
	if err != nil {
		httpx.WriteInputError(w, err)
		return
	}
	dish, err := h.svc.Add(in)
	if err != nil {
		writeError(w, err)
		return
	}
	w.Header().Set("Location", "/menu/"+dish.ID)
	httpx.WriteJSON(w, http.StatusCreated, dish)
}
```

And `WriteInputError`, in `internal/httpx/json.go`:

```go
func WriteInputError(w http.ResponseWriter, err error) {
	var in *InputError
	if errors.As(err, &in) {
		WriteJSON(w, http.StatusBadRequest, in)
		return
	}
	http.Error(w, "something went wrong on our side", http.StatusInternalServerError)
}
```

Do the same for `change` (with `DishChanges`), `place` (with `NewOrder`) and `setStatus` (with `StatusChange`). Now try the bad requests again:

```bash
curl -s -X POST localhost:8080/menu -H "X-Staff-Key: mama-secret" \
  -H "Content-Type: application/json" -d '{"name":"Moi moi","priceNiara":800}'
# {"error":"\"priceNiara\" is not a field we accept"}

curl -s -X POST localhost:8080/menu -H "X-Staff-Key: mama-secret" \
  -H "Content-Type: application/json" -d '{"name":"","priceNaira":-5}'
# {"error":"some fields are not valid","fields":[
#   {"field":"name","message":"is required"},
#   {"field":"priceNaira","message":"must be more than 0"}]}

curl -s -X POST localhost:8080/menu -H "X-Staff-Key: mama-secret" \
  -H "Content-Type: application/json" -d '{"name":"Moi moi","priceNaira":"800"}'
# {"error":"\"priceNaira\" must be a int"}
```

"Must be a int" is Go's type name leaking out. Fixing it is the practice.

## Step 4: path and query values are input too
<!-- bite: 7b7d6316-56be-4a2f-b473-db49b52dcbdf -->

`r.PathValue("id")` and `r.URL.Query().Get(...)` are strings the client typed. They need the same care.

Our IDs are positive whole numbers. Add to `internal/httpx/json.go`:

```go
// PathID reads a path value that must be a positive whole number.
func PathID(r *http.Request, name string) (string, error) {
	raw := r.PathValue(name)
	n, err := strconv.ParseInt(raw, 10, 64)
	if err != nil || n < 1 {
		return "", &InputError{Message: name + " must be a positive whole number"}
	}
	return raw, nil
}

// QueryBool reads an optional true/false query value. Missing means false.
func QueryBool(r *http.Request, name string) (bool, error) {
	raw := r.URL.Query().Get(name)
	if raw == "" {
		return false, nil
	}
	b, err := strconv.ParseBool(raw)
	if err != nil {
		return false, &InputError{Message: name + " must be true or false"}
	}
	return b, nil
}
```

Add `"strconv"` to the imports. `PathID` still returns the ID as a string, because that's what our stores use; the database in [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]] will want the number, and it changes then.

The `get` and `list` handlers use them:

```go
func (h *Handler) get(w http.ResponseWriter, r *http.Request) {
	id, err := httpx.PathID(r, "id")
	if err != nil {
		httpx.WriteInputError(w, err)
		return
	}
	dish, err := h.svc.Get(id)
	if err != nil {
		writeError(w, err)
		return
	}
	httpx.WriteJSON(w, http.StatusOK, dish)
}

func (h *Handler) list(w http.ResponseWriter, r *http.Request) {
	onlyAvailable, err := httpx.QueryBool(r, "available")
	if err != nil {
		httpx.WriteInputError(w, err)
		return
	}
	httpx.WriteJSON(w, http.StatusOK, h.svc.List(onlyAvailable))
}
```

Now `GET /menu/abc` is a 400 that says why, instead of a 404 that pretends we looked. And `?available=yes` is a 400, instead of quietly showing everything. `strconv.ParseBool` accepts `true`, `false`, `1`, `0`, `t`, `f` and a few more, which is friendly enough.

Should a bad ID be 400 or 404? Teams disagree. We use **400**, because `abc` can never be a dish's ID: it's a mistake in the request, not a missing thing. `GET /menu/999` is a 404, because it could exist and doesn't.

## The line between validation and rules
<!-- bite: dedf4a05-fb4e-4997-a819-8f1ae60585af -->

Now there are two layers of checks, and it matters which check goes where.

**At the door (the handler, through `Decode`):** anything you can check by looking at the request alone. Is it JSON? Are the fields known? Is the name present and short enough? Is the quantity between 1 and 20? Is the ID a number? These give **400 Bad Request**.

**In the service:** anything that needs to know the state of the world. Does dish 7 exist? Is it available? Is the shop open? Is this status change going forwards? These give 404, 409 or **422 Unprocessable Content** ("I understood you, and the answer is no").

Should the service still check that a price is positive, when `Decode` already did? **Yes.** The service will be called from other places that don't go through `Decode`: a background job, the GraphQL API in [[backend/frameworks/net-http/06-other-ways-to-talk/051-graphql-1|GraphQL 1]], the MCP server in [[backend/frameworks/net-http/06-other-ways-to-talk/055-mcp-server-1|MCP Server 1]], a test. The rule "a dish's price is positive" is Mama's rule, and the service must hold it no matter who calls. The door check is there to give a clear, early, field-by-field answer to HTTP clients. It's a kindness, and an early defence, not the only line.

Two small extras that belong in the service too, because every caller needs them:

1. **Trim the name.** `"   "` passes `required` (it isn't empty), and a name of only spaces is useless. In `menu.Service.Add`, start with `in.Name = strings.TrimSpace(in.Name)`, then check it isn't empty.
2. **Don't trust totals.** We already work out `TotalNaira` in the service from the menu's price. A client can't even send a total now: `"totalNaira"` is an unknown field.

## Seeing which status
<!-- bite: dbda1f4e-8e44-4d89-8676-12db66303e7c -->

Here is the order Mama Put API checks `POST /orders`, and the status each failure gets. The door checks the shape; everything after it is the service.

![POST /orders checked in the order the code runs: the door (Decode with the NewOrder tags) answers 400 for anything wrong in the request itself, like quantity 21 or dishId "abc"; the service then answers 422 when the shop is closed at 06:00 or dish 9 has finished, 404 when dish 99 doesn't exist; otherwise 201 Created](../../../images/nh-door-vs-service.svg)

## The Go in this lesson
<!-- bite: dd904c99-99aa-4d77-831d-048135350350 -->

1. **`httpx.Decode[NewDish](w, r)`**: Calling a generic function with its type in square brackets. Go can sometimes work out the type from the arguments, but here nothing in `w` or `r` says which type you want, so you must write it.
2. **`strconv.ParseInt(raw, 10, 64)`** and **`strconv.ParseBool(raw)`**: Turn text into a number (in base 10, fitting in 64 bits) or a boolean, returning an error if the text isn't one.
3. **`err != nil || n < 1`**: `||` means "or", and Go stops at the first true part. If parsing failed, `n` is never looked at.
4. **`strings.TrimSpace(in.Name)`**: Returns the text with spaces, tabs and newlines cut from both ends. `"   "` becomes `""`.
5. **`http.Error(w, msg, code)`**: The standard library's quick plain-text error answer. We only use it for the "something went wrong on our side" case, and the next lesson replaces it.

## Your project so far
<!-- bite: ef55587e-59fc-48ea-9bd2-4dbe840a63ca -->

```text
mama-put/
├── .gitignore
├── go.mod                       ← now requires github.com/go-playground/validator/v10
├── go.sum                       ← NEW: fingerprints of every downloaded package (commit it)
├── cmd/
│   └── api/
│       └── main.go
└── internal/
    ├── app/
    │   └── app.go
    ├── httpx/
    │   ├── json.go              ← InputError, Decode[T], PathID, QueryBool, WriteInputError
    │   └── middleware.go
    ├── menu/
    │   ├── menu.go              ← validate tags on NewDish and DishChanges
    │   ├── store.go
    │   ├── service.go           ← trims the name; still checks the price
    │   ├── service_test.go
    │   └── handlers.go          ← every body through Decode, every ID through PathID
    └── orders/
        ├── orders.go            ← validate tags on NewOrder; StatusChange
        ├── store.go
        ├── service.go
        ├── service_test.go
        └── handlers.go          ← the same
```

## Common mistakes
<!-- bite: aa4f6275-0109-47d2-8fe8-0d54d0162d33 -->

1. **No size limit on the body.** Every body goes through `MaxBytesReader`. Without it, one request can take your server's memory.
2. **Forgetting `DisallowUnknownFields`.** Typos become silent zeros. A price of 0 that should have been 800 is a bad day.
3. **Only reporting the first bad field.** Collect them all. Clients fix everything in one go.
4. **Sending Go's error text.** `cannot unmarshal string into Go struct field` means nothing to a phone developer. Translate it.
5. **Trusting path and query values.** `r.PathValue` is whatever the client typed. Parse it into the type you need.
6. **Rules only at the door.** The service is called from places that never pass the door. Mama's rules live in the service.
7. **Business rules at the door.** "Is the dish available?" can't be a struct tag. It needs the store, so it's the service's job.
8. **A new validator per request.** It's slow and throws away its cache. One shared `*validator.Validate`.

## Check your understanding
<!-- bite: 1d179a80-d9fa-444d-8d5d-592bf0b7cbaf -->

Try each one before you open the answer.

1. <!-- q: mcq id="e16c3332" -->
   Mama Put API runs this lesson's code. Two requests come in: `GET /menu/abc` and `GET /menu/999`, and there is no dish 999. What do they get?

   - [x] 400 for `abc`, because it can never be an ID; 404 for `999`, because it could exist and doesn't
   - [ ] 404 for both
   - [ ] 400 for both
   - [ ] 200 with an empty body for both

   <details><summary>Answer</summary>

   `PathID` refuses `abc` before the service is asked: it's a mistake in the request. `999` is a fine ID, so the service looks, finds nothing, and the answer is 404.

   </details>

2. <!-- q: exact id="dc3a5dcd" answer="400" -->
   `QueryBool` reads `?available=...` with `strconv.ParseBool`. A client sends `GET /menu?available=yes`. What status do they get?

   <details><summary>Answer</summary>

   400. `ParseBool` accepts `true`, `false`, `1`, `0`, `t`, `f` and a few more, but not `yes`. Refusing it is better than quietly showing every dish.

   </details>

3. <!-- q: mcq id="eef4e59b" -->
   Which of these checks belongs in `orders.Service.Place`, not in a `validate` tag?

   - [x] Dish 9 has finished for today
   - [ ] `quantity` is a whole number
   - [ ] `dishId` contains only digits
   - [ ] The body has no unknown fields

   <details><summary>Answer</summary>

   You can't tell whether dish 9 has finished by looking at the request; you need the menu. Anything that needs the state of the shop is a business rule and lives in the service.

   </details>

4. <!-- q: open id="1436c912" -->
   The quantity must be between 1 and 20, and the `validate` tag on `NewOrder` already checks it. Should `orders.Service.Place` check it too? Why?

   <details><summary>Answer</summary>

   Yes. The service is called from places that don't use `Decode` (background jobs, GraphQL, MCP, tests), and the 20-plate limit is Mama's rule. The tag gives HTTP clients a clear, early answer; the service makes sure the rule is never broken.

   </details>

5. <!-- q: mcq id="5139be66" -->
   A dish is added with the name `"   "` (three spaces). The tag says `required,max=80`. What stops it?

   - [x] Nothing at the door, because three spaces isn't empty; `menu.Service.Add` trims it to `""` and refuses it
   - [ ] `required`, because spaces count as empty
   - [ ] `max=80`
   - [ ] `DisallowUnknownFields`

   <details><summary>Answer</summary>

   `required` only refuses the empty string. That's why the service starts with `strings.TrimSpace` and then checks the name isn't empty.

   </details>

## Practice
<!-- bite: 03662fd2-bb9d-4679-b119-598fcd378a2d -->

1. Make `describeJSONError` say "must be a number" for numeric Go types and "must be text" for `string`, instead of "must be a int". Hint: `typeErr.Type.Kind()` tells you the kind, like `reflect.Int` or `reflect.String`.
2. Add a `note` field to `NewOrder`, at most 200 characters, optional ("extra pepper, abeg"). Make sure a note of 201 characters gets a 400 naming the field.
3. Write a test for `httpx.Decode` in `internal/httpx/json_test.go`. Use `httptest.NewRequest` to build a request with a body, and `httptest.NewRecorder()` as the `ResponseWriter`. Test: unknown field, two objects, wrong content type, a 2 MB body, and a good body.

**Done when** `go test ./...` passes, `{"priceNaira":"800"}` answers "must be a number", and a 201-character note gets a 400 that names `note`.

## Before moving on
<!-- bite: dc5c42ce-a9e6-493f-93d7-01de4eed23f3 -->

Everything a request brings in is now checked at the door. Bodies are capped, strict and fully validated, every bad field is reported at once, and IDs and query values are parsed into real types. The service still holds Mama's rules, for every caller.

But look at the answers Mama Put API sends now. A bad body gives `{"error": "...", "fields": [...]}`. A missing dish gives plain text from `http.Error`. A panic gives a different plain text. Success gives a bare object, or a bare array. A phone app has to handle four shapes, and none of them carry anything you could use to find the request in your logs. Every handler also repeats the same `if err != nil { write...; return }` dance.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses 1: One Shape, in Business Words]]. One error type for the whole app, with a kind, a code and a message, and no HTTP in it.

## Related
<!-- bite: 45b0a2ff-116d-4e7d-b5e8-fc8e2347bf58 -->

- [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Previous: Input Validation 1]]
- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea behind this lesson
- [[backend/frameworks/express/02-the-core-backend/008-validation-2|The same lesson in Express]] — a `validate` helper and zod

## About this lesson
<!-- bite: 65562b51-d19e-459a-8017-fa7563cc624d -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, quiz) without running the code again.
- **Level:** Intermediate. Lesson 08, part 2 of 2 on input validation, in [[backend/frameworks/net-http/index|net/http]]. Covers `Decode` in every handler, `PathID` and `QueryBool`, and the line between validation (400) and business rules (404, 409, 422). Written for Go 1.24 or later and `go-playground/validator` v10.
- **History:** split from the single "Input Validation" lesson on 2026-12-10.
