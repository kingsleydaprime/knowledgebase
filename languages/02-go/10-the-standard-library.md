---
id: f2db631e-c302-49fb-98bf-e7f19d8c973a
---

# The Standard Library

**The standard library is the packages shipped with Go itself — server, JSON, files, time and logs included.**

## Before you start
<!-- bite: bb5ee2ac-5b27-4aa1-b655-896dc0b04ae1 -->

You need the `menu/` program from [[languages/02-go/09-generics|09 — Generics]]: `Map` and `Sum` over the dishes, `Find` returning a wrapped error, and the discounted report under its deadline. You should be able to say what an interface requires of a value, because everything that streams in Go is an `io.Reader` or an `io.Writer`, and what a handler-shaped function receives, because the server half of the menu is built from plain functions over request and response values. → [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]] · [[languages/02-go/08-context|Context]]

After this lesson you will be able to:

1. Compose any `io.Reader` into any `io.Writer` with `io.Copy`, bound untrusted reads with `io.LimitReader`, and fan one stream out with `TeeReader` and `MultiWriter`.
2. Serve the menu over HTTP with a method-aware mux, set headers before the status, close every client response body, and build an HTTP server with explicit timeouts.
3. Marshal and unmarshal menu JSON knowing exactly which fields appear, which are silently ignored, and how strict decoding changes that.
4. Format times from the reference layout, measure elapsed time with `time.Since`, and emit structured JSON logs with `log/slog`.

## What the standard library is
<!-- bite: 7f340d45-7062-449b-ab9a-a137cd6ffe70 -->

The menu programme so far has lived entirely inside its own slices: prices in, discounted lines out, nothing crossing a wire or a file boundary. But what carries a dish to a client, a price to a file, or a log line to a terminal — and who wrote that machinery? In Go the answer shipped with the compiler. The standard library is the shared toolbox every installation carries: the HTTP server and client, the JSON codec, the clock, the file and flag handling, the logging. A Go programme reaches for those packages first, and in most services never reaches past them.

## Think of it like this
<!-- bite: 37fc347d-d328-4bd1-8735-6da9cd84ac55 -->

Think of renting a kitchen that already contains the stove, the knives, the fridge and the serving hatch. You bring your own recipes — the menu logic is yours — but nobody expects you to forge cutlery before cooking lunch. The previous lessons' programmes lived in that kitchen without touching its hatch.

**Where the analogy stops working.** A provided kitchen's equipment has a house manual, and some of it is set to defaults meant for a demo, not a service: the default HTTP client waits forever for a reply, the convenience server listens with no timeouts at all, and a lowercase struct field vanishes from JSON without a word. The tools are included; their safe settings are still the cook's job, and the sections below name the defaults that bite.

## Where we stopped
<!-- bite: 4de0b1ee-1db0-4266-8b85-db5a70e97749 -->

`menu/main.go` holds the [[languages/02-go/09-generics|lesson 09]] program: the error lines, the deadline report, then the generic name map and price sum over the same dishes. `menu-experiments/` holds the thirty-six standalone programmes from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/09-generics|lesson 09]]. This lesson gives the menu a handler that answers dish lookups as JSON — exercised through a test recorder, so nothing listens on a socket — streams the report through `io.Copy`, and adds four experiments: bounded and tee'd reads, JSON field rules, a real loopback server and client, and a combined time, slog and text tour.

## Terms used in this lesson
<!-- bite: 22710e8b-60ef-48c2-b092-2d68d8db9df9 -->

1. **Standard library**: The packages that ship with the Go distribution itself, importable with no download — `io`, `net/http`, `encoding/json`, `time`, `log/slog` and the rest of this lesson.
2. **Package**: A folder of Go files sharing one package name, importable as one unit. A package path such as `net/http` names the folder in the standard library.
3. **`io.Reader` and `io.Writer`**: The two small interfaces everything streams through. A `Reader` fills a byte slice with `Read`; a `Writer` accepts bytes with `Write`. Files, request bodies, buffers and hashes all satisfy both roles.
4. **Handler**: A value with a `ServeHTTP` method taking a response writer and a request. A `http.HandlerFunc` adapts any matching plain function into one, which is what the menu handler uses.
5. **`ServeMux`**: The standard library's request router, matching method-and-path patterns such as `GET /dishes/{name}` to handlers and handing wildcards back through `PathValue`.
## Terms used in this lesson: continued
<!-- bite: f500d9b8-e907-498b-a604-867bc83dc0c3 -->

6. **Middleware**: A function wrapping a handler and returning a handler, adding behaviour before or after the wrapped one runs — logging, recovery, headers. Composition of functions, with no registration step.
7. **Marshal and unmarshal**: Encoding a Go value as JSON bytes (`json.Marshal`) and decoding JSON bytes back into a Go value (`json.Unmarshal` or a decoder). Only exported struct fields take part, in either direction.
8. **Structured logging**: Log lines emitted as data — here, JSON objects through `log/slog` — rather than as one formatted string, so each field can be queried on fields, not grepped in prose.

## Why it matters more here
<!-- bite: 5ef654ac-62ba-4bf1-826a-bb25d72fe6ca -->

In Node you reach for a package. In Go you reach for the standard library first, and usually stop there. `net/http` is a production-grade HTTP server — not a toy you replace with Express. `encoding/json` is the JSON library. `database/sql` is the database layer.

The consequence is a dependency graph you can read. A typical Go service carries a short list of direct dependencies where the Node equivalent carries hundreds, which changes the [[devops/05-ci-cd/13-pipeline-security|supply-chain]] and upgrade story completely.

The trade is that the stdlib is *deliberately* minimal, so some things you'd expect are missing and you write them yourself.

## Seeing the standard library map
<!-- bite: ad179712-bc3e-4583-807b-db5d7c9397a1 -->

Hold the whole tour as one map before the detail: each package below does one job in the menu programme, and the sections that follow take them in the order `io`, then the server, then JSON, then time and logging.

![The standard library map pictured for the menu programme: io covering Reader Writer Copy and LimitReader, net http covering the ServeMux with GET dishes by name and explicit Server timeouts, encoding json covering Marshal Unmarshal and the Encoder with exported fields only, time covering the reference layout RFC3339 and Since, log slog writing structured JSON log lines, and os flag strings strconv and bytes handling environment flags and builder text, all feeding the one menu programme with its report handler and logs](images/go-stdlib-map.svg)

