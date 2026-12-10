---
id: 531d586f-5dbc-402f-8430-fce8d60e704e
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

**This lesson carries on from [[backend/frameworks/net-http/03-designing-the-api-properly/022-api-docs-1|API Docs with OpenAPI 1: Schemas That Describe Themselves]].**

## Step 4: serve the spec and the docs
<!-- bite: 3652923d-509b-499e-b270-778c0d4da547 -->

The spec files must be inside the program, like the migrations, so the served document always matches the build. `openapi/openapi.go`:

```go
// Package openapi holds the API documents, embedded in the program.
package openapi

import "embed"

//go:embed *.yaml
var FS embed.FS
```

In `internal/app/app.go`, before the versions are registered:

```go
mux.Handle("GET /v2/openapi.yaml", serveSpec("v2.yaml"))
mux.Handle("GET /v1/openapi.yaml", serveSpec("v1.yaml"))
mux.HandleFunc("GET /docs", func(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	w.Write(docsPage)
})
```

`/v1/openapi.yaml` is registered on the **main** mux, so it's more specific than `/v1/` and isn't sent through the v1 mux and its deprecation headers. (`v1.yaml` is in the practice.) And the two helpers:

```go
func serveSpec(name string) http.Handler {
	return httpx.HandlerFunc(func(w http.ResponseWriter, r *http.Request) error {
		b, err := fs.ReadFile(openapi.FS, name)
		if err != nil {
			return apperr.New(apperr.NotFound, "spec-not-found", "There's no document for that version yet.")
		}
		w.Header().Set("Content-Type", "application/yaml")
		w.Write(b)
		return nil
	})
}

var docsPage = []byte(`<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Mama Put API docs</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui.css">
</head>
<body>
  <div id="docs"></div>
  <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui-bundle.js"></script>
  <script>
    SwaggerUIBundle({
      dom_id: "#docs",
      urls: [
        { url: "/v2/openapi.yaml", name: "v2" },
        { url: "/v1/openapi.yaml", name: "v1 (deprecated)" },
      ],
    });
  </script>
</body>
</html>`)
```

The docs page is a small HTML file that loads **Swagger UI**, a widely used docs viewer, from a CDN, and points it at both specs. The version in the URL is pinned exactly (`@5.17.14`), so the page doesn't change under you when a new Swagger UI is released.

Open `http://localhost:8080/docs` in a browser. You'll see every menu route, grouped under "Menu", with a version picker at the top. Click `GET /v2/menu`, then "Try it out": every query parameter has its own box, its default filled in, and its limits shown. Click "Execute" and the page sends a real request to your app. Click the padlock, paste the staff key, and you can add a dish from the browser.

