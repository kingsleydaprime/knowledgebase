---
id: fe9bbf7d-d23b-432f-9ee2-a4c1ace335c9
---

# Capstone 2: Concurrency, Tests and Atomic Reports

**The second half of logwatch-go fetches named URLs with a bounded pool, renders one deterministic report, writes it atomically, and tests it all.**

## Before you start
<!-- bite: d2994aee-bbd9-46e0-b3f1-69cf81617e50 -->

You need the Capstone 1 programme from [[languages/02-go/14-capstone-1-the-spec-and-the-parser|14 — Capstone 1]]: `parser.go`, the list-scan `aggregate.go`, the interim command, and the sample totals predicted and matched. You should be able to say who closes a channel and why from [[languages/02-go/06-goroutines-and-channels|06 — Goroutines and Channels]], build a worker pool and read a race report from [[languages/02-go/07-concurrency-patterns|07 — Concurrency Patterns]], thread a `context` through a call from [[languages/02-go/08-context|08 — Context]], and write a table test with an `httptest` fake from [[languages/02-go/11-testing-and-benchmarking|11 — Testing and Benchmarking]].

After this lesson you will be able to:

1. Fetch a list of URLs with at most `limit` requests in flight, preserving input order, against a local stub only.
2. Render a deterministic report text and write it atomically (temp file in the same directory, then rename).
3. Run a full test suite — table-driven parser cases, aggregation, fetching against `httptest`, atomic-write failure — including one `-race` run.
4. Run the full command end to end against a local stub, to stdout and to a file.

Study route: build `fetch.go` and `report.go`, stop at the picture and say who closes each channel, then write the tests before replacing `main.go`. The aggregate from Capstone 1 does not change in this lesson — its one deliberate flaw is Capstone 3's to measure.

## What the second half is
<!-- bite: e691c766-7687-4024-a27c-b326d7a9996a -->

Capstone 1 left the spec's v2 list untouched: `--url` summaries fetched concurrently with a bound, and the same summary written as a report file atomically. What does "with a bound" mean when the URLs are slow? It means the pool size, chosen by you, is the concurrency — not the length of the list someone hands you — and that a failed fetch is a line in the report, not a stopped run. And why atomic? Because the report is the artefact other people read at 3 a.m.; a half-written one after a crash is worse than the previous whole one. This lesson builds both halves, then the tests that prove the claims before Capstone 3 touches performance.

## Think of it like this
<!-- bite: 458985ff-9a98-4e70-92cc-0a2811581758 -->

Think of a parcel office with three runners. Parcels arrive on one bench; a runner who is free takes the next parcel, fetches what was asked for, and leaves a labelled slip on the results bench — the slips may land in any order, so the clerk stamps each slip with the parcel's number and files them by number, not by arrival. When the office closes early, the clerk stops handing out parcels and every runner still out finishes or reports why not.

And the report itself is written like a noticeboard: the clerk fills a fresh sheet completely, then swaps the whole sheet onto the board in one motion. Nobody ever sees a half-filled sheet.

**Where the analogy stops working.** Runners can see the bench; goroutines cannot see a channel except by blocking on it, and a runner who stops mid-errand is supervised, while a goroutine blocked on a full results channel blocks invisibly. The numbering, the closing and the bound all have to be built from channels and a `WaitGroup` — which is the shape below.

## Where we stopped
<!-- bite: f46bb0d1-97b3-4654-8da9-84df4bd20b12 -->

`logwatch-go/` holds Capstone 1 exactly as built there: `SPEC.md`, `data/sample.log`, `internal/logwatch/parser.go`, the list-scan `aggregate.go`, and the interim `cmd/logwatch-go/main.go` printing the summary. `menu/` and `menu-experiments/` are untouched. This lesson adds `fetch.go` and `report.go` to the package, replaces the interim command with the full one, and adds the test suite beside the code. The aggregator's behaviour — including its slow scan — does not change here.

## Terms used in this lesson
<!-- bite: a09cdd9d-1909-42b5-9061-ab868cb21929 -->

1. **Worker pool**: A fixed number of goroutines ranging over one shared jobs channel, so concurrent work is bounded by the pool size rather than by the job list.
2. **Bounded fetch**: Fetching with at most `limit` requests in flight at once. The bound is a promise about peak concurrency, and the test suite measures the peak directly.
3. **Stub**: A local stand-in for a real server. Here `httptest.NewServer` on `127.0.0.1` with canned bodies and statuses — no external network is touched by any run in this lesson.
4. **Atomic write**: Writing to a temp file in the same directory, syncing and closing it, then renaming it over the destination in one step. Readers see the old file or the new one, never half of either.
## Terms used in this lesson: the write
<!-- bite: 4c56c20b-fe21-440d-b687-c008ed3e5b7d -->

5. **Deterministic render**: Building the report text by sorted, stated rules — classes sorted, top paths by (count, path), fetches in input order — so the same inputs always render the same bytes, and tests can compare exact text.
6. **Rename**: `os.Rename` within one directory is a single filesystem step, not a copy. Same directory matters: across filesystems a rename degrades to copy-then-delete and the atomicity is gone.

## Step 1: `internal/logwatch/fetch.go` — part 1: the result record
<!-- bite: cce87251-9bb1-43c5-975a-5e79010bd515 -->

Create `fetch.go`. A fetch is a record, not an error path: a failed fetch lands as a `FetchResult` with `Err` set and `Status` $0$, so one dead URL never stops the run — the same counted-not-fatal shape as a malformed log line, one level up:

```go
package logwatch

import (
	"context"
	"io"
	"net/http"
	"sync"
)

// FetchResult is one fetch, as a record. A failed fetch is a result with
// Err set and Status 0, never a reason the whole run stops.
type FetchResult struct {
	URL    string
	Status int
	NBytes int64
	Err    string
}

type indexedResult struct {
	index int
	res   FetchResult
}
```
## Step 1: `internal/logwatch/fetch.go` — part 2: the pool starts
<!-- bite: 1d79804f-6b8e-43b2-baff-1df5c04b8a68 -->

Continued — `FetchAll` validates the limit, sizes the workers, and starts them. Results are buffered for every URL, so a worker can never block putting a result away and the collector's pace never enters the design:

```go

// FetchAll fetches every URL with at most limit requests in flight, and
// returns the results in input order. A limit below 1 is treated as 1.
func FetchAll(ctx context.Context, client *http.Client, urls []string, limit int) []FetchResult {
	if len(urls) == 0 {
		return nil
	}
	if client == nil {
		client = http.DefaultClient
	}
	if limit < 1 {
		limit = 1
	}
	if limit > len(urls) {
		limit = len(urls)
	}
	out := make([]FetchResult, len(urls))
	jobs := make(chan int)
	results := make(chan indexedResult, len(urls))
	var wg sync.WaitGroup
	for range limit {
		wg.Add(1)
```
## Step 1: `internal/logwatch/fetch.go` — part 3: feeding and collecting
<!-- bite: 4ffb11dd-fc33-418d-8b0c-ce3f588589f9 -->

Continued — the producer feeds job indices (not URLs, so results can be filed back into input order), selecting on `ctx.Done()` so a cancelled context stops the feeding; then it closes the jobs channel itself, because the producer is the sender:

```go
		go func() {
			defer wg.Done()
			for i := range jobs {
				results <- indexedResult{index: i, res: fetchOne(ctx, client, urls[i])}
			}
		}()
	}
	go func() {
		wg.Wait()
		close(results)
	}()
feed:
	for i := range urls {
		select {
		case <-ctx.Done():
			break feed
		case jobs <- i:
		}
	}
	close(jobs)
	for r := range results {
		out[r.index] = r.res
```
## Step 1: `internal/logwatch/fetch.go` — part 4: filing by number
<!-- bite: f9c2ae4a-0252-4ea0-bc15-7be11d628fa3 -->

Continued — a coordinator goroutine waited on the `WaitGroup` and closed the results channel (no single worker could know it was last); the collector files each result by its index, and any index never fed — the cancelled-context case — becomes an error result, closing the file:

```go
	}
	for i := range out {
		if out[i].URL == "" && out[i].Status == 0 && out[i].Err == "" {
			out[i] = FetchResult{URL: urls[i], Err: ctx.Err().Error()}
		}
	}
	return out
}

func fetchOne(ctx context.Context, client *http.Client, url string) FetchResult {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return FetchResult{URL: url, Err: err.Error()}
	}
	resp, err := client.Do(req)
	if err != nil {
		return FetchResult{URL: url, Err: err.Error()}
	}
	defer resp.Body.Close()
	n, _ := io.Copy(io.Discard, resp.Body)
	return FetchResult{URL: url, Status: resp.StatusCode, NBytes: n}
}
```

**Done when** you can name, for each of the three channels, who sends, who closes, and why that closer is the only safe one — jobs by the producer, results by the coordinator after `Wait`, and the results buffer sized so no worker waits on the collector.

## Seeing runners and the write
<!-- bite: e6bbddd7-396e-4a18-ba50-d620dd7da4f2 -->

The pool topology and the atomic swap as one picture:

![Logwatch-go bounded fetch and atomic write pictured: a producer feeds indexed jobs to three workers over a jobs channel with at most the limit in flight, results return indexed into a buffered channel closed by a coordinator after the workers finish and are filed back in input order, then the rendered report is written to a temp file in the same directory, synced and renamed over the destination so readers see the old report or the new one](images/go-capstone-pool-atomic.svg)

Read the left half top to bottom: indices in, results filed by index. Read the right half as one motion: temp, sync, close, rename — the destination is touched exactly once, by the rename.

## Step 2: `internal/logwatch/report.go` — part 1: rendering begins
<!-- bite: e96ceea0-ee86-424d-8912-5bdcb327b6a9 -->

Create `report.go`. `Render` builds the same first lines the interim command printed, from the same summary, with `strings.Builder` and `fmt.Fprintf` — and, differing from the interim version, as a returned string the tests can compare byte for byte:

```go
package logwatch

import (
	"fmt"
	"os"
	"path/filepath"
	"slices"
	"strings"
)

// Render builds the deterministic report text: sources in argument
// order, status classes sorted, top paths by (count, path), fetched
// URLs in input order. The same inputs always render the same bytes.
func Render(s *Summary, sources []string, fetched []FetchResult) string {
	var sb strings.Builder
	fmt.Fprintf(&sb, "sources: %s\n", strings.Join(sources, ", "))
	fmt.Fprintf(&sb, "valid lines: %d\n", s.Total)
	fmt.Fprintf(&sb, "malformed lines: %d\n", s.Malformed)
	fmt.Fprintf(&sb, "bytes served: %d\n", s.BytesTotal)
	fmt.Fprintf(&sb, "unique IPs: %d\n", s.UniqueIPs())
```
## Step 2: `internal/logwatch/report.go` — part 2: classes and paths
<!-- bite: d8310e4f-0230-4dba-8a53-a8cafd6a9a0c -->

Continued — status classes sorted by class name, joined on one line; top paths from `TopPaths`, already tie-broken:

```go
	classes := make([]string, 0, len(s.ByStatusClass))
	for class := range s.ByStatusClass {
		classes = append(classes, class)
	}
	slices.Sort(classes)
	parts := make([]string, 0, len(classes))
	for _, class := range classes {
		parts = append(parts, fmt.Sprintf("%s=%d", class, s.ByStatusClass[class]))
	}
	fmt.Fprintf(&sb, "status classes: %s\n", strings.Join(parts, " "))
	sb.WriteString("top paths:\n")
	for _, row := range s.TopPaths(5) {
		fmt.Fprintf(&sb, "%6d  %s\n", row.Count, row.Path)
	}
	if len(fetched) > 0 {
		sb.WriteString("fetched:\n")
		for _, r := range fetched {
			if r.Err != "" {
				fmt.Fprintf(&sb, "ERR %s %s\n", r.Err, r.URL)
			} else {
				fmt.Fprintf(&sb, "%d %d %s\n", r.Status, r.NBytes, r.URL)
```
## Step 2: `internal/logwatch/report.go` — part 3: the fetched section
<!-- bite: e2020525-5b73-4702-91c3-b55e80d451ef -->

Continued — fetched rows in input order, `ERR` rows for failed fetches, and the function closing; then the atomic writer's contract begins: temp file in the *same* directory, removed on any failure before the rename commits:

```go
			}
		}
	}
	return sb.String()
}

// WriteAtomic writes text to a temp file in the same directory, syncs
// and closes it, then renames it over path. A crash before the rename
// leaves the previous file untouched; a crash after it leaves the new
// file whole. Readers see the old report or the new one, never half.
func WriteAtomic(path, text string) error {
	dir := filepath.Dir(path)
	tmp, err := os.CreateTemp(dir, ".logwatch-*")
	if err != nil {
		return fmt.Errorf("creating temp file in %s: %w", dir, err)
	}
	tmpName := tmp.Name()
	committed := false
	defer func() {
		if !committed {
			os.Remove(tmpName)
		}
```
## Step 2: `internal/logwatch/report.go` — part 4: the swap
<!-- bite: 0698d486-71ba-4b69-b155-f4e2860891cc -->

Continued — write, sync, close, rename, and only then marked committed, so the deferred cleanup cannot delete the renamed report:

```go
	}()
	if _, err := tmp.WriteString(text); err != nil {
		tmp.Close()
		return fmt.Errorf("writing temp file: %w", err)
	}
	if err := tmp.Sync(); err != nil {
		tmp.Close()
		return fmt.Errorf("syncing temp file: %w", err)
	}
	if err := tmp.Close(); err != nil {
		return fmt.Errorf("closing temp file: %w", err)
	}
	if err := os.Rename(tmpName, path); err != nil {
		return fmt.Errorf("renaming %s to %s: %w", tmpName, path, err)
	}
	committed = true
	return nil
}
```

**Done when** you can state the two halves of `WriteAtomic`'s promise separately: a crash *before* the rename leaves the previous file untouched (and no temp file after a handled error), and a crash *after* it leaves the new file whole. Power-loss durability beyond process-crash atomicity is not claimed — that needs the directory entry synced too, on some filesystems.

## Step 3: `internal/logwatch/parser_test.go` — part 1: the table
<!-- bite: 0d83cbcc-906e-403e-ac66-4f2a8aa5fb40 -->

Now the tests — written against Capstone 1's behaviour, before any optimisation exists to break them. The parser test is the table-driven shape from [[languages/02-go/11-testing-and-benchmarking|lesson 11]]: seven cases, names that diagnose, `ok` checked before the value:

```go
package logwatch

import "testing"

func TestParseLine(t *testing.T) {
	tests := []struct {
		name string
		line string
		want Entry
		ok   bool
	}{
		{
			name: "valid 200 with bytes",
			line: `203.0.113.7 - frank [10/Oct/2024:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326`,
			want: Entry{IP: "203.0.113.7", Timestamp: "10/Oct/2024:13:55:36 +0000", Method: "GET", Path: "/index.html", Status: 200, NBytes: 2326},
			ok:   true,
		},
		{
			name: "dash bytes count as zero",
			line: `192.0.2.44 - - [10/Oct/2024:13:57:02 +0000] "POST /login HTTP/1.1" 302 -`,
```
## Step 3: `internal/logwatch/parser_test.go` — part 2: the cases continue
<!-- bite: 3e37f7db-7ac2-4795-9165-d92168299750 -->

Continued — the refusals are cases, not afterthoughts: trailing junk, a missing timestamp, plain words, and empty input each assert both halves of the contract (`ok` false *and* the zero `Entry`):

```go
			want: Entry{IP: "192.0.2.44", Timestamp: "10/Oct/2024:13:57:02 +0000", Method: "POST", Path: "/login", Status: 302, NBytes: 0},
			ok:   true,
		},
		{
			name: "valid 404",
			line: `203.0.113.7 - frank [10/Oct/2024:13:56:40 +0000] "GET /missing HTTP/1.1" 404 153`,
			want: Entry{IP: "203.0.113.7", Timestamp: "10/Oct/2024:13:56:40 +0000", Method: "GET", Path: "/missing", Status: 404, NBytes: 153},
			ok:   true,
		},
		{name: "trailing junk is malformed", line: `203.0.113.7 - frank [10/Oct/2024:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326 extra`},
		{name: "missing timestamp is malformed", line: `203.0.113.7 - frank "GET /index.html HTTP/1.1" 200 2326`},
		{name: "plain words are malformed", line: `this line is not a log line`},
		{name: "empty is malformed", line: ``},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, ok := ParseLine(tt.line)
			if ok != tt.ok {
```
## Step 3: `internal/logwatch/parser_test.go` — part 3: the loop closes
<!-- bite: a8df0ad1-d27a-44a3-8cd2-43d14a9cdcfd -->

Continued — one subtest per row, closing the file:

```go
				t.Fatalf("ok = %v, want %v (line %q)", ok, tt.ok, tt.line)
			}
			if tt.ok && got != tt.want {
				t.Errorf("got %+v, want %+v", got, tt.want)
			}
			if !tt.ok && got != (Entry{}) {
				t.Errorf("malformed line returned %+v, want zero Entry", got)
			}
		})
	}
}
```
## Step 3: `internal/logwatch/aggregate_test.go` — part 1: the sample as a string
<!-- bite: b5c3013b-6495-45ed-b669-83d1d1b93494 -->

The aggregator tests fold the same eight sample lines from a `strings.Reader` — the behaviour contract Capstone 3 must not change:

```go
package logwatch

import (
	"reflect"
	"strings"
	"testing"
)

const sampleLog = `203.0.113.7 - frank [10/Oct/2024:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326
198.51.100.9 - - [10/Oct/2024:13:56:01 +0000] "GET /a.css HTTP/1.1" 200 845
203.0.113.7 - frank [10/Oct/2024:13:56:40 +0000] "GET /missing HTTP/1.1" 404 153
192.0.2.44 - - [10/Oct/2024:13:57:02 +0000] "POST /login HTTP/1.1" 302 -
203.0.113.7 - frank [10/Oct/2024:13:57:31 +0000] "GET /index.html HTTP/1.1" 200 2326
this line is not a log line and must be counted, not crash the run
198.51.100.9 - - [10/Oct/2024:13:58:10 +0000] "GET /api/items HTTP/1.1" 500 87
192.0.2.44 - - [10/Oct/2024:13:59:44 +0000] "GET /index.html HTTP/1.1" 200 2326
`

```
## Step 3: `internal/logwatch/aggregate_test.go` — part 2: the totals asserted
<!-- bite: 6fd74f23-858e-4014-8ae7-f69b5d724196 -->

Continued — totals, class map, and the tie order all asserted exactly, because `Render`'s determinism is only as good as this ranking:

```go
func TestSummariseSample(t *testing.T) {
	s, err := SummariseReader(strings.NewReader(sampleLog))
	if err != nil {
		t.Fatalf("SummariseReader: %v", err)
	}
	if s.Total != 7 || s.Malformed != 1 || s.BytesTotal != 8063 || s.UniqueIPs() != 3 {
		t.Errorf("totals = valid %d, malformed %d, bytes %d, ips %d; want 7, 1, 8063, 3",
			s.Total, s.Malformed, s.BytesTotal, s.UniqueIPs())
	}
	wantClasses := map[string]int{"2xx": 4, "3xx": 1, "4xx": 1, "5xx": 1}
	if !reflect.DeepEqual(s.ByStatusClass, wantClasses) {
		t.Errorf("classes = %v, want %v", s.ByStatusClass, wantClasses)
	}
	top := s.TopPaths(5)
	if len(top) != 5 || top[0] != (PathCount{Path: "/index.html", Count: 3}) {
		t.Errorf("top = %v, want /index.html first with count 3", top)
	}
	if top[1].Path != "/a.css" || top[4].Path != "/missing" {
		t.Errorf("tie order = %v, want alphabetical /a.css ... /missing", top)
	}
}

```
## Step 3: `internal/logwatch/aggregate_test.go` — part 3: empty input
<!-- bite: 83958d55-2130-4dc2-8126-6a53621d2572 -->

Continued — empty input folds to zeros with no top paths, the edge the sample never shows:

```go
func TestSummariseEmpty(t *testing.T) {
	s, err := SummariseReader(strings.NewReader(""))
	if err != nil {
		t.Fatalf("SummariseReader(empty): %v", err)
	}
	if s.Total != 0 || s.Malformed != 0 || s.BytesTotal != 0 || s.UniqueIPs() != 0 {
		t.Errorf("empty reader gave %+v, want all zero", s)
	}
	if len(s.TopPaths(5)) != 0 {
		t.Errorf("empty reader gave top paths, want none")
	}
}

```
## Step 3: `internal/logwatch/aggregate_test.go` — part 4: two doors, one fold
<!-- bite: c18c5e24-1d48-4dac-a54f-b552531fc764 -->

Continued — entries folded by hand agree with the reader fold, which is what lets Capstone 3 benchmark `SummariseEntries` and claim it is the same aggregation:

```go
func TestSummariseEntriesMatchesReader(t *testing.T) {
	byReader, err := SummariseReader(strings.NewReader(sampleLog))
	if err != nil {
		t.Fatalf("SummariseReader: %v", err)
	}
	var entries []Entry
	for _, line := range strings.Split(strings.TrimSuffix(sampleLog, "\n"), "\n") {
		if e, ok := ParseLine(line); ok {
			entries = append(entries, e)
		}
	}
	byEntries := SummariseEntries(entries)
	if byEntries.Total != byReader.Total || byEntries.BytesTotal != byReader.BytesTotal ||
		byEntries.UniqueIPs() != byReader.UniqueIPs() ||
		!reflect.DeepEqual(byEntries.ByPath, byReader.ByPath) {
		t.Errorf("entries fold %v/%d/%v/ip %d disagrees with reader fold",
			byEntries.Total, byEntries.BytesTotal, byEntries.ByPath, byEntries.UniqueIPs())
	}
}
```

**Done when** `go test -run TestParseLine\|TestSummarise ./...` (from `logwatch-go/`) passes the parser and aggregator tests against the unchanged Capstone 1 package.

## Step 3: `internal/logwatch/fetch_test.go` — part 1: the stub
<!-- bite: 6bdea836-3d7a-4f5f-816e-e4e32c4d83b9 -->

The fetch tests run against `httptest` — a real HTTP server on `127.0.0.1` with a mux: `/a` answers $200$ with `hello`, everything else $404$ with `nope`:

```go
package logwatch

import (
	"context"
	"fmt"
	"net/http"
	"net/http/httptest"
	"sync/atomic"
	"testing"
	"time"
)

func stubServer(t *testing.T) *httptest.Server {
	t.Helper()
	mux := http.NewServeMux()
	mux.HandleFunc("/a", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprint(w, "hello")
	})
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusNotFound)
		fmt.Fprint(w, "nope")
	})
	srv := httptest.NewServer(mux)
	t.Cleanup(srv.Close)
	return srv
}
```
## Step 3: `internal/logwatch/fetch_test.go` — part 2: order preserved
<!-- bite: b77846af-5f43-442f-ba78-26b734ca3943 -->

Continued — three URLs, three answers, filed back in input order even though the workers finished whenever they finished:

```go

func TestFetchAllPreservesInputOrder(t *testing.T) {
	srv := stubServer(t)
	urls := []string{srv.URL + "/missing", srv.URL + "/a", srv.URL + "/a"}
	got := FetchAll(context.Background(), srv.Client(), urls, 2)
	wantStatus := []int{404, 200, 200}
	wantBytes := []int64{4, 5, 5}
	if len(got) != len(urls) {
		t.Fatalf("got %d results, want %d", len(got), len(urls))
	}
	for i, r := range got {
		if r.Err != "" || r.Status != wantStatus[i] || r.NBytes != wantBytes[i] || r.URL != urls[i] {
			t.Errorf("result %d = %+v, want status %d, bytes %d, url %s, no error",
				i, r, wantStatus[i], wantBytes[i], urls[i])
		}
	}
}

```
## Step 3: `internal/logwatch/fetch_test.go` — part 3: the bound, measured
<!-- bite: d66610cb-ee9e-4d3b-b5f9-8d8419671334 -->

Continued — this handler counts requests in flight with atomics and sleeps $20$ ms, so the test *measures* the peak instead of trusting the pool's reputation. Nine URLs, limit $3$: the peak must never pass $3$:

```go
func TestFetchAllBoundsConcurrency(t *testing.T) {
	var inFlight, peak atomic.Int64
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		now := inFlight.Add(1)
		for {
			old := peak.Load()
			if now <= old || peak.CompareAndSwap(old, now) {
				break
			}
		}
		time.Sleep(20 * time.Millisecond)
		inFlight.Add(-1)
		fmt.Fprint(w, "hello")
	}))
	defer srv.Close()

```
## Step 3: `internal/logwatch/fetch_test.go` — part 4: the bound, asserted
<!-- bite: cd28799a-eb1e-4c53-a801-a5ec6414c49c -->

Continued — every result present and successful, the measured peak within the limit, and the handler provably ran (a peak of $0$ would mean the test tested nothing):

```go
	urls := make([]string, 9)
	for i := range urls {
		urls[i] = srv.URL + "/a"
	}
	got := FetchAll(context.Background(), srv.Client(), urls, 3)
	if len(got) != 9 {
		t.Fatalf("got %d results, want 9", len(got))
	}
	for i, r := range got {
		if r.Status != 200 || r.Err != "" {
			t.Errorf("result %d = %+v, want 200 with no error", i, r)
		}
	}
	if peak.Load() > 3 {
		t.Errorf("peak in flight = %d, want at most the limit 3", peak.Load())
	}
	if peak.Load() == 0 {
		t.Error("peak in flight = 0; the handler never ran")
	}
}

```
## Step 3: `internal/logwatch/fetch_test.go` — part 5: cancellation and emptiness
<!-- bite: 27f1b8e5-f808-48bb-b7eb-a156be000ddf -->

Continued — a pre-cancelled context yields one error result per URL with `Status` $0$, and no URLs yields no results, closing the file:

```go
func TestFetchAllCancelledContext(t *testing.T) {
	srv := stubServer(t)
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	got := FetchAll(ctx, srv.Client(), []string{srv.URL + "/a"}, 2)
	if len(got) != 1 || got[0].Err == "" || got[0].Status != 0 {
		t.Errorf("cancelled fetch = %+v, want one result with Err set and Status 0", got)
	}
}

func TestFetchAllNoURLs(t *testing.T) {
	if got := FetchAll(context.Background(), http.DefaultClient, nil, 3); len(got) != 0 {
		t.Errorf("no URLs gave %v, want no results", got)
	}
}
```
## Step 3: `internal/logwatch/report_test.go` — part 1: exact text
<!-- bite: 91af10ed-f85b-4efc-bbd7-353a68087cd1 -->

The report tests compare rendered text byte for byte — possible only because `Render` is deterministic — including the fetched section built from hand-made results (no network, no stub needed for a pure function):

```go
package logwatch

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestRenderExactText(t *testing.T) {
	s, err := SummariseReader(strings.NewReader(sampleLog))
	if err != nil {
		t.Fatalf("SummariseReader: %v", err)
	}
	fetched := []FetchResult{
		{URL: "http://127.0.0.1/a", Status: 200, NBytes: 5},
		{URL: "http://127.0.0.1/missing", Status: 404, NBytes: 4},
	}
	want := "sources: data/sample.log\n" +
```
## Step 3: `internal/logwatch/report_test.go` — part 2: the expected bytes
<!-- bite: aa51d75c-52de-4383-b1e2-3997068fe53e -->

Continued — the expected report, line by line, then the assertion that renders it:

```go
		"valid lines: 7\n" +
		"malformed lines: 1\n" +
		"bytes served: 8063\n" +
		"unique IPs: 3\n" +
		"status classes: 2xx=4 3xx=1 4xx=1 5xx=1\n" +
		"top paths:\n" +
		"     3  /index.html\n" +
		"     1  /a.css\n" +
		"     1  /api/items\n" +
		"     1  /login\n" +
		"     1  /missing\n" +
		"fetched:\n" +
		"200 5 http://127.0.0.1/a\n" +
		"404 4 http://127.0.0.1/missing\n"
	if got := Render(s, []string{"data/sample.log"}, fetched); got != want {
		t.Errorf("Render mismatch:\ngot  %q\nwant %q", got, want)
	}
}

```
## Step 3: `internal/logwatch/report_test.go` — part 3: no fetches, no section
<!-- bite: e3596b5a-bc9e-48ad-b887-7aaf7c143f9b -->

Continued — with no fetches there is no fetched section, and the head still reads as the interim command's did:

```go
func TestRenderWithoutFetchesHasNoFetchedSection(t *testing.T) {
	s := NewSummary()
	got := Render(s, []string{"empty.log"}, nil)
	if strings.Contains(got, "fetched:") {
		t.Errorf("render with no fetches contains a fetched section:\n%s", got)
	}
	if !strings.HasPrefix(got, "sources: empty.log\nvalid lines: 0\n") {
		t.Errorf("unexpected render head:\n%s", got)
	}
}

func TestWriteAtomicReplacesAndCleansUp(t *testing.T) {
```
## Step 3: `internal/logwatch/report_test.go` — part 4: the atomic write, on disk
<!-- bite: 15f932b0-59ee-4cc6-a02c-4a9a0d2d2fbf -->

Continued — `WriteAtomic` over a seeded file: the new text replaces the old, and the directory afterwards holds exactly one file — the temp file was renamed, not left behind:

```go
	dir := t.TempDir()
	path := filepath.Join(dir, "report.txt")
	if err := os.WriteFile(path, []byte("ORIGINAL"), 0o644); err != nil {
		t.Fatalf("seed file: %v", err)
	}
	if err := WriteAtomic(path, "NEW REPORT\n"); err != nil {
		t.Fatalf("WriteAtomic: %v", err)
	}
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("read back: %v", err)
	}
	if string(data) != "NEW REPORT\n" {
		t.Errorf("report = %q, want the new text", data)
	}
	entries, err := os.ReadDir(dir)
	if err != nil {
		t.Fatalf("ReadDir: %v", err)
	}
	if len(entries) != 1 || entries[0].Name() != "report.txt" {
		t.Errorf("directory holds %v entries, want only report.txt (no temp left)", entries)
	}
}
```
## Step 3: `internal/logwatch/report_test.go` — part 5: failure leaves the destination
<!-- bite: 65299124-11d1-45f5-9b8c-a5ea43e6febd -->

Continued — renaming onto an existing directory must fail, the destination must stand untouched, and no temp file may survive the failure, closing the file:

```go

func TestWriteAtomicFailureLeavesDestination(t *testing.T) {
	dir := t.TempDir()
	destDir := filepath.Join(dir, "report.txt")
	if err := os.Mkdir(destDir, 0o755); err != nil {
		t.Fatalf("seed directory: %v", err)
	}
	if err := WriteAtomic(destDir, "NEW\n"); err == nil {
		t.Fatal("WriteAtomic onto a directory succeeded, want the rename to fail")
	}
	if info, err := os.Stat(destDir); err != nil || !info.IsDir() {
		t.Errorf("destination after failed write: info %v, err %v; want the directory untouched", info, err)
	}
	entries, err := os.ReadDir(dir)
	if err != nil {
		t.Fatalf("ReadDir: %v", err)
	}
	if len(entries) != 1 {
		t.Errorf("failed write left %d entries, want just the destination directory", len(entries))
	}
}
```

**Done when** `go test ./...` from `logwatch-go/` passes all $12$ test functions ($19$ runs including the $7$ parser subtests), and `go test -race ./...` passes the same suite silently — the race run over code that actually starts goroutines, which is the only kind of race run that means anything.

## Step 4: `cmd/logwatch-go/main.go` — part 1: flags
<!-- bite: fc063f71-d588-4ef6-af97-14a1daedad58 -->

Replace the interim `main.go` in full. The repeated `--url` flag is a small `flag.Value` type — the flag package calls `Set` once per occurrence:

```go
package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"net/http"
	"os"
	"strings"
	"time"

	"logwatch/internal/logwatch"
)

// urlList collects a repeated --url flag. flag.Value is the interface
// the flag package calls once per occurrence.
type urlList []string

func (u *urlList) String() string     { return strings.Join(*u, ",") }
func (u *urlList) Set(v string) error { *u = append(*u, v); return nil }

```
## Step 4: `cmd/logwatch-go/main.go` — part 2: parsing
<!-- bite: 4dacefa4-7596-40f1-b1fe-cbcd198f2d35 -->

Continued — `run` parses flags with `ContinueOnError`, refuses zero files, and folds every named file into the one summary, wrapping failures with the file's name:

```go
func run(args []string) error {
	fs := flag.NewFlagSet("logwatch-go", flag.ContinueOnError)
	limit := fs.Int("limit", 3, "maximum concurrent fetches")
	out := fs.String("out", "", "write the report to this file atomically instead of stdout")
	timeout := fs.Duration("timeout", 10*time.Second, "overall timeout for fetching")
	var urls urlList
	fs.Var(&urls, "url", "URL to fetch a summary of; repeat for more")
	if err := fs.Parse(args); err != nil {
		return err
	}
	files := fs.Args()
	if len(files) == 0 {
		return errors.New("name at least one log file")
	}

```
## Step 4: `cmd/logwatch-go/main.go` — part 3: folding
<!-- bite: 38c6cf4f-6dae-4b51-9914-357259d55ae9 -->

Continued — the fold itself, with the close error kept behind a successful read:

```go
	summary := logwatch.NewSummary()
	for _, path := range files {
		f, err := os.Open(path)
		if err != nil {
			return fmt.Errorf("opening %s: %w", path, err)
		}
		err = summary.AddReader(f)
		closeErr := f.Close()
		if err == nil {
			err = closeErr
		}
		if err != nil {
			return fmt.Errorf("reading %s: %w", path, err)
		}
	}

```
## Step 4: `cmd/logwatch-go/main.go` — part 4: fetching and writing
<!-- bite: 6f548cee-941b-4fdd-b520-8a96c25001b6 -->

Continued — one timeout context for all fetches, the render, then stdout or the atomic file:

```go
	ctx, cancel := context.WithTimeout(context.Background(), *timeout)
	defer cancel()
	fetched := logwatch.FetchAll(ctx, http.DefaultClient, urls, *limit)
	text := logwatch.Render(summary, files, fetched)

	if *out == "" {
		fmt.Print(text)
		return nil
	}
	if err := logwatch.WriteAtomic(*out, text); err != nil {
		return fmt.Errorf("writing report: %w", err)
	}
	return nil
}

```
## Step 4: `cmd/logwatch-go/main.go` — part 5: the guard closes
<!-- bite: 05c44a2c-e99d-4204-a689-73b6275aff1f -->

Continued — `main` exits with the banner and status $1$ on any returned error, closing the file:

```go
func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, "logwatch-go:", err)
		os.Exit(1)
	}
}
```

**Done when** `go vet ./...` is clean and `go run ./cmd/logwatch-go --help` (or `-h`) lists the four flags without starting any work.

## Step 5: Run it against a local stub, end to end
<!-- bite: c90124f8-4032-4bd3-ac97-7394781b1afd -->

The tests already prove fetching against a stub in-process. For one manual end-to-end run, stand up the same stub as its own tiny programme **outside** `logwatch-go/` — in a scratch folder such as `/tmp/logwatch-stub/`, deleted when you are done; it is not part of the project:

```go
package main

import (
	"fmt"
	"log"
	"net/http"
)

func main() {
	mux := http.NewServeMux()
	mux.HandleFunc("/a", func(w http.ResponseWriter, r *http.Request) { fmt.Fprint(w, "hello") })
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusNotFound)
		fmt.Fprint(w, "nope")
	})
	log.Fatal(http.ListenAndServe("127.0.0.1:18080", mux))
}
```

## Step 5: Two terminals — the stub and the run
<!-- bite: 94c593f7-57ae-4932-aef8-79b2d6ca1798 -->

Terminal one, from that scratch folder (`go mod init stub` first if it has no module): `go run .` — it serves `/a` ($200$, `hello`) and everything else ($404$, `nope`) on `127.0.0.1:18080`. Terminal two, from `logwatch-go/`:

```bash
go run ./cmd/logwatch-go --url http://127.0.0.1:18080/a --url http://127.0.0.1:18080/missing --limit 2 data/sample.log
```

## Step 5: What it printed
<!-- bite: 199ac9cc-54f3-445f-a868-f203959800f3 -->

What it printed here (same port, same stub, exit $0$):

```text
sources: data/sample.log
valid lines: 7
malformed lines: 1
bytes served: 8063
unique IPs: 3
status classes: 2xx=4 3xx=1 4xx=1 5xx=1
top paths:
     3  /index.html
     1  /a.css
     1  /api/items
     1  /login
     1  /missing
fetched:
200 5 http://127.0.0.1:18080/a
404 4 http://127.0.0.1:18080/missing
```

## Step 5: What to check in the run
<!-- bite: fa3dfcf9-3b71-4f87-9dea-05adb40f73bd -->

Note the fetched lines are in *argument* order (`/a` then `/missing`) although the pool made no such promise — `FetchAll` files by index, which is the promise. The same command with `--out report.txt` wrote this text to `report.txt` and printed nothing; `cat report.txt` showed the identical bytes.

**Done when** your terminal-two run matches your prediction for the totals *and* the fetched order, and `--out` leaves a report file whose contents match the stdout run byte for byte.

## The Go in this lesson
<!-- bite: 42c6bc94-ed7e-4fa5-b68f-379f848c4210 -->

1. **Worker pool over an index channel**: bounded workers, producer-closed jobs, coordinator-closed results, results filed by index so order survives concurrency.
2. **Errors as results**: `FetchResult.Err` carries failures as data; a cancelled context becomes error rows, never a stopped run or a short slice.
3. **Deterministic rendering**: sorted classes, tie-broken paths, input-order fetches — exact-text tests are possible only because the render is a function of its inputs alone.
4. **Atomic write**: `os.CreateTemp` in the destination's directory, `Sync`, `Close`, `os.Rename` — with cleanup deferred behind a committed flag so failure leaves neither a torn file nor a temp litter.
5. **The standard library doubles**: `httptest.NewServer` for the stub, table tests for the parser, atomics in the handler to *measure* the bound — no mocking framework anywhere.

## Common pitfalls and traps
<!-- bite: f51eca9c-40d6-4a71-9ef7-c9a022249280 -->

1. **Closing results from a worker.** No worker knows it is last; the next send panics on a closed channel. A coordinator closes after `Wait` — the fan-in rule from [[languages/02-go/07-concurrency-patterns|lesson 07]], now load-bearing.
2. **Unbuffered results with a slow collector.** Workers block on the results channel and the pool's concurrency quietly becomes the collector's pace. Buffer for the job count, or drain by design.
3. **Trusting arrival order.** Workers finish when they finish. If the output must be in input order, file by index (as here) or sort — never hope.
4. **Writing the report with `os.WriteFile` directly.** The destination is truncated at open, so a crash mid-write leaves neither old nor new. Temp in the same directory, then rename.
5. **A race run that never races.** `go test -race` on a suite whose tests start no goroutines proves nothing about concurrency. The fetch tests start real goroutines against a real local server — that is what makes the `-race` pass meaningful.

## Check your understanding
<!-- bite: 9581d99f-9aab-4720-9117-7d13aaffe2d8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="88ad9093" -->
   `FetchAll` is called with $9$ URLs and limit $3$. What is the peak number of requests in flight, at most?

   - [ ] $9$ — one per URL
   - [x] $3$ — the worker count bounds it
   - [ ] Unbounded until the results channel fills

   <details><summary>Answer</summary>

   $3$. Three workers range over the jobs channel; each holds at most one request at a time. The bound test measures the peak with atomic counters in the handler rather than trusting this reasoning.

   </details>

2. <!-- q: exact id="32e9c992" answer="3" -->
   The pool has $3$ workers and the jobs channel is closed after $9$ indices are fed. Each index is taken by exactly one worker. How many fetches happen in total?

   <details><summary>Answer</summary>

   $\text{fetches} = 9$ (one per index fed, put the values in)

   $9$ — the limit bounds how many run *at once*, not how many run; the workers take turns until the close drains the channel.

   </details>

3. <!-- q: gap id="bc580e1c" answers="Rename|os.Rename|rename" -->
   `WriteAtomic` commits by calling `os.___` to move the synced temp file over the destination.

   <details><summary>Answer</summary>

   `Rename`. Within one directory it is a single filesystem step, which is the whole atomicity claim; the temp file must therefore live in the destination's directory.

   </details>

4. <!-- q: mcq id="c815a109" -->
   A clean `go test -race ./...` run on a suite whose tests never start a goroutine proves what about the programme's concurrency?

   - [x] Nothing — the detector only reports on paths that actually execute
   - [ ] That the programme is race-free
   - [ ] That races would have been reported if any existed

   <details><summary>Answer</summary>

   Nothing. The detector instruments accesses it sees run; concurrency that never happened in the test was never checked. Here the fetch tests start real goroutines, which is what gives this lesson's `-race` pass its meaning.

   </details>

5. <!-- q: open id="ed73dee9" -->
   Your `--out report.txt` run is killed (`kill -9`) halfway through writing. A colleague then reads `report.txt`. What do they see, and why — in one breath each for before and after the rename?

   <details><summary>Answer</summary>

   Model answer: before the rename, the previous whole report (the temp file is a different name, and an unhandled kill may leave it as litter, but the destination was never touched); after the rename, the new whole report (the rename is one filesystem step, and the temp was synced and closed before it). The half-written state exists only in the temp file, which no reader opens.

   </details>

6. <!-- q: mcq id="4ac82334" -->
   Why does `FetchAll` feed job *indices* over the channel instead of the URL strings themselves?

   - [ ] Strings are too large for a channel
   - [x] Results can be filed back into input order by index, whatever order workers finish in
   - [ ] URLs cannot be sent on channels

   <details><summary>Answer</summary>

   The second. That number is the filing number on the slip: the collector places each result at its input position, so the report's fetched order is the argument order — a promise the test asserts — instead of scheduling order.

   </details>

## Check your understanding: worked problems
<!-- bite: f850d682-5fe9-4a48-b02e-3bec46f2dae1 -->

1. <!-- q: exact id="37631032" answer="2" -->
   A pool with limit $2$ fetches $5$ URLs through an `httptest` stub whose bodies are $5$ bytes each. The handler's peak in-flight counter reads $2$. How many results does `FetchAll` return?

   <details><summary>Answer</summary>

   $\text{results} = 5$ (one per URL, in input order)

   $5$ — the peak ($2$) bounds concurrency, not count; every index fed produces exactly one filed result.

   </details>

2. <!-- q: exact id="6a40a9e9" answer="200" -->
   The stub answers `GET /a` with status $200$ and body `hello` ($5$ bytes), and everything else with $404$ and `nope` ($4$ bytes). A run fetches `/a`, `/missing`, `/a` in that argument order. Type the status of the third result.

   <details><summary>Answer</summary>

   $\text{third} = 200$ (the third URL is `/a` again, filed by index)

   $200$ — argument order, not completion order, decides the filing.

   </details>

3. <!-- q: gap id="8e199582" answers="coordinator" -->
   Many workers send into the results channel. The channel is closed by a ___ goroutine after its `WaitGroup` drains.

   <details><summary>Answer</summary>

   A coordinator. No single worker knows it sent the last value, so closing is assigned to the one goroutine whose whole job is waiting for all of them.

   </details>

4. <!-- q: open id="3f99951f" -->
   A colleague buffers the results channel at $0$ and collects results only after feeding all jobs from the same goroutine that feeds. The pool has $3$ workers and $9$ jobs. Predict, with reasons, whether this deadlocks, and name the one-line change that removes the risk.

   <details><summary>Answer</summary>

   Model answer: it deadlocks. The feeder blocks sending job index $4$ because all $3$ workers are blocked sending results into an unbuffered channel nobody drains until feeding ends — a cycle with no exit. Buffering results for all $9$ jobs (or collecting in a separate goroutine) breaks the cycle: workers can always put a result away while the feeder runs.

   </details>

## Practice — independent task
<!-- bite: 524ea3c4-2d17-426c-9f39-c367a673f23a -->

In your `logwatch-go/`:

1. Predict, before running, the fetched lines of `go run ./cmd/logwatch-go --limit 1 --url <stub>/missing --url <stub>/a data/sample.log` against your Step 5 stub: which line prints first, and does the limit change anything besides timing? Write the prediction down.
2. Run it (stub still up from Step 5; restart it there if you stopped it), then run the same command with `--limit 2` and diff the two outputs.

**Done when** both runs print identical reports with `/missing` (404) before `/a` (200) — the limit changed concurrency, never order — and your written prediction matches before you look at the diff.

## Your project so far
<!-- bite: 3dcbd5f9-0e04-4ca4-86f9-3d8a0d12c7b9 -->

```text
menu/
├── cmd/menu/main.go          ← lessons 12–13 (unchanged by the capstone)
└── internal/menu/            ← lesson 12 package plus lesson 13 report.go (unchanged)
menu-experiments/             ← lessons 02–13 standalone programmes (unchanged)
logwatch-go/
├── go.mod                    ← capstone 1: module logwatch
├── SPEC.md                   ← capstone 1: the written contract (v2 now built)
├── data/sample.log           ← capstone 1: eight-line fixture
├── cmd/logwatch-go/
│   └── main.go               ← capstone 2: flags, fold, fetch, render, atomic write
└── internal/logwatch/
    ├── parser.go             ← capstone 1: CLF pattern, Entry, ParseLine (unchanged)
    ├── aggregate.go          ← capstone 1: one-pass Summary, list-scan IPs (unchanged here)
    ├── fetch.go              ← capstone 2: bounded FetchAll, results in input order
    ├── report.go             ← capstone 2: Render + WriteAtomic
    ├── parser_test.go        ← capstone 2: table-driven ParseLine (7 cases)
    ├── aggregate_test.go     ← capstone 2: sample totals, empty, entries-match
    ├── fetch_test.go         ← capstone 2: httptest stub, measured bound, cancelled ctx
    └── report_test.go        ← capstone 2: exact render text, atomic write on disk
```

## Tradeoffs, limits and extensions
<!-- bite: 6cc99cbd-5324-4ea2-80a0-948627bfbbfb -->

The pool buys a promised bound and pays with a coordinator goroutine and an indexed-results buffer sized by the job count — right for named-URL summaries, wrong for streaming millions of fetches, where a results channel drained concurrently would replace the buffer. `FetchAll` files results in input order by holding the whole result slice; the alternative — streaming results as they finish — is faster to first output and useless for a report that must read in argument order. `WriteAtomic` claims process-crash atomicity, not power-loss durability: syncing the temp file covers the file's contents, and on some filesystems the directory entry needs its own sync for the rename itself to survive a power cut — stated, not measured, in this lesson. The stub on `127.0.0.1:18080` is a manual convenience only; everything the suite proves runs in-process under `httptest`.

## Before moving on
<!-- bite: a071292b-ceda-4d88-9df7-a21ca62c87b2 -->

The programme now does everything its spec promised: it parses without crashing, aggregates in one pass, fetches with a measured bound, renders deterministically, writes atomically, and proves each claim with a test — $12$ test functions green, race detector silent over goroutines that really ran. What remains unmeasured is everything the tests deliberately do not claim: how expensive the list-scan IP check actually is at log scale, in nanoseconds and in allocations.

**Done when** `go test ./...` and `go test -race ./...` both pass in your `logwatch-go/`, the Step 5 stub run matches your prediction, and you can state the peak-concurrency claim your suite proves.

**Next:** [[languages/02-go/16-capstone-3-benchmarks-and-shipping|16 — Capstone 3: Benchmarks and Shipping]]. Build the workload that can feel the list scan's flaw, benchmark scan against map with `-benchmem`, swap the representation with the tests unchanged, and ship a clean copy.

## Related
<!-- bite: f92849fb-d561-40a0-902c-e1f99f1fd27d -->

- [[languages/02-go/07-concurrency-patterns|Concurrency Patterns]] — the pool, the coordinator close, the race detector
- [[languages/02-go/08-context|Context]] — cancellation threaded through every fetch
- [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]] — tables, fakes, `httptest`
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: ecbc5353-4337-4c5f-b979-0d0d08e2fca5 -->

- **Run-verified:** the complete programme at this stage — Capstone 1's parser and list-scan aggregator with this lesson's `fetch.go`, `report.go`, four test files and full `main.go` — was built first in scratch as its own module and run on this machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only: `go vet ./...` clean, `go test ./...` passing $12$ test functions ($19$ runs including the $7$ parser subtests), and `go test -race ./...` passing the same suite. The Step 5 end-to-end run against the printed local stub on `127.0.0.1:18080` printed the fetched lines shown (`200`/$5$ bytes, $404$/$4$ bytes, in argument order) with exit $0$, and the `--out` run wrote the identical text to the report file. The stub programme itself lives outside the project tree in a scratch folder and is not part of the extraction check in Capstone 3. Lesson files are printed in parts from the scratch files that ran; the final capstone lesson reports the independent re-extraction check over the finished programme.
- **Level:** Intermediate → Advanced. **Covers:** Capstone part 2 of 3 — bounded concurrent fetching over channels, deterministic rendering, atomic report writing, full test suite with a measured concurrency bound.
- **Reported, not run:** any non-local URL — every fetch here targeted `127.0.0.1` or an `httptest` stub, by design — plus real-network latency, TLS behaviour, and power-loss durability beyond process-crash atomicity.

*Source: [reference] — built for this course Dec 2026 on the standard library only (`net/http/httptest` for tests).*