## `io` — the composition layer
<!-- bite: 8d1694ed-6a4c-4e3a-96fb-837b5206aaf0 -->

```go
type Reader interface{ Read(p []byte) (n int, err error) }
type Writer interface{ Write(p []byte) (n int, err error) }
```

Learn these before anything else. A file, a network connection, an HTTP request body, a gzip stream, a hash, an in-memory buffer, and `os.Stdin` are all `io.Reader`s — so anything written against `io.Reader` works with all of them.

## `io`: the helpers that compose them
<!-- bite: de9882aa-afcc-46fa-8464-09084af4f6f0 -->

```go
io.Copy(dst, src)                  // stream, constant memory
io.ReadAll(r)                      // read everything into memory — bounded input only
io.LimitReader(r, 1<<20)           // cap at 1MB; use on ANY untrusted input
io.TeeReader(r, w)                 // read from r while writing a copy to w
io.MultiWriter(w1, w2)             // write to both
```

This is a **fragment** — `dst`, `src` and the writers are whatever the caller holds; worked example 1 runs every line here against real readers and writers.

`io.Copy` streaming a 4GB file in constant memory, versus `io.ReadAll` loading it all — that's the difference between a service that works and one that OOMs. Reach for `Copy` by default.

That last sentence is the sizing rule for the whole package: a `Reader` is a promise that data *arrives in pieces*, and `Copy` honours the promise by moving pieces through a fixed buffer, while `ReadAll` deliberately breaks it by collecting every piece first. Collecting is right for a small request body you must parse whole and wrong, potentially fatally, for a file or a stream whose size nobody promised you — hence the cap in `LimitReader` for anything untrusted.

## Worked example 1: bounded, tee'd and doubled streams
<!-- bite: d5064464-e7b0-4e10-a4ef-f426c23245b5 -->

Save as `menu-experiments/io_check.go` and run it. Predict each line first: six bytes of `jollof 3000`, one copy watched by a tee, and one write fanned out to two writers.

```go
package main

import (
	"fmt"
	"io"
	"strings"
)

func main() {
	limited, err := io.ReadAll(io.LimitReader(strings.NewReader("jollof 3000"), 6))
	fmt.Printf("limited read: %q err=%v\n", string(limited), err)

	var seen strings.Builder
	var out strings.Builder
	_, err = io.Copy(&out, io.TeeReader(strings.NewReader("rice 2500\n"), &seen))
	fmt.Printf("copied: %q seen: %q err=%v\n", out.String(), seen.String(), err)

	var first strings.Builder
	var second strings.Builder
	n, err := fmt.Fprint(io.MultiWriter(&first, &second), "beans 1800")
	fmt.Printf("multiwriter n=%d err=%v first=%q second=%q\n", n, err, first.String(), second.String())
}
```

It printed `limited read: "jollof" err=<nil>` — exactly the first six bytes, then the limit ended the read cleanly — then both the copy and the tee's witness holding `"rice 2500\n"`, and finally `multiwriter n=10` with both builders holding `"beans 1800"`. Three different sources and destinations, zero stream-specific code: that interchangeability is the entire design, and it is why the menu programme below can copy its report through a builder exactly as it would through a file or a socket.

## `net/http`
<!-- bite: 9072e9de-f921-4c09-bc77-02df9d892ef2 -->

This is a **fragment** — the server shape, with timeouts set, and a listening call that no programme in this lesson runs:

```go
mux := http.NewServeMux()
mux.HandleFunc("GET /dishes/{name}", getUser) // method + wildcard routing, Go 1.22+
mux.HandleFunc("POST /users", createUser)

srv := &http.Server{
	Addr:         ":8080",
	Handler:      mux,
	ReadTimeout:  5 * time.Second,
	WriteTimeout: 10 * time.Second,
	IdleTimeout:  120 * time.Second,
}
log.Fatal(srv.ListenAndServe())
```

**Always construct an `http.Server` explicitly.** `http.ListenAndServe(":8080", mux)` has **no timeouts at all** — a slow-loris client can hold connections open indefinitely. This is the most common production mistake in Go web code.

Go 1.22 gave the standard mux method-aware routing and path wildcards, which removed most of the reason to pull in a router at all.

## `net/http`: the handler and the status line
<!-- bite: 1c8b4878-7797-4291-9a7e-9a18d098f0d1 -->

```go
func getUser(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id") // 1.22+
	ctx := r.Context()
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK) // must come AFTER headers, BEFORE body
	json.NewEncoder(w).Encode(user)
}
```

This is a **fragment** — `user` stands for the value the lookup returned; worked example 3 runs the shape complete against the menu. Three ordering facts carry the bite. Headers set after the first body write do not reach the client. The status must be written explicitly when it is not $200$, and it must be written before the body. And writing to `w` implicitly calls `WriteHeader(200)`, so setting a status afterwards is silently ignored — the "superfluous WriteHeader call" log line.

The context in that fragment is the one from [[languages/02-go/08-context|Context]]: `r.Context()` is cancelled when the client disconnects, and it is the value to pass down into lookups and queries rather than a fresh root minted deep in the call.

## `net/http`: middleware is composition
<!-- bite: 4fb3c8cf-5ac3-4be6-aca6-2c0d1b5ccfb0 -->

Middleware is just a function wrapping a handler, with no framework required:

```go
func Logging(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		next.ServeHTTP(w, r)
		log.Printf("%s %s %v", r.Method, r.URL.Path, time.Since(start))
	})
}

handler := Logging(Recoverer(mux))
```

That's the whole middleware concept — no registration, no ordering config, just function composition. → [[backend/frameworks/net-http/index|Go Backends]]

Worked example 3 runs a recording version of exactly this wrapper — appending the visited method and path to a slice instead of printing a log line — so the composition itself is exercised, while the `log.Printf` timing line above stays a fragment.

## `net/http`: as a client
<!-- bite: 2343d6cf-5b70-484c-80b3-df5cf5ce63a2 -->

