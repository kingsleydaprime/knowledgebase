---
id: 33c7da30-2119-4254-86c2-7b242e9180b7
---

# Errors and Structured Responses 2: One Error Handler

In part 1 every error became an `*apperr.Error` with a kind, a code and a message, but nothing sends them yet. So how do we turn every error, from every handler, into one response shape in one place, and give each request a number you can find in your logs?

## Before you start
<!-- bite: 92074297-cb18-42ff-aa53-6b493afc0eed -->

You should have `internal/apperr` and the features' sentinels rewritten as `*apperr.Error` from [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]].

After this lesson you will be able to:

1. Give every request an ID that's in the response, the error and the log.
2. Turn every error into a problem-details response in one function, without leaking what the client shouldn't see.
3. Write handlers that return errors instead of writing them.
4. Wrap every success in the same `{ "data": ... }` envelope.
5. Make the mux's own 404 and 405 answers use the same shape.

## What one error handler means
<!-- bite: a7e84180-7685-4201-bab4-ec12339bbffb -->

**One error handler means a single function decides how every error looks on the wire: which status, which body, what gets logged and what stays secret.** Handlers just return their errors to it.

This is part 2 of 2. We give each request an ID first, because every error will carry it, then write `WriteError`, then change every handler to return its errors.

## Where we stopped
<!-- bite: 69670460-9979-4067-b3d0-e23354c6af37 -->

The errors speak in business words now, but the answers still come in four shapes: bare JSON for success, `{"error", "fields"}` for bad input, plain text from `http.Error`, and the mux's own `404 page not found`. And when a customer rings to say "the app said something went wrong", there's nothing to search the logs for.

## Step 3: request IDs
<!-- bite: f76b6e1d-99fe-498d-b904-596a080cc4e7 -->

Before the error responses, every request needs an ID, because every error response will include it.

The ID has to reach code deep inside the request (the error writer, the logger), without passing it as an argument through every function. That's what `context.Context` is for. Every request has one, `r.Context()`, and you can make a new context that carries one extra value. Make `internal/httpx/requestid.go`:

```go
package httpx

import (
	"context"
	"crypto/rand"
	"net/http"
	"regexp"
)

type ctxKey int

const requestIDKey ctxKey = 0

var safeID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

func RequestID(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		id := r.Header.Get("X-Request-ID")
		if !safeID.MatchString(id) {
			id = rand.Text()
		}
		w.Header().Set("X-Request-ID", id)
		ctx := context.WithValue(r.Context(), requestIDKey, id)
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

func RequestIDFrom(ctx context.Context) string {
	id, _ := ctx.Value(requestIDKey).(string)
	return id
}
```

What each part does:

1. **It keeps an ID the caller sent, if it's safe.** When the phone app or another service already has an ID for this request, using it means one ID follows the request across every system ([[backend/frameworks/net-http/08-production/074-observability-1|Observability 1]] builds on this). "Safe" means short and plain: a client could otherwise send a 10 MB header, or text with newlines that forges extra lines in your logs.
2. **Otherwise it makes one.** `crypto/rand.Text()` gives 26 random characters, like `GQ7XKZ5V2M4NA6PBRWH3JCTYDE`. Random enough that two requests never share one.
3. **It sends it back** in the `X-Request-ID` response header, so the client can show it or log it.
4. **It puts it in the context**, under a key whose type is `ctxKey`, which is unexported. No other package can make a key of that type, so no other package can accidentally overwrite or read our value except through `RequestIDFrom`. Always use your own unexported key type for context values.

`r.WithContext(ctx)` makes a copy of the request with the new context, and that's what goes down the chain.

## A logger that knows the request ID
<!-- bite: 89d9979c-aec5-47fa-ad40-caa457726b76 -->

Now the logger. It'd be useful if every log line written during a request already included the request ID, without each caller adding it. Change `LogRequests` in `middleware.go` so it builds a logger for this request and puts it in the context too:

```go
const loggerKey ctxKey = 1

func LoggerFrom(ctx context.Context) *slog.Logger {
	if l, ok := ctx.Value(loggerKey).(*slog.Logger); ok {
		return l
	}
	return slog.Default()
}

func LogRequests(logger *slog.Logger) func(http.Handler) http.Handler {
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			start := time.Now()
			reqLogger := logger.With("requestId", RequestIDFrom(r.Context()))
			ctx := context.WithValue(r.Context(), loggerKey, reqLogger)
			rec := &statusRecorder{ResponseWriter: w, status: http.StatusOK}

			next.ServeHTTP(rec, r.WithContext(ctx))

			reqLogger.Info("request",
				"method", r.Method,
				"path", r.URL.Path,
				"status", rec.status,
				"duration", time.Since(start),
			)
		})
	}
}
```