(Should the docs be public? The phone team, Paystack's reviewers and future you all need them. For a private API, put `/docs` behind the staff key. For a public one, open docs are a feature. Lesson 14 adds a security policy that will need to allow the CDN for this one page.)

## Step 5: what the phone team gets for free
<!-- bite: e870d23e-cf7d-4416-9a26-02bb1dcf1e61 -->

With a spec, the phone team doesn't need to hand-write a client. Generators exist for every language their app might use. For a TypeScript app, for example, `openapi-typescript` turns `http://localhost:8080/v2/openapi.yaml` into TypeScript types for every route, and their code editor then checks every request they write against our API. For a Kotlin or Swift app, `openapi-generator` writes a whole client library.

That's the bigger reason for writing a spec. It isn't just docs for people to read. It's a contract that both sides' **compilers** check.

## Step 6: keep the spec honest
<!-- bite: 07c036f2-d42d-44e6-93dd-d31e5fdec573 -->

Generating the types stops most drift: a renamed field won't compile. Three more habits stop the rest.

**1. Lint it.** A linter checks the spec follows the OpenAPI rules and good practice (every operation has an `operationId`, every response a description, no unused schemas):

```bash
npx @redocly/cli lint openapi/v2.yaml
```

**2. Never let generated code fall behind the spec.** Add a target to the `Makefile`:

```makefile
generate:
	go generate ./...
```

In lesson 29, CI runs `make generate` and fails the build if that changes any file, meaning someone edited the spec and forgot to regenerate (or edited the generated code by hand).

**3. Test the real responses against the spec.** This is the final lock. A test sends real requests to the app, and checks every response (status, headers, body) against what the spec says that operation may return. If a presenter forgets a required field, or a route returns a status the spec doesn't list, the test fails.

`internal/app/contract_test.go`:

```go
package app

import (
	"context"
	"io"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/getkin/kin-openapi/openapi3"
	"github.com/getkin/kin-openapi/openapi3filter"
	"github.com/getkin/kin-openapi/routers/gorillamux"
)

func TestV2MatchesItsSpec(t *testing.T) {
	doc, err := openapi3.NewLoader().LoadFromFile("../../openapi/v2.yaml")
	if err != nil {
		t.Fatal(err)
	}
	if err := doc.Validate(context.Background()); err != nil {
		t.Fatalf("the spec itself is invalid: %v", err)
	}
	router, err := gorillamux.NewRouter(doc)
	if err != nil {
		t.Fatal(err)
	}

	handler := newTestApp(t) // the app with in-memory stores and a known menu

	requests := []*http.Request{
		httptest.NewRequest("GET", "http://localhost:8080/v2/menu", nil),
		httptest.NewRequest("GET", "http://localhost:8080/v2/menu?maxPrice=200000&sort=-price&limit=2", nil),
		httptest.NewRequest("GET", "http://localhost:8080/v2/menu/1", nil),
		httptest.NewRequest("GET", "http://localhost:8080/v2/menu/999", nil),
		httptest.NewRequest("GET", "http://localhost:8080/v2/menu?limit=500", nil),
	}

	for _, req := range requests {
		t.Run(req.Method+" "+req.URL.RequestURI(), func(t *testing.T) {
			rec := httptest.NewRecorder()
			handler.ServeHTTP(rec, req)

			route, params, err := router.FindRoute(req)
			if err != nil {
				t.Fatalf("the spec has no operation for this request: %v", err)
			}
			err = openapi3filter.ValidateResponse(context.Background(), &openapi3filter.ResponseValidationInput{
				RequestValidationInput: &openapi3filter.RequestValidationInput{
					Request: req, PathParams: params, Route: route,
				},
				Status: rec.Code,
				Header: rec.Header(),
				Body:   io.NopCloser(rec.Body),
			})
			if err != nil {
				t.Errorf("status %d does not match the spec: %v", rec.Code, err)
			}
		})
	}
}
```

`kin-openapi` loads the spec, checks the spec itself is valid, then for each request finds the operation it belongs to, and checks the response the app gave against that operation's schemas. The 404 and the bad `limit` are in the list on purpose: errors are part of the contract too.

`newTestApp` builds the app with in-memory stores, the same way `run` builds it with Postgres. Write it in the test file, using `menu.NewMemoryStore` from lesson 8's practice with two or three dishes in it. Lesson 16 makes a proper helper of it, and adds this test to the rest.

Run it:

```bash
make test
```

Now break something on purpose: in v2's `Present`, leave out `Price`. The code still compiles. The test fails, saying `price` is missing its required `amount`. Put it back.

## The Go in this lesson
<!-- bite: c88c6dc6-35fa-4b38-845b-1efa544c9047 -->

1. **`go get -tool ...`** and **`go tool oapi-codegen`**: Since Go 1.24, a module can list the tools it needs in `go.mod`, at exact versions, and run them with `go tool`. No global installs.
2. **`//go:generate go tool oapi-codegen ...`**: A directive that `go generate ./...` runs, from the file's own folder. `go build` ignores it.
3. **Generated files and `DO NOT EDIT`**: Go tools recognise a comment of the form `// Code generated ... DO NOT EDIT.` and treat the file as generated (linters skip it, editors warn you). Never edit one; change the input and regenerate.
4. **`type MoneyCurrency string`** with **`const NGN MoneyCurrency = "NGN"`**: An enum, the Go way: a named string type and its allowed values as constants.
5. **Optional fields as pointers**: `Description *string` in generated code. `out.Description = &d.Description` points it at the domain value's description.
6. **`func deref[T any](p *T) T`**: A generic helper. `var zero T` makes the zero value of whatever type `T` is, which is the only way to write "zero" for a type you don't know.
7. **Package-level `[]byte` with a raw string**: `var docsPage = []byte(`...`)` holds the HTML. The backticks mean the quotes inside don't need escaping.
8. **`fs.ReadFile(openapi.FS, name)`**: Reads one embedded file, exactly like reading from disk.
9. **`httptest.NewRequest`** and **`httptest.NewRecorder()`**: Build a request without a network, and a `ResponseWriter` that records what the handler wrote, so a test can call `handler.ServeHTTP(rec, req)` and inspect `rec.Code`, `rec.Header()` and `rec.Body`.
10. **`io.NopCloser(rec.Body)`**: Wraps a reader so it also has a `Close` method that does nothing, because the validator wants an `io.ReadCloser`.
11. **`req.URL.RequestURI()`**: The path and query of a URL, like `/v2/menu?limit=2`, used here as a readable test name.

## Your project so far
<!-- bite: b40d5875-eee2-47fa-a60d-33631da5250f -->

```text
mama-put/
├── Makefile                      ← generate target added
├── go.mod                        ← tool line for oapi-codegen; kin-openapi required
├── openapi/
│   ├── openapi.go                ← NEW: //go:embed *.yaml into FS
│   ├── v2.yaml                   ← NEW: the v2 spec: the source of truth for v2's shapes
│   └── v1.yaml                   ← NEW (practice): v1, every operation marked deprecated
├── migrations/
├── cmd/
└── internal/
    ├── apiv2/
    │   ├── generate.go           ← NEW: the //go:generate line
    │   ├── oapi-codegen.yaml     ← NEW: generate models only
    │   └── models.gen.go         ← NEW, generated: Dish, NewDish, Money, Problem, ... (never edit)
    ├── app/
    │   ├── app.go                ← serves /v1/openapi.yaml, /v2/openapi.yaml and /docs
    │   └── contract_test.go      ← NEW: real responses checked against the spec
    ├── menu/
    │   ├── versions.go           ← V2 uses apiv2.Dish and apiv2.NewDish; deref
    │   └── ...
    ├── money/
    │   └── money.go              ← Kobo stays; Amount is gone (apiv2.Money replaced it)
    └── ...
```

## Common mistakes
<!-- bite: 25e8be4f-c084-4df7-bf90-4a198ed6b2bf -->

1. **Editing generated code.** The next `go generate` erases it. Change the spec.
2. **Not committing generated code.** Then the project doesn't build without the generator, and reviews can't see how a spec change affected the code.
3. **A spec that only lists the happy path.** Clients need the errors too. Every operation lists its problem responses.
4. **Forgetting `required`.** Every field left out of `required` is a field the client must treat as optional. If it's always there, say so.
5. **A different generator version on each laptop.** Use `go get -tool`, so everyone runs the version in `go.mod`.
6. **Hand-written docs comments.** They drift the first week. Generate from the spec, or the spec from something the compiler checks, never from comments.
7. **Trusting the compiler alone.** A missing required field still compiles; it's the zero value. The contract test is what catches it.
8. **An unpinned CDN script on the docs page.** A new release can change or break the page. Pin the exact version.

## Check your understanding
<!-- bite: 477322d2-de48-4d41-80e8-874e532b5c63 -->

1. Why does Go lean towards spec-first, when the Express subject generates its spec from code?
2. In `apiv2.Dish`, why is `Description` a `*string` but `Name` a `string`?
3. Someone renames `portionsLeft` to `portions` in `v2.yaml`, runs `go generate`, and commits. What happens next, and is it good news or bad news?
4. A presenter forgets to set `CreatedAt`. Does the code compile? What sends the client, and what catches it?

<details>
<summary>Answers, after your attempt</summary>

1. Because Go has no rich schemas that exist while the program runs, the way zod schemas do. Go's code-first tools read comments (which drift) or reflect on structs (which can't see `validate` limits). Generating types from a spec gives the compiler something to check instead.
2. `name` is in the schema's `required` list, so oapi-codegen makes it a plain value. `description` isn't, so it's optional, and optional fields become pointers, so "not there" (`nil`) can be told from "empty" (`""`).
3. The generated field is renamed to `Portions`, so the code that sets `PortionsLeft` stops compiling. That's good news about the code (it can't silently disagree with the spec), and it's a signal about the API: renaming a field in v2 is a **breaking change**. The compile error is the moment to ask whether that should be v3.
4. It compiles: the field is a `time.Time`, filled with its zero value. The client gets `"createdAt": "0001-01-01T00:00:00Z"`, a wrong but valid-looking date. The contract test won't catch that one either, since it's a valid date-time. A test that checks values, not just shapes, does (lesson 16). Shapes are what contract tests guarantee; correct values need ordinary tests.