```go
client := &http.Client{Timeout: 10 * time.Second} // the DEFAULT CLIENT HAS NO TIMEOUT
req, _ := http.NewRequestWithContext(ctx, "GET", url, nil)
resp, err := client.Do(req)
if err != nil {
	return err
}
defer resp.Body.Close() // MANDATORY — otherwise you leak the connection
```

Both comments are load-bearing. `http.DefaultClient` waits forever, and a body you don't close is a connection that never returns to the pool.

Worked example 3 runs the client half complete — a client with an explicit timeout, both bodies read and closed — against a loopback test server rather than the open network.

## The menu programme now answers dish lookups as JSON
<!-- bite: 7e8565bc-97ea-4614-ae67-49dada671c70 -->

Replace `menu/main.go` with this lesson's version. The generics, the error lines and the deadline report stay; the handler joins them, exercised through a recorder so the programme still starts, prints and exits. Run it and `go vet ./...` from inside `menu/`:

```go
package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"time"
)

var ErrNotFound = errors.New("not found")

type Item struct {
	Name       string `json:"name"`
	PriceCents int    `json:"price_cents"`
}

type Menu struct {
	Items []Item
}

func (m *Menu) Find(name string) (Item, error) {
	for _, it := range m.Items {
		if it.Name == name {
			return it, nil
		}
	}
	return Item{}, fmt.Errorf("looking up %s: %w", name, ErrNotFound)
}

func statusFor(err error) int {
	if errors.Is(err, ErrNotFound) {
		return http.StatusNotFound
	}
	return http.StatusInternalServerError
}

type Number interface {
	~int | ~int8 | ~int16 | ~int32 | ~int64 | ~float32 | ~float64
}

func Sum[T Number](nums []T) T {
	var total T
	for _, n := range nums {
		total += n
	}
	return total
}

func Map[T, U any](in []T, f func(T) U) []U {
	out := make([]U, 0, len(in))
	for _, v := range in {
		out = append(out, f(v))
	}
	return out
}

func discountedReport(ctx context.Context, items []Item) ([]string, error) {
	var lines []string
	for _, it := range items {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		lines = append(lines, fmt.Sprintf("%s %d", it.Name, it.PriceCents-it.PriceCents/10))
	}
	return lines, nil
}

func dishHandler(m *Menu) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /dishes/{name}", func(w http.ResponseWriter, r *http.Request) {
		item, err := m.Find(r.PathValue("name"))
		w.Header().Set("Content-Type", "application/json")
		if err != nil {
			w.WriteHeader(statusFor(err))
			_ = json.NewEncoder(w).Encode(map[string]string{"error": "not found"})
			return
		}
		_ = json.NewEncoder(w).Encode(item)
	})
	return mux
}

func main() {
	menu := &Menu{Items: []Item{
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
		{Name: "beans", PriceCents: 1800},
	}}
	if _, err := menu.Find("semo"); err != nil {
		fmt.Println("error:", err)
		fmt.Println("status:", statusFor(err))
	}

	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	lines, err := discountedReport(ctx, menu.Items)
	if err != nil {
		fmt.Println("report failed:", err)
	} else {
		for _, line := range lines {
			fmt.Println(line)
		}
	}

	names := Map(menu.Items, func(it Item) string { return it.Name })
	fmt.Println("names:", names)
	prices := Map(menu.Items, func(it Item) int { return it.PriceCents })
	fmt.Println("total cents:", Sum(prices))

	rec := httptest.NewRecorder()
	req := httptest.NewRequest(http.MethodGet, "/dishes/jollof", nil)
	dishHandler(menu).ServeHTTP(rec, req)
	body := strings.TrimSpace(rec.Body.String())
	fmt.Printf("handler: status=%d body=%s\n", rec.Code, body)

	var report strings.Builder
	_, err = io.Copy(&report, strings.NewReader(strings.Join(lines, "\n")+"\n"))
	fmt.Println("report bytes copied:", report.Len(), "err:", err)
}
```

**Done when** it prints, in order, the wrapped lookup with status $404$, the three discounted lines, the names, the $7300$ total, then `handler: status=200 body={"name":"jollof","price_cents":3000}` and `report bytes copied: 33 err: <nil>` — a handler answering through the same `Find` and `statusFor` the console lines used, and a report streamed through `io.Copy` for exactly $33$ bytes.

## `encoding/json`
<!-- bite: bf4b3750-6088-49c1-9cf2-6a213972419f -->

```go
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email,omitempty"`
	pass  string `json:"-"` // unexported: never marshalled anyway
}

data, err := json.Marshal(u)
err = json.Unmarshal(data, &u)

json.NewEncoder(w).Encode(u) // stream to a Writer — preferred for HTTP
json.NewDecoder(r.Body).Decode(&u)
```

This is a **fragment** — `u` stands for a value the caller holds; worked example 2 runs the shape complete, including the field that never appears.

**Only exported fields are marshalled.** A lowercase field is invisible to `encoding/json`, silently — the most common "why is my JSON empty" cause.

## `encoding/json`: unknown fields and missing ones
<!-- bite: 21a667ed-71e8-4678-b04c-d4eeed3b4389 -->

Unmarshalling into a struct **ignores unknown fields** by default and leaves missing ones at their zero value. That means you cannot distinguish "field absent" from "field was 0" without a pointer field or `json.RawMessage`. For strictness:

```go
dec := json.NewDecoder(r.Body)
dec.DisallowUnknownFields()
```

Worked example 2 runs both decodings over the same bytes — one lenient, one strict — and prints the strict decoder's rejection. Note the tag half of the design as well: `omitempty` drops a zero-valued field from the output entirely, which is why the marshalled dish in the next example carries no `note` key at all.

## Worked example 2: what the fields do
<!-- bite: 6f968cbe-53d4-497f-8bf4-9186597c916d -->

Save as `menu-experiments/json_check.go` and run it. One struct, four questions: what marshals, what omits, what lenient decoding ignores, and what strict decoding refuses.

```go
package main

import (
	"encoding/json"
	"fmt"
	"strings"
)

type Dish struct {
	Name       string `json:"name"`
	PriceCents int    `json:"price_cents"`
	Note       string `json:"note,omitempty"`
	secret     string
}