`logger.With("requestId", ...)` makes a new logger that adds that field to every line it writes. Anything during the request that calls `httpx.LoggerFrom(r.Context())` gets it. `RequestID` must run **before** `LogRequests`, so the ID is there when the logger is made; we'll fix the order in the chain in step 6.

Change `RecoverPanic` too: it no longer needs its own logger, because it can use `LoggerFrom(r.Context())`. You'll rewrite its body in step 5.

## Step 4: the problem-details response
<!-- bite: be368d22-8db5-4040-813e-a7d65049035a -->

Here's the shape every error will have. A missing dish:

```http
HTTP/1.1 404 Not Found
Content-Type: application/problem+json
X-Request-ID: GQ7XKZ5V2M4NA6PBRWH3JCTYDE

{
  "type": "https://mamaput.example/problems/dish-not-found",
  "title": "Dish not found",
  "status": 404,
  "detail": "That dish isn't on the menu.",
  "code": "dish-not-found",
  "requestId": "GQ7XKZ5V2M4NA6PBRWH3JCTYDE"
}
```

The first four fields come from the standard, RFC 9457. `type` is a URL naming this kind of problem (it can point at a page explaining it, though it doesn't have to), `title` is a short summary that's the same every time, `status` repeats the HTTP status, and `detail` explains this case. We add `code`, the short form for programs, `requestId`, and for bad input, `errors`, the list of fields.

## `WriteError`, the one place
<!-- bite: 237bed5a-2288-4b4e-b84f-5c6994079cc6 -->

Using a standard shape means client developers, and the tools they use, may already know how to read it. Make `internal/httpx/errors.go`:

```go
package httpx

import (
	"encoding/json"
	"errors"
	"net/http"

	"mamaput/internal/apperr"
)

const problemsBase = "https://mamaput.example/problems/"

type problem struct {
	Type      string              `json:"type"`
	Title     string              `json:"title"`
	Status    int                 `json:"status"`
	Detail    string              `json:"detail"`
	Code      string              `json:"code"`
	RequestID string              `json:"requestId"`
	Errors    []apperr.FieldError `json:"errors,omitempty"`
}

var statusFor = map[apperr.Kind]int{
	apperr.Internal:        http.StatusInternalServerError,
	apperr.Invalid:         http.StatusBadRequest,
	apperr.Unauthenticated: http.StatusUnauthorized,
	apperr.Forbidden:       http.StatusForbidden,
	apperr.NotFound:        http.StatusNotFound,
	apperr.Conflict:        http.StatusConflict,
	apperr.RuleBroken:      http.StatusUnprocessableEntity,
	apperr.TooManyRequests: http.StatusTooManyRequests,
}

// WriteError is the one place an error becomes an HTTP response.
func WriteError(w http.ResponseWriter, r *http.Request, err error) {
	var appErr *apperr.Error
	if !errors.As(err, &appErr) || appErr.Kind == apperr.Internal {
		LoggerFrom(r.Context()).Error("unexpected error", "error", err)
		appErr = apperr.New(apperr.Internal, "internal", "Something went wrong on our side. Quote the request ID if you contact us.")
	} else if appErr.Err != nil {
		LoggerFrom(r.Context()).Warn("request failed", "code", appErr.Code, "error", err)
	}

	status := statusFor[appErr.Kind]
	body, _ := json.Marshal(problem{
		Type:      problemsBase + appErr.Code,
		Title:     appErr.Title(),
		Status:    status,
		Detail:    appErr.Message,
		Code:      appErr.Code,
		RequestID: RequestIDFrom(r.Context()),
		Errors:    appErr.Fields,
	})

	w.Header().Set("Content-Type", "application/problem+json")
	w.WriteHeader(status)
	w.Write(body)
}
```

Read the first `if` carefully, because it's the most important security line in the lesson. If the error is **not** an `*apperr.Error` (a database error, a nil map, anything nobody planned for), or it's one marked `Internal`, the client gets a generic message and nothing else. The real error, with everything in it, goes to the log, under the request ID. An error message from a database can contain table names, column names, even customer data. It must never reach the client.

When it **is** an `*apperr.Error`, the client gets its kind, code and message, all written on purpose for them to see. If it was caused by something (`appErr.Err`), that cause is logged as a warning, and still never sent.

![WriteError's decision: if errors.As finds no *apperr.Error, or its kind is Internal, the full error is logged at Error level with the request ID and the client gets only a generic 500 with code internal; otherwise statusFor turns the kind into a status (NotFound 404, Invalid 400, Conflict 409, RuleBroken 422), a cause inside it is logged as a warning, and the client gets an application/problem+json body with type, title, status, detail, code and requestId](../../../images/nh-write-error.svg)

## Step 5: handlers that return errors
<!-- bite: 01526845-e41a-46c3-aaf5-ae6d35686f96 -->

Now the part that tidies every handler. Add to `internal/httpx/errors.go`:

```go
// HandlerFunc is a handler that returns an error instead of writing it.
type HandlerFunc func(w http.ResponseWriter, r *http.Request) error

func (f HandlerFunc) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if err := f(w, r); err != nil {
		WriteError(w, r, err)
	}
}
```

It's the same trick as `http.HandlerFunc` from [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]: a function type with a `ServeHTTP` method, so it **is** an `http.Handler`. The difference is the function returns an `error`, and `ServeHTTP` sends any error it returns to `WriteError`. The mux, the middleware and everything else just see a normal handler.

And the success side. Replace `WriteJSON` in `json.go` with:

```go
type envelope struct {
	Data any `json:"data"`
	Meta any `json:"meta,omitempty"`
}

func WriteData(w http.ResponseWriter, status int, data any) error {
	body, err := json.Marshal(envelope{Data: data})
	if err != nil {
		return fmt.Errorf("encode response: %w", err)
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	w.Write(body)
	return nil
}
```

Notice it encodes into memory first (`json.Marshal`), **then** writes. The `json.NewEncoder(w).Encode` from [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]] wrote straight down the pipe, so if encoding failed halfway, a 200 and half a body had already gone. Now an encoding failure is an error returned before anything is sent, and it becomes a proper 500.

Change `Decode` and `PathID` in `json.go` to return `apperr` errors: `apperr.New(apperr.Invalid, "bad-json", describeJSONError(err))` for decoding, `apperr.InvalidFields(fields)` for the validator, and `apperr.New(apperr.Invalid, "bad-id", name+" must be a positive whole number.")` for IDs. Then delete `InputError`, `WriteInputError` and both packages' `writeError` functions. You won't need them again.

## Every handler, the same pattern
<!-- bite: 5855f395-6eea-41d4-a08e-250f2e246b0c -->

Here's the menu handler file now, `internal/menu/handlers.go`:

```go
func (h *Handler) Register(mux *http.ServeMux, staff func(http.Handler) http.Handler) {
	mux.Handle("GET /menu", httpx.HandlerFunc(h.list))
	mux.Handle("GET /menu/specials", httpx.HandlerFunc(h.specials))
	mux.Handle("GET /menu/{id}", httpx.HandlerFunc(h.get))
	mux.Handle("POST /menu", staff(httpx.HandlerFunc(h.add)))
	mux.Handle("PATCH /menu/{id}", staff(httpx.HandlerFunc(h.change)))
	mux.Handle("DELETE /menu/{id}", staff(httpx.HandlerFunc(h.remove)))
}

func (h *Handler) list(w http.ResponseWriter, r *http.Request) error {
	onlyAvailable, err := httpx.QueryBool(r, "available")
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, h.svc.List(onlyAvailable))
}

func (h *Handler) specials(w http.ResponseWriter, r *http.Request) error {
	return httpx.WriteData(w, http.StatusOK, h.svc.Specials())
}

func (h *Handler) get(w http.ResponseWriter, r *http.Request) error {
	id, err := httpx.PathID(r, "id")
	if err != nil {
		return err
	}
	dish, err := h.svc.Get(id)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, dish)
}

func (h *Handler) add(w http.ResponseWriter, r *http.Request) error {
	in, err := httpx.Decode[NewDish](w, r)
	if err != nil {
		return err
	}
	dish, err := h.svc.Add(in)
	if err != nil {
		return err
	}
	w.Header().Set("Location", "/menu/"+dish.ID)
	return httpx.WriteData(w, http.StatusCreated, dish)
}

func (h *Handler) change(w http.ResponseWriter, r *http.Request) error {
	id, err := httpx.PathID(r, "id")
	if err != nil {
		return err
	}
	in, err := httpx.Decode[DishChanges](w, r)
	if err != nil {
		return err
	}
	dish, err := h.svc.Change(id, in)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, dish)
}

func (h *Handler) remove(w http.ResponseWriter, r *http.Request) error {
	id, err := httpx.PathID(r, "id")
	if err != nil {
		return err
	}
	if err := h.svc.Remove(id); err != nil {
		return err
	}
	w.WriteHeader(http.StatusNoContent)
	return nil
}
```

Every handler is now the same pattern: get something or `return err`, call the service or `return err`, write the answer. No status picking for errors, no `writeError`, no forgotten `return` after writing an error (the bug from [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]]), because returning **is** how you report the error. That's about a third of the lines gone.