</details>

## Practice
<!-- bite: 27bfe0a3-d2cb-4648-b070-2a61eb0f8715 -->

1. Add `PATCH /v2/menu/{id}` to the spec, with a `DishChanges` schema where no field is required. Regenerate, and make `readChangesV2` use the generated type. Add a PATCH request to the contract test.
2. Write `openapi/v1.yaml` for v1's menu, with `priceNaira`, and mark every operation `deprecated: true`. Swagger UI greys them out. v1 is frozen, so you don't need to generate types from it: v1's hand-written wire types already exist, and they'll never change. Add a contract test for v1 too.
3. Add the orders routes to `v2.yaml`: `POST /v2/orders`, `GET /v2/orders/{id}`, and the kitchen's `GET /v2/orders` with its cursor in `meta`.
4. Run the linter (`npx @redocly/cli lint openapi/v2.yaml`) and fix every warning it gives.

**Done when** `make generate` changes nothing, `make test` passes including both contract tests, and `/docs` shows both versions with v1 greyed out.

## Before moving on
<!-- bite: a0df8466-1742-44a2-9fdc-b4f6c2760636 -->

Mama Put API now has a spec for each version: v2's wire types are generated from it, both are served with interactive docs, and a test checks the real responses against them. The phone team can generate a client, and the docs can't quietly drift from the code.

Look at the docs page, though, and something stands out. The only lock on anything is one shared staff key, pasted into a box. Every cook uses the same one. When one leaves, the key must change for everyone. And customers have no identity at all: anyone can see any order by guessing its number. Mama Put needs real accounts: customers and staff who sign up, log in, and are recognised on every request. That's authentication, and it's the next lesson.

## Related
<!-- bite: 987260f0-49e4-41e0-a017-36bb9b5c2bc3 -->

- [[backend/frameworks/net-http/04-who-can-do-what/024-authentication-1|Next: Authentication]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — what the spec describes
- [[backend/frameworks/express/03-designing-the-api-properly/022-api-docs-1|The same lesson in Express]] — code-first, from zod schemas

## About this lesson
<!-- bite: 9bb945b8-0737-4ebc-8a59-c89cb41f5db9 -->

**Level:** Intermediate. Lesson 11 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later (`go get -tool` needs 1.24), oapi-codegen v2, kin-openapi and OpenAPI 3.0.

Split from the old lesson *API Docs with OpenAPI* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/net-http/03-designing-the-api-properly/022-api-docs-1|API Docs with OpenAPI 1: Schemas That Describe Themselves]].