func main() {
	dish := Dish{Name: "jollof", PriceCents: 3000, secret: "not exported"}
	data, err := json.Marshal(dish)
	fmt.Printf("marshal: %s err=%v\n", data, err)

	var got Dish
	err = json.Unmarshal([]byte(`{"name":"rice","price_cents":2500,"extra":true}`), &got)
	fmt.Printf("lenient unmarshal: %+v err=%v\n", got, err)

	dec := json.NewDecoder(strings.NewReader(`{"name":"rice","price_cents":2500,"extra":true}`))
	dec.DisallowUnknownFields()
	var strict Dish
	err = dec.Decode(&strict)
	fmt.Printf("strict decode: %+v err=%v\n", strict, err)

	var buf strings.Builder
	err = json.NewEncoder(&buf).Encode(Dish{Name: "beans", PriceCents: 1800})
	fmt.Printf("encoder: %q err=%v\n", buf.String(), err)
}
```

It printed `marshal: {"name":"jollof","price_cents":3000} err=<nil>` — no `note` key (empty, so omitted) and no trace of the `secret` field, exportedness being the whole rule — then the lenient decode filled rice at $2500$ and raised nothing about `extra`. The strict decode printed the same half-filled struct with `err=json: unknown field "extra"`: the decoder stops at the unknown key, which is the point of asking for strictness on a boundary where a misspelled field name would otherwise vanish. Finally the streaming encoder wrote the beans dish plus its trailing newline into the builder.

## Worked example 3: a loopback server and a timed client
<!-- bite: 88c93c65-7223-46ce-b751-660cee02919b -->

Save as `menu-experiments/http_check.go` and run it. `httptest.NewServer` stands up a real HTTP server on a loopback port — real enough for a real client with a real timeout to talk to — and a recording middleware stands in for the logging wrapper above:

```go
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"time"
)

var ErrNotFound = errors.New("not found")

type Item struct {
	Name       string `json:"name"`
	PriceCents int    `json:"price_cents"`
}

type Menu struct {
	Items []Item
}

func (m *Menu) Find(name string) (Item, error) {
	for _, it := range m.Items {
		if it.Name == name {
			return it, nil
		}
	}
	return Item{}, fmt.Errorf("looking up %s: %w", name, ErrNotFound)
}

func statusFor(err error) int {
	if errors.Is(err, ErrNotFound) {
		return http.StatusNotFound
	}
	return http.StatusInternalServerError
}

func dishHandler(m *Menu) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /dishes/{name}", func(w http.ResponseWriter, r *http.Request) {
		item, err := m.Find(r.PathValue("name"))
		w.Header().Set("Content-Type", "application/json")
		if err != nil {
			w.WriteHeader(statusFor(err))
			_ = json.NewEncoder(w).Encode(map[string]string{"error": "not found"})
			return
		}
		_ = json.NewEncoder(w).Encode(item)
	})
	return mux
}

func withVisitLog(next http.Handler, visits *[]string) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		*visits = append(*visits, r.Method+" "+r.URL.Path)
		next.ServeHTTP(w, r)
	})
}

func main() {
	menu := &Menu{Items: []Item{
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
	}}
	var visits []string
	srv := httptest.NewServer(withVisitLog(dishHandler(menu), &visits))
	defer srv.Close()

	client := &http.Client{Timeout: 2 * time.Second}
	for _, path := range []string{"/dishes/jollof", "/dishes/semo"} {
		resp, err := client.Get(srv.URL + path)
		if err != nil {
			fmt.Println("request failed:", err)
			continue
		}
		body, _ := io.ReadAll(resp.Body)
		_ = resp.Body.Close()
		fmt.Printf("%s status=%d body=%s", path, resp.StatusCode, body)
	}
	fmt.Println("visits:", visits)
}
```

It printed `/dishes/jollof status=200 body={"name":"jollof","price_cents":3000}` and `/dishes/semo status=404 body={"error":"not found"}`, then `visits: [GET /dishes/jollof GET /dishes/semo]`. Step by step: the client with its two-second timeout performed both calls, each body was read to completion and closed before the next, and the middleware wrapper recorded each visit *before* delegating — composition doing exactly what the fragment promised. A listening server on a public port was not run: the loopback test server and the recorder in the menu programme exercise the same handler, mux and JSON code paths, and the explicit-timeout `http.Server` construction remains the fragment above, labelled as such.

## `time`
<!-- bite: fbf1891b-0177-4f1a-81b5-93c4ba3a00aa -->

```go
time.Now()
time.Since(start)                    // NOT time.Now().Sub(start)
time.Now().Add(24 * time.Hour)
d := 500 * time.Millisecond          // Duration is an int64 of nanoseconds
time.Sleep(d)
```

Durations being a typed integer means `5 * time.Second` type-checks and `5` alone doesn't — a good example of the named-type discipline paying off.

Formatting uses a **reference time**, not format specifiers, which is Go's most-mocked API:

```go
t.Format("2006-01-02 15:04:05") // the reference date is 01/02 03:04:05PM '06 -0700
t.Format(time.RFC3339)           // use the constants
```

## `time`: the monotonic half
<!-- bite: b3a7899f-8aab-452a-a337-e9375fe25b60 -->

For anything measuring elapsed time, prefer `time.Since` — it uses the monotonic clock and isn't affected by NTP adjustments.

The distinction to hold: a `time.Time` from `Now` carries both a wall-clock reading and a monotonic reading, and `Since` subtracts using the monotonic half, so a clock correction on the machine cannot make a measured interval jump or go backwards. Formatting, by contrast, always shows the wall clock. Worked example 4 prints both halves of that statement over one fixed instant and one measured interval.

## Worked example 4: reference layouts, slog lines and text helpers
<!-- bite: e4db8430-a408-4c27-8d12-7d0bd37e44c0 -->

Save as `menu-experiments/time_slog_check.go` and run it. The instant is fixed in code, so every formatted line is predictable to the digit; the slog handler is configured to drop its timestamp attribute, for the same reason:

```go
package main

import (
	"bytes"
	"fmt"
	"log/slog"
	"strconv"
	"strings"
	"time"
)