A `DELETE` returns 204 with no body, so it doesn't use the envelope. "Every success is `{ data }`" really means every success that has a body.

The orders handlers change the same way. Write them yourself; the pattern is identical.

## Middleware answers in the same shape
<!-- bite: 66f5d66c-8c0a-4213-87e0-361fa0fecb8c -->

`KitchenOnly` should use the same shape. Change its failure branch to:

```go
WriteError(w, r, apperr.New(apperr.Unauthenticated, "staff-key-required", "Kitchen staff only. Send your staff key in X-Staff-Key."))
return
```

And `RecoverPanic`'s deferred function, after the `http.ErrAbortHandler` check, becomes:

```go
LoggerFrom(r.Context()).Error("panic", "error", err, "stack", string(debug.Stack()))
w.Header().Set("Connection", "close")
WriteError(w, r, apperr.New(apperr.Internal, "internal", "Something went wrong on our side."))
```

Passing an `Internal` error means `WriteError` sends the generic message. The panic itself is already logged, with its stack.

## Step 6: the mux's own 404 and 405
<!-- bite: 16dd821f-7114-49e1-927a-0560b09fec2b -->

One shape left to fix. For an unknown path, the mux writes `404 page not found` as plain text, and for a wrong method, `Method Not Allowed`. The standard mux has no setting to change those. (There's a long-running proposal to add one.) So we catch them on the way out: a small wrapper that notices the mux starting a plain-text 404 or 405, and writes a problem instead.

Add to `internal/httpx/errors.go`:

```go
// MuxProblems turns the mux's own plain-text 404 and 405 answers into problems.
func MuxProblems(mux *http.ServeMux) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if _, pattern := mux.Handler(r); pattern != "" {
			mux.ServeHTTP(w, r) // a route matched: nothing to fix
			return
		}
		mux.ServeHTTP(&muxErrorCatcher{ResponseWriter: w, r: r}, r)
	})
}

type muxErrorCatcher struct {
	http.ResponseWriter
	r       *http.Request
	replied bool
}

func (c *muxErrorCatcher) WriteHeader(status int) {
	switch status {
	case http.StatusNotFound:
		WriteError(c.ResponseWriter, c.r, apperr.New(apperr.NotFound, "route-not-found", "There's nothing at this address."))
	case http.StatusMethodNotAllowed:
		c.ResponseWriter.Header().Del("Content-Type")
		c.writeProblem405()
	default:
		c.ResponseWriter.WriteHeader(status)
		return
	}
	c.replied = true
}

func (c *muxErrorCatcher) Write(b []byte) (int, error) {
	if c.replied {
		return len(b), nil // throw away the mux's plain text
	}
	return c.ResponseWriter.Write(b)
}

func (c *muxErrorCatcher) writeProblem405() {
	body, _ := json.Marshal(problem{
		Type: problemsBase + "method-not-allowed", Title: "Method not allowed",
		Status: http.StatusMethodNotAllowed, Code: "method-not-allowed",
		Detail:    "This address doesn't accept " + c.r.Method + ". See the Allow header.",
		RequestID: RequestIDFrom(c.r.Context()),
	})
	c.ResponseWriter.Header().Set("Content-Type", "application/problem+json")
	c.ResponseWriter.WriteHeader(http.StatusMethodNotAllowed)
	c.ResponseWriter.Write(body)
}
```

`mux.Handler(r)` asks the mux "which pattern would you use for this request?" without running anything. If a pattern matches, the request goes straight through, untouched. Only when no pattern matches (which is exactly when the mux will write its own 404 or 405) do we wrap the writer. The `Allow` header the mux sets for a 405 is kept, so clients still learn which methods work.

It's more code than one would like for something so small. It's also written once, tested once (that's in the practice), and every app on `net/http` that wants consistent errors has a version of it.

## The chain, in order
<!-- bite: 21207ab0-3d6e-4c8c-95ad-748e849dd54e -->

Now the chain in `internal/app/app.go`:

```go
return httpx.Chain(httpx.MuxProblems(mux),
	httpx.RequestID,
	httpx.LogRequests(d.Logger),
	httpx.RecoverPanic,
)
```

`RequestID` is outermost, so the ID exists before the logger is made. `LogRequests` next, so it sees everything. `RecoverPanic` inside it, protecting the rest. `RecoverPanic` no longer takes a logger, so it's passed as it is, without brackets.

![The chain after this lesson, for GET /menu/99 with X-Request-ID from-the-app-123: RequestID keeps the safe ID and puts it in the context, LogRequests makes a logger carrying it, RecoverPanic turns a panic into a 500 problem, MuxProblems turns the mux's own 404 and 405 into problems, the handler returns ErrDishNotFound, and WriteError sends a 404 whose requestId is from-the-app-123](../../../images/nh-request-id-chain.svg)

## Trying it
<!-- bite: 31b1d9d8-35ab-4caf-b1c1-375fd51757f9 -->

```bash
STAFF_KEY=mama-secret go run -race ./cmd/api
```

```bash
curl -s localhost:8080/menu/2
# {"data":{"id":"2","name":"Beans and plantain","priceNaira":1200,"available":true,"special":false}}

curl -si localhost:8080/menu/99
# HTTP/1.1 404 Not Found
# Content-Type: application/problem+json
# X-Request-Id: 7ZK3...
# {"type":"https://mamaput.example/problems/dish-not-found","title":"Dish not found","status":404,
#  "detail":"That dish isn't on the menu.","code":"dish-not-found","requestId":"7ZK3..."}

curl -s localhost:8080/suya
# {"type":".../problems/route-not-found","title":"Route not found","status":404,...}

curl -si -X PUT localhost:8080/menu
# HTTP/1.1 405 Method Not Allowed
# Allow: GET, HEAD, POST
# {"type":".../problems/method-not-allowed",...}

curl -s -H "X-Request-ID: from-the-app-123" localhost:8080/menu/abc
# {"type":".../problems/bad-id",...,"requestId":"from-the-app-123"}
```

And in the server's log, each line has its `requestId`, matching what the client saw. Ask the customer for their number, `grep` the log for it, and you have the whole story.

## The Go in this lesson
<!-- bite: fe28a062-a1d0-42ed-811c-454c8d20a5d7 -->

1. **`type ctxKey int` and `const requestIDKey ctxKey = 0`**: A private type for context keys. Two values are only equal if their types are too, so no other package's key can ever clash with ours.
2. **`context.WithValue(r.Context(), key, value)`** and **`r.WithContext(ctx)`**: The first returns a new context with one extra value; contexts never change, you only make new ones. The second returns a copy of the request using it.
3. **`id, _ := ctx.Value(requestIDKey).(string)`**: `ctx.Value` returns `any`. The `.(string)` is a **type assertion**: "I expect this to be a string". With two results, it never panics: if it isn't a string (or the value is missing), `id` is `""`.
4. **`regexp.MustCompile(...)`**: Compiles a regular expression. `Must` means it panics if the pattern is broken, which is fine at start-up for a pattern written in the code.
5. **`rand.Text()`**: From `crypto/rand` (new in Go 1.24). Returns a random string, safe to use for IDs and even secrets.
6. **`logger.With("requestId", id)`**: Returns a new `*slog.Logger` that adds those fields to every line. The original logger is unchanged.

## The Go in this lesson, continued
<!-- bite: fee03af3-6518-43b2-8cab-cc272ce099c1 -->

The rest of the Go this lesson used.

7. **`map[apperr.Kind]int{ ... }`**: A map from kinds to status codes. A kind missing from the map would give 0, which is why `Internal` is the zero value and always listed.
8. **`json.Marshal(v)`**: Encodes `v` into a `[]byte` in memory, returning an error if it can't, without writing anything anywhere.
9. **`type HandlerFunc func(w, r) error` with a `ServeHTTP` method**: A function type that satisfies `http.Handler`. The same idea as the standard `http.HandlerFunc`, with one extra return value.
10. **`if _, pattern := mux.Handler(r); pattern != ""`**: `mux.Handler` returns the handler and the pattern it would use. An empty pattern means no route matched.
11. **`httpx.RecoverPanic` with no brackets**: Passing the function itself as a value, because it already has the shape `func(http.Handler) http.Handler`. `LogRequests(d.Logger)` has brackets because it's a function that *makes* a middleware.

## Your project so far
<!-- bite: 9fa5ae2b-6427-4cd6-bbc7-2d13b579840e -->

```text
mama-put/
├── .gitignore
├── go.mod
├── go.sum
├── cmd/
│   └── api/
│       └── main.go
└── internal/
    ├── apperr/
    │   └── apperr.go            ← NEW: Kind, Error (Code, Message, Fields, Err), New, InvalidFields, Title
    ├── app/
    │   └── app.go               ← chain: RequestID, LogRequests, RecoverPanic, MuxProblems(mux)
    ├── httpx/
    │   ├── errors.go            ← NEW: problem, statusFor, WriteError, HandlerFunc, MuxProblems
    │   ├── json.go              ← WriteData (the envelope), Decode[T], PathID, QueryBool → apperr errors
    │   ├── middleware.go        ← LogRequests puts a request logger in the context; LoggerFrom
    │   └── requestid.go         ← NEW: RequestID middleware, RequestIDFrom
    ├── menu/
    │   ├── menu.go              ← sentinels are now *apperr.Error
    │   ├── store.go
    │   ├── service.go
    │   ├── service_test.go
    │   └── handlers.go          ← every handler returns an error; no writeError
    └── orders/
        ├── orders.go            ← sentinels are now *apperr.Error
        ├── store.go
        ├── service.go
        ├── service_test.go      ← unchanged, still passes
        └── handlers.go          ← the same pattern
```

## Common mistakes
<!-- bite: 1f15afcd-4fe2-493d-99d5-d810f50d6af9 -->

1. **Sending `err.Error()` for unexpected errors.** Database and library errors can hold table names, file paths, even data. Unknown errors get the generic message; the real one goes to the log.
2. **Status codes in services.** Services return kinds. Only `WriteError` knows numbers.
3. **Clients reading `detail`.** Messages change. Programs check `code`.
4. **`%v` instead of `%w`.** The chain breaks, and `errors.Is` stops finding your sentinel.
5. **A plain `string` as a context key.** Another package using `"requestId"` would clash. Use your own unexported key type.
6. **Trusting the incoming `X-Request-ID` blindly.** Limit its length and characters, or it becomes a way to forge log lines.
7. **Writing the body with an encoder straight onto `w`.** An encoding failure halfway leaves a 200 and broken JSON. Marshal first, then write.
8. **Mixing shapes.** One route returning a bare array breaks every client expecting `{ "data" }`.

## Check your understanding
<!-- bite: 0a11e6a6-f3c9-4aec-be93-4318752d3370 -->

Try each one before you open the answer.

1. <!-- q: mcq id="af029c87" -->
   `orders.Service.Place` returns `fmt.Errorf("place order: %w", menu.ErrDishNotFound)`, and `ErrDishNotFound` is an `*apperr.Error` of kind `NotFound` with code `dish-not-found`. What does the client get?

   - [x] 404 with `code: "dish-not-found"`, because `errors.As` finds the `*apperr.Error` inside the wrap
   - [ ] 500, because the outer error isn't an `*apperr.Error`
   - [ ] 404 with `code: "internal"`
   - [ ] 422, because placing the order failed

   <details><summary>Answer</summary>

   `errors.As(err, &appErr)` walks the chain: the outer error from `fmt.Errorf` wraps `menu.ErrDishNotFound`. `statusFor` turns `NotFound` into 404, and the body carries its own code and message.

   </details>

2. <!-- q: open id="e1c9ae24" -->
   The menu now lives in a database. The database goes down, and `menu.Service.List` returns a plain connection error. What does the client see, and what do you see in the log?

   <details><summary>Answer</summary>

   The client sees a 500 problem with the generic "Something went wrong on our side" message and a request ID. You see a log line `unexpected error` with the full connection error and the same request ID, because the error wasn't an `*apperr.Error`.

   </details>

3. <!-- q: mcq id="cb3d9a48" -->
   A handler written as an `httpx.HandlerFunc` returns `nil` without writing anything. What does the client get?

   - [x] An empty 200, because the server sends 200 for a handler that returns without writing
   - [ ] A 500, because `WriteError` is called with `nil`
   - [ ] A 204 No Content
   - [ ] Nothing; the connection hangs

   <details><summary>Answer</summary>

   `ServeHTTP` only calls `WriteError` when the error isn't `nil`. With nothing written, the server finishes the response as a 200 with no body. It's a bug in the handler, and a test for every route ([[backend/frameworks/net-http/04-who-can-do-what/033-testing-1|Testing 1]]) catches it.

   </details>

4. <!-- q: mcq id="ad6fdd03" -->
   `RequestID` keeps an incoming ID only if it matches `^[A-Za-z0-9_-]{1,64}$`. A client sends `X-Request-ID` with 5,000 letters, then another request with `X-Request-ID: order 12 level=ERROR`. What happens to each?

   - [x] Both are replaced with a fresh `rand.Text()` ID: the first is over 64 characters, the second has spaces and `=`
   - [ ] Both are kept, because they're only letters and numbers
   - [ ] Both get 400 Bad Request
   - [ ] The first is cut to 64 characters; the second is kept

   <details><summary>Answer</summary>

   Only short IDs of letters, digits, `_` and `-` are kept. Anything else is replaced, so a client can't stuff a huge value into every log line or write text that looks like extra log fields.

   </details>

5. <!-- q: gap id="d1cdb9da" answers="RequestID" -->
   In the chain `httpx.Chain(httpx.MuxProblems(mux), httpx.RequestID, httpx.LogRequests(d.Logger), httpx.RecoverPanic)`, the outermost middleware, the one that runs first, is ___.

   <details><summary>Answer</summary>

   `RequestID`. `Chain` wraps from the last to the first, so the first one listed is outermost. It has to be: the ID must exist before `LogRequests` builds a logger that carries it.

   </details>

## Practice
<!-- bite: 03e2748f-33ac-435c-b611-2b8e3d66cd52 -->

1. Make `PATCH /orders/{id}/status` return the order with `{ "data" }`, and a 409 problem with `code: "bad-status-change"` when it would go backwards. Check both with `curl -i`.
2. Make `orders.Service.Place` wrap every error it passes up with `fmt.Errorf("place order: %w", err)`. Run `go test ./...`. Do the tests from [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] still pass? Why?
3. Write `internal/httpx/errors_test.go`. Build an `http.ServeMux` with one route, wrap it in `MuxProblems`, and use `httptest` to check: an unknown path gives a 404 problem, a wrong method gives a 405 problem with an `Allow` header, and the real route is untouched.

**Done when** every response from Mama Put API is either `{ "data": ... }`, a 204 with no body, or a problem with `application/problem+json`, every one has an `X-Request-ID` header, and the tests from [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] still pass.

## Before moving on
<!-- bite: fd4d20e9-489e-4320-a5bb-83279e06d7f3 -->

Every answer now has one of two shapes: data in an envelope, or a problem with a kind, a code, a message and a request ID. Handlers return errors, and one function turns them into responses, never leaking what the client shouldn't see. Every log line during a request carries its ID.

But stop the server and start it again. Mama's moi moi is gone. Every order is gone. Everything lives in memory, so every restart, every deploy, every crash wipes the shop. And two copies of the server behind a load balancer would each have their own menu. Mama Put API needs a real database.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]]. Postgres in a container, the settings kept out of the code, and the tables written as migrations.

## Related
<!-- bite: bb42693a-9ef8-4787-84fa-d7fcca71d0e4 -->

- [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Previous: Errors and Structured Responses 1]]
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea across languages
- [[languages/02-go/08-context|Context]] — what else a context carries
- [[backend/frameworks/express/02-the-core-backend/010-errors-2|The same lesson in Express]] — a thrown `AppError` and an error-handling middleware

## About this lesson
<!-- bite: 35fbb1c4-6742-4de0-b7f4-9c508c6419b9 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, pictures, quiz) without running the code again.
- **Level:** Intermediate. Lesson 10, part 2 of 2 on errors and structured responses, in [[backend/frameworks/net-http/index|net/http]]. Covers request IDs in the context, a per-request logger, problem details (RFC 9457) from one `WriteError`, handlers that return errors, the `{ data }` envelope and problems for the mux's own 404 and 405. Written for Go 1.24 or later (`crypto/rand.Text` needs 1.24).
- **History:** split from the single "Errors and Structured Responses" lesson on 2026-12-10.