func main() {
	at := time.Date(2026, 12, 15, 13, 5, 9, 0, time.UTC)
	fmt.Println("reference layout:", at.Format("2006-01-02 15:04:05"))
	fmt.Println("rfc3339:", at.Format(time.RFC3339))
	fmt.Println("plus a day:", at.Add(24*time.Hour).Format(time.RFC3339))

	start := time.Now()
	elapsed := time.Since(start)
	fmt.Printf("elapsed non-negative: %v under one second: %v\n", elapsed >= 0, elapsed < time.Second)

	var buf bytes.Buffer
	dropTime := &slog.HandlerOptions{
		ReplaceAttr: func(groups []string, a slog.Attr) slog.Attr {
			if a.Key == slog.TimeKey {
				return slog.Attr{}
			}
			return a
		},
	}
	logger := slog.New(slog.NewJSONHandler(&buf, dropTime))
	logger.Info("dish served", "name", "jollof", "price_cents", 3000)
	fmt.Print(buf.String())

	parts := []string{"jollof", "rice", "beans"}
	fmt.Println("joined:", strings.Join(parts, ", "))
	fmt.Println("equal fold:", strings.EqualFold("JOLLOF", "jollof"))

	var sb strings.Builder
	for _, part := range parts {
		sb.WriteString(part)
		sb.WriteByte(';')
	}
	fmt.Println("builder:", sb.String())

	price, err := strconv.Atoi("3000")
	fmt.Println("atoi:", price, err, "itoa:", strconv.Itoa(price))
}
```

It printed `2026-12-15 13:05:09` under the reference layout, `2026-12-15T13:05:09Z` in RFC $3339$, and `2026-12-16T13:05:09Z` after adding $24$ hours — the literal layout `2006-01-02 15:04:05` is a picture of the reference instant, every `01` and `02` a slot, not a format code. The elapsed checks printed `true` twice, as inequalities rather than a promised duration. Then the JSON log line `{"level":"INFO","msg":"dish served","name":"jollof","price_cents":3000}` — timestamp dropped by the handler option for determinism here, present by default in a real service — followed by the joined names, the case-folded equality, the builder's `jollof;rice;beans;`, and `atoi: 3000 <nil> itoa: 3000`.

## `os` and `flag`
<!-- bite: 95fde9fd-b3d8-4e25-b437-34211987b7fb -->

```go
os.Getenv("PORT")
v, ok := os.LookupEnv("PORT") // distinguishes empty from unset
os.ReadFile(path) / os.WriteFile(path, data, 0644)
os.Exit(1) // does NOT run deferred functions
```

These are **fragments** — `path` and the flag values belong to a programme that reads them; none of the worked examples here touches a real file or the process environment, and no claim below depends on one.

```go
port := flag.Int("port", 8080, "port to listen on")
flag.Parse()
```

`os.Exit` skipping defers is worth remembering — put cleanup in a `run() error` function and let `main` do the exiting:

## `os` and `flag`: exiting without defers
<!-- bite: 8fb9006a-41c9-468b-a1b9-cff2adc5d401 -->

```go
func main() {
	if err := run(); err != nil {
		log.Fatal(err) // log.Fatal is os.Exit(1) — defers in run() already ran
	}
}
```

The rule inside that fragment is stated, not exercised: deferred functions in `run` run when `run` returns, whatever `main` does afterwards, while an `os.Exit` from inside `run` itself would skip them — the shape the `run() error` split exists to prevent.

## `strings`, `strconv`, `bytes`
<!-- bite: 66a54128-a012-48db-8b05-81689651aa36 -->

```go
strings.Split / Join / Contains / HasPrefix / TrimSpace / ReplaceAll / Fields
strings.EqualFold(a, b) // case-insensitive comparison, done right

var sb strings.Builder // O(n) concatenation
sb.WriteString("x")
sb.String()

strconv.Itoa(42) / strconv.Atoi("42")
strconv.ParseFloat(s, 64) / strconv.FormatInt(n, 10)
```

This is a **fragment** — the call shapes worked example 4 runs complete (`Join`, `EqualFold`, `Builder`, `Atoi`, `Itoa`).

Building strings with `+=` in a loop is $O(n^2)$ because strings are immutable — `strings.Builder` is the fix, same as Java's `StringBuilder`.

`bytes` mirrors `strings` for `[]byte`. Working in bytes avoids conversions in hot paths.

## `log/slog` — structured logging
<!-- bite: 497ac14b-6a19-4c84-a3de-7ab7130a3726 -->

Since Go 1.21, structured logging is standard:

```go
logger := slog.New(slog.NewJSONHandler(os.Stdout, nil))
slog.SetDefault(logger)

slog.Info("request handled", "method", r.Method, "status", 200, "dur", elapsed)
logger.With("request_id", id).Info("processing")
```

This is a **fragment** — `r`, `elapsed` and `id` belong to a handler in flight; worked example 4 runs the JSON handler shape complete against a buffer.

Use it over `log` for anything that ships. JSON output is what makes logs queryable in [[devops/07-observability/index|an observability stack]] — the difference between grep and a real query.

Two details in that fragment repay attention. The pairs after the message — `"method"`, `r.Method`, `"status"`, $200$ — are attributes on the record, not formatting verbs, so a log store can filter on `status` alone. And `With` returns a *derived* logger carrying `request_id` into every later line from it, which is how one request's lines stay correlated without threading the id through every call. The default logger's line includes the timestamp this lesson's worked example deliberately dropped.

## The rest, briefly
<!-- bite: 6c212b4a-8f98-4022-893c-cdb985092bfa -->

| Package | For |
|---|---|
| `database/sql` | the DB interface; you add a driver |
| `regexp` | RE2 — linear time, no backtracking, so no ReDoS |
| `sort` | mostly superseded by `slices` |
| `errors` | `Is`, `As`, `Join` |
| `context` | → [[languages/02-go/08-context\|Context]] |
| `sync`, `sync/atomic` | → [[languages/02-go/07-concurrency-patterns\|Concurrency Patterns]] |
| `crypto/*` | real cryptography; `crypto/rand` for anything security-relevant |
| `embed` | compile files into the binary — `//go:embed static/*` |
| `testing` | → [[languages/02-go/11-testing-and-benchmarking\|Testing]] |

`embed` deserves a mention: `//go:embed` bakes templates, migrations and static assets into the binary, so "one static file to deploy" stays true even for a web app.

## The rest, briefly: signposts, not topics
<!-- bite: 3c2ed62f-dfcc-451a-a953-3235478db1a7 -->

That table is a map of where things live, deliberately at tour depth: each row named above is either taught in full in its own lesson earlier or later in the subject (context, concurrency, testing), or is the smaller utility a reader can now place — `database/sql` as the driver-shaped layer, `regexp` with its linear-time guarantee, `crypto/rand` as the randomness source that is actually meant for secrets. Two honest limits on the table: the driver behind `database/sql` and any cryptography beyond choosing the right package are not exercised anywhere in this lesson, and a table entry is a signpost, not a taught topic.

## The Go in this lesson
<!-- bite: b1ef5eea-740e-44bd-a208-15b468828a68 -->

1. **`io` composition**: `Reader` and `Writer` as the two ends of every stream, `Copy` for moving data in constant memory, `LimitReader` capping untrusted reads, `TeeReader` witnessing a copy, `MultiWriter` fanning one write out.
2. **`net/http`**: `ServeMux` patterns with methods and wildcards since 1.22, `PathValue` for the wildcard, headers before status before body, an explicit `http.Server` with timeouts, a `http.Client` with a timeout and every body closed, middleware as handler-wrapping functions.
3. **`encoding/json`**: Exported fields only, tags for names and `omitempty`, lenient by default and strict under `DisallowUnknownFields`, streaming `Encoder`/`Decoder` preferred wherever a stream is at hand.
## The Go in this lesson: continued
<!-- bite: f38d121c-02be-42ed-8b0f-1dc6360d42b3 -->

4. **`time`**: Reference-layout formatting (`2006-01-02 15:04:05`, `time.RFC3339`), typed durations, and `time.Since` on the monotonic clock for elapsed measurement.
5. **`log/slog`**: JSON handlers by default in a service, attribute pairs on each record, `With` for request-scoped carried fields.
6. **The small utilities**: `os.Getenv` against `LookupEnv`, `flag` for its one `Parse`, `strings.Builder` against quadratic `+=`, `strconv` for the conversions, `run() error` under a thin exiting `main`.

## Common pitfalls and traps
<!-- bite: 2fa40b3c-ccce-446e-ac6a-d61417665c8e -->

1. **Reading a whole untrusted stream with `io.ReadAll`.** The function keeps its promise — it collects everything — and that is exactly the failure on an unbounded input. `io.Copy` streams, `io.LimitReader` caps; choose deliberately.
2. **Serving with `http.ListenAndServe` and no timeouts.** The convenience call constructs a server with every timeout at zero, so slow clients hold connections indefinitely. Build the `http.Server` struct and set the fields.
3. **Using the default client for outbound calls.** `http.DefaultClient` has no timeout; a hung dependency hangs the caller with it. An explicit `&http.Client{Timeout: ...}` is one line.
## Common pitfalls and traps: continued
<!-- bite: 35380f8d-b3c7-4ec0-80bf-a5a516cc3a40 -->

4. **Not closing a response body.** Each unclosed body is a connection that never returns to the pool. Read it (or drain it) and close it, on every path including errors.
5. **Writing the status after the body.** The first write implicitly sends $200$; a later `WriteHeader` is ignored and logged as superfluous. Headers, then status, then body — in that order, every handler.
6. **Wondering why a field is missing from the JSON.** The field is lowercase, and `encoding/json` sees only exported fields. The silence is by design; `go vet` will not save you from it.
7. **Measuring elapsed time off the wall clock.** Subtracting two `Now` values reads the wall clock twice; `time.Since` uses the monotonic reading the value carries, immune to clock adjustments.

## Check your understanding
<!-- bite: 13843e35-a477-4e6b-8527-1a5175408f66 -->

Try each one before you open the answer.

1. <!-- q: mcq id="10100001" -->
   A handler must pass a request body of unknown size to a file. Which call streams it in constant memory?

   - [ ] `io.ReadAll` then write the collected bytes
   - [x] `io.Copy(file, r.Body)`
   - [ ] Reading the body twice, once to check its length and once to copy it

   <details><summary>Answer</summary>

   `io.Copy` — it moves the stream through a fixed buffer, so memory stays constant whatever the size. `ReadAll` collects the whole body first, which is the failure the lesson's sizing rule warns against on unbounded input; a body cannot be read twice in any case.

   </details>

2. <!-- q: exact id="10100002" answer="200" -->
   A handler sets its `Content-Type` header, then encodes a dish to the response without calling `WriteHeader`. Type the status the client receives.

   <details><summary>Answer</summary>

   $200$. The first body write implicitly sends status $200$ — which is why any other status must be written explicitly, before the body, every time.

   </details>

3. <!-- q: gap id="10100003" answers="exported" -->
   A struct field named `secret` never appears in marshalled JSON because only ___ fields are marshalled.

   <details><summary>Answer</summary>

   Exported. Lowercase fields are invisible to `encoding/json` in both directions, silently — worked example 2 marshalled a dish whose `secret` was set and absent from the output.

   </details>

4. <!-- q: mcq id="10100004" -->
   A service calls a dependency through `http.DefaultClient` and the dependency stops answering. What happens, and what is the fix?

   - [ ] The call fails fast, because the default timeout is five seconds
   - [x] The call waits indefinitely; give the client an explicit `Timeout`
   - [ ] The connection is retried until it succeeds

   <details><summary>Answer</summary>

   It waits indefinitely — the default client has no timeout. The fix is an explicit `&http.Client{Timeout: ...}` (and a context, from the Context lesson, on the request itself).

   </details>

5. <!-- q: open id="10100005" -->
   A `slog` line needs the request id on every message a handler emits, without passing the id through every helper. Name the mechanism and the shape.

   <details><summary>Answer</summary>

   Model answer: derive a logger once per request with `logger.With("request_id", id)` and pass that logger down; every line it emits carries the attribute. That is request-scoped data riding a derived value — the same pattern as a typed context value, expressed in the logger instead.

   </details>

6. <!-- q: exact id="10100006" answer="404" -->
   The dish handler's lookup wraps `ErrNotFound` for a missing name, and `statusFor` maps it with `errors.Is`. Type the HTTP status for `GET /dishes/semo`.

   <details><summary>Answer</summary>

   $404$. Worked example 3 printed exactly that status and body for semo against the loopback server.

   </details>

## Check your understanding: worked problems
<!-- bite: 8c132cff-ddc0-4a1d-9498-1ecf2136b022 -->

1. <!-- q: exact id="10100007" answer="6" -->
   `io.LimitReader` wraps a reader over `"garri 1000"` with a limit of $6$ bytes, and `io.ReadAll` reads it. How many bytes come back? Type just the number.

   <details><summary>Answer</summary>

   $6$. The limit is a hard cap on the bytes the wrapped reader will yield, so the read returns the first six bytes — `garri ` — whatever follows in the source. Worked example 1 ran the same shape with a limit of $6$ over `jollof 3000`.

   </details>

2. <!-- q: exact id="10100008" answer="true" -->
   A decoder with `DisallowUnknownFields()` decodes `{"name":"rice","extra":true}` into a struct with only a `name` field. Type `true` or `false` for "Decode returns a nil error".

   <details><summary>Answer</summary>

   `false`. Strict decoding stops at the unknown `extra` key and returns the `json: unknown field` error worked example 2 printed; lenient decoding is the one that stays silent.

   </details>

3. <!-- q: exact id="10100009" answer="2006-01-02 15:04:05" -->
   A time value is formatted with Go's reference layout. Type the layout string that prints `2026-12-15 13:05:09` for that instant.

   <details><summary>Answer</summary>

   `2006-01-02 15:04:05` — the reference instant's own digits, in order: year, month, day, hour, minute, second. Worked example 4 printed exactly this pairing.

   </details>

4. <!-- q: open id="10100010" -->
   Three flaws hide in this sketch, one per line: `srv := http.ListenAndServe(":8080", mux)`; a handler that calls `w.WriteHeader(404)` after encoding the body; a client call through `http.DefaultClient` whose error is ignored and body never closed. Name each flaw and its one-line fix.

   <details><summary>Answer</summary>

   Model answer: (1) no timeouts on the convenience server — construct an `http.Server` with `ReadTimeout`, `WriteTimeout` and `IdleTimeout` set. (2) headers and status must precede the body — set the header, write the status, then encode. (3) the default client waits forever and the unclosed body leaks the connection — use a client with an explicit `Timeout`, check the error, and close the body on every path.

   </details>

## Practice — independent task
<!-- bite: 175124da-21fd-481a-ad43-49f50c873457 -->

In `menu/` and `menu-experiments/`:

1. Write `menu-experiments/io_bound_check.go`: a tee'd copy from a reader of your choosing into a builder, wrapped in `io.LimitReader` at a limit you pick. Predict — in comments — the exact bytes in each builder and the count `io.Copy` returns, then run and compare.
2. Extend the menu handler's shape in a new `menu-experiments/http_strict_check.go`: a loopback test server whose handler decodes a posted dish line with `DisallowUnknownFields`, so an unknown field earns a $400$ you print. Drive it with a timed client, read and close both bodies, and print both statuses. Predict each status in a comment first.
## Practice: the slog line
<!-- bite: 7b94b0e1-a976-4c2f-8e3c-29a60ec0b81a -->

3. In the menu programme, add one `slog` JSON line for the served dish — handler options dropping the timestamp, as in worked example 4, so the line stays deterministic — printed beside the handler line. State in one comment which attributes the record carries and why `With` was not needed for a single line.

**Done when** your predicted byte counts and statuses match the printed ones, the strict handler's $400$ path is exercised against a real loopback round trip, and the menu programme's new log line shows the dish name and price as queryable JSON fields beside the existing output.

## Your project so far
<!-- bite: 371ec5f5-bf57-40f0-9637-fe5606669288 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 10: generics kept; dish handler over the mux, report streamed through io.Copy
menu-experiments/
├── zero_check.go           ← lesson 02 worked example 1: zero values, buffer and mutex
├── string_bytes.go         ← lesson 02 worked example 2: bytes versus runes
├── divide_check.go         ← lesson 02 worked example 3: multiple returns and discard
├── named_return_check.go   ← lesson 02 worked example 4: named return catching a panic
├── defer_check.go          ← lesson 02 worked example 5: LIFO defer trace
├── slice_growth.go         ← lesson 03 worked example 1: append growth measured
├── slice_alias.go          ← lesson 03 worked example 2: aliasing trap and defences
├── maps_check.go           ← lesson 03 worked example 3: comma-ok and sorted keys
└── structs_check.go        ← lesson 03 worked example 4: tags, embedding, sets
```

## Your project so far: methods, errors and concurrency
<!-- bite: 020c2385-77a9-4942-ab06-92f08166950b -->

```text
menu-experiments/
├── receivers_check.go      ← lesson 04 worked example 1: receivers and Celsius
├── interfaces_check.go     ← lesson 04 worked example 2: satisfaction, io.Copy, assertions
├── consumer_check.go       ← lesson 04 worked example 3: consumer interface and fake
├── nil_trap_check.go       ← lesson 04 worked example 4: the typed-nil trap and fix
├── errors_wrap_check.go    ← lesson 05 worked example 1: the wrapping chain, Is versus ==
├── errors_typed_check.go   ← lesson 05 worked example 2: As through a custom Unwrap type
├── status_check.go         ← lesson 05 worked example 3: one function, four statuses
├── recover_check.go        ← lesson 05 worked example 4: Recoverer around a panicking handler, via httptest
├── goroutine_check.go      ← lesson 06 worked example 1: a goroutine hands a message over an unbuffered channel
├── channel_check.go        ← lesson 06 worked example 2: buffered send, close, range, drained receive
├── select_check.go         ← lesson 06 worked example 3: select timeouts and the random ready pick
├── deadlock_check.go       ← lesson 06 worked example 4: the all-asleep deadlock, crashes on purpose
└── panic_goroutine_check.go ← lesson 06 worked example 5: a worker panic the parent cannot recover
```

## Your project so far: pools, context and generics
<!-- bite: 6ec4b23f-df1d-4732-b95d-2872dc2c3b76 -->

```text
menu-experiments/
├── sync_check.go           ← lesson 07 worked example 1: mutex, atomic, Once and WaitGroup counted under -race
├── worker_pool_check.go    ← lesson 07 worked example 2: three workers, six jobs, buffered results, sorted out
├── pipeline_check.go       ← lesson 07 worked example 3: gen into sq into sq, closure propagating
├── fanin_check.go          ← lesson 07 worked example 4: three sources merged by a coordinator-closed channel
├── race_check.go           ← lesson 07 worked example 5: the unsynchronised counter the detector catches
├── race_fixed_check.go     ← lesson 07 worked example 5: the same counter behind a mutex, detector silent
├── cancel_check.go         ← lesson 08 worked example 1: a ticking worker stopped by cancel, elapsed as inequalities
├── timeout_check.go        ← lesson 08 worked example 2: work beating and missing its deadline
├── propagation_check.go    ← lesson 08 worked example 3: one subtree cancelled, the rest untouched
├── value_check.go          ← lesson 08 worked example 4: typed key, bare-string clobber, request context
```

## Your project so far: generics and standard library experiments
<!-- bite: 6af0e8c6-b4be-4cf0-80d2-3351630c36f7 -->

```text
menu-experiments/
├── sum_check.go            ← lesson 09 worked example 1: Number constraint, tilde admitting Cents
├── map_filter_check.go     ← lesson 09 worked example 2: Map changing type, Filter keeping it
├── stack_check.go          ← lesson 09 worked example 3: generic stack, empty pop by zero value
└── slices_check.go         ← lesson 09 worked example 4: slices and maps generics over menu data
```

## Your project so far: the standard library experiments
<!-- bite: bb7b325d-21bb-4a69-bf5c-4f85fcf78a0c -->

```text
menu-experiments/
├── io_check.go             ← worked example 1: LimitReader, TeeReader into Copy, MultiWriter fan-out
├── json_check.go           ← worked example 2: exported fields, omitempty, lenient versus strict decode
├── http_check.go           ← worked example 3: loopback server, timed client, recording middleware
└── time_slog_check.go      ← worked example 4: reference layout, monotonic since, slog JSON, builder text
```

## Tradeoffs, limits and extensions
<!-- bite: 6d5592d4-4967-496d-81a1-f19eeadba6e6 -->

The standard library trades breadth for a known boundary: everything a service needs on day one — transport, encoding, time, logging, flags — is present, tested and versioned with the toolchain, and the price of that presence is a house style of defaults that must be deliberately overridden where they are unsafe. No timeouts by default, silent ignoring of unknown JSON fields by default, unexported fields invisible by default, a client that waits forever by default: each default is convenient for a first programme and wrong for a service, and this lesson's fragments keep naming the override beside the call. What the library deliberately does not carry is equally defining — no database driver, no assertion library, no router beyond the mux's own patterns — so the dependency graph stays short not by accident but by refusal, and every addition past the boundary (the next part of the subject takes up how such additions are even managed) is a choice a reader can audit. The frameworks subject linked from `net/http` above explores what a router or middleware stack adds past that boundary; nothing here needed it to serve a dish correctly.

## Before moving on
<!-- bite: d326bd46-e8ea-44cc-8c7c-c1a80edeaa45 -->

The menu programme can now cross a boundary and come back: a dish requested by name over a mux pattern, answered as JSON with the right status, its report streamed rather than collected, its log line structured. Everything it still does by hand-reasoning in console output is about to get checked properly — the next lesson replaces printed expectations with tests, benchmarks and a fuzzer aimed at the same programme.

**Next:** [[languages/02-go/11-testing-and-benchmarking|11 — Testing and Benchmarking]]. Table-driven tests for the handler and the parser, a fake standing in for the store, benchmarks that report their allocations, and a fuzz target over the dish-line format.

## Related
<!-- bite: 359766eb-2e4b-4387-bc25-fd9ccd4d3e9d -->

- [[languages/02-go/04-methods-and-interfaces|Methods and Interfaces]] — why `io.Reader` composes
- [[backend/frameworks/net-http/index|Go Backends]] — `net/http` in anger
- [[languages/02-go/12-modules-and-project-layout|Modules and Project Layout]] — adding the few dependencies you need
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 0bab63ac-2608-4219-86a0-0e59af17e496 -->

- **Run-verified:** the complete programmes printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each with `go run <file>.go` and `go vet <file>` clean — `io_check.go` (a six-byte limit yielding `"jollof"`, a tee'd copy with both sides holding `"rice 2500\n"`, a multiwriter reporting $10$ bytes to both builders), `json_check.go` (marshalling with the empty note omitted and the unexported field absent, lenient decoding ignoring `extra`, strict decoding returning `json: unknown field "extra"`, the streaming encoder's trailing newline), `http_check.go` (a loopback test server answering $200$ with the jollof JSON and $404$ with the not-found body to a two-second-timeout client, both visits recorded by the middleware wrapper), and `time_slog_check.go` (the fixed instant under both layouts, the day addition, both elapsed inequalities `true`, the timestamp-free slog JSON line, joined and builder text, $3000$ round-tripping through `Atoi` and `Itoa`). The menu programme above was run as a module and printed the handler line `status=200` with the jollof body and `report bytes copied: 33`.
- Stated, not exercised: the explicit-timeout `http.Server` construction and its `ListenAndServe` call (no listening server on a public port was run; the loopback test server and the recorder exercise the handler paths), the `os`/`flag` fragments and the `run() error` defer claim (no file, environment or exit path was run), the `database/sql`, `regexp`, `crypto/*` and `embed` rows of the closing table (tour-level signposts, taught or named elsewhere), and the logging fragment's carried `request_id` (the runnable form is the buffer logger of worked example 4). The dependency-graph contrast with Node is the original argument restated qualitatively, with no dependency counted.
- **Level:** Intermediate. **Covers:** The packages you'll actually use — `io`, `net/http`, `encoding/json`, `time`, `os`/`flag`, `strings`/`strconv`/`bytes`, `log/slog` — used in menu terms, and why Go's stdlib being genuinely sufficient is a cultural fact, not just a technical one. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.

