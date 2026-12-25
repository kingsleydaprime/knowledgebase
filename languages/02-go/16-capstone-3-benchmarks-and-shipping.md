---
id: 2bb0c00c-0df5-461a-9f61-26e47c00aa04
---

# Capstone 3: Benchmarks and Shipping

**Shipping logwatch-go means measuring its one deliberate flaw, swapping a list scan for a map set, and proving the swap with unchanged tests.**

## Before you start
<!-- bite: f90a77c8-6837-403c-b7a4-3562feb3de34 -->

You need the complete Capstone 2 programme from [[languages/02-go/15-capstone-2-concurrency-tests-and-atomic-reports|15 — Capstone 2]]: suite green under `go test` and `go test -race`, fetching against the stub, report written atomically. You should be able to run a benchmark with `-benchmem` and sink its result from [[languages/02-go/11-testing-and-benchmarking|11 — Testing and Benchmarking]], and state [[languages/02-go/13-performance-and-runtime|lesson 13]]'s order — equivalence first, allocations first, measure before tuning — from [[languages/02-go/13-performance-and-runtime|13 — Performance and the Runtime]].

After this lesson you will be able to:

1. Build a stated workload ($60{,}000$ entries, $2{,}000$ unique IPs, $20$ paths) that can feel the list scan's cost.
2. Benchmark list-scan against map-set aggregation under `-benchmem`, reading allocations before nanoseconds over three runs.
3. Swap the representation in `aggregate.go` with every test unchanged, matching test included.
4. Ship it: README, then a clean copy in a fresh folder that tests, races and runs end to end.

Study route: build the workload and the before-copy first, predict the pair's ordering in writing, then run the benchmarks and check the prediction. Only then swap the representation. The suite is the contract throughout: if a test changes, the swap is wrong.

## What shipping means here
<!-- bite: 6f26b32c-c5d0-434a-ba80-62ad6b82143b -->

A programme that passes its tests is finished behaving; shipping asks whether it is finished *costing*. Capstone 1 left the unique-IP check as a list scan on purpose, with the algorithm's shape — every entry walks the seen list from the start — written down where everyone could see it. At eight sample lines that costs nothing. At log scale it costs whatever the product of entries and uniques says it costs. This lesson builds the workload that makes that product felt, measures both shapes under `-benchmem`, swaps in the map set the [[languages/02-go/13-performance-and-runtime|lesson 13]] list would reach for, and proves — with the unchanged suite — that behaviour did not move. Then a README, and a clean copy run as a stranger would run it.

## Think of it like this
<!-- bite: 0e552552-db0e-4968-ab15-8229a5bb3c84 -->

Think of checking a set of scales before trusting them at the market. You do not argue about the scales; you put known weights on them — a $1$ kg weight, then a $10$ kg weight — and read what the needle says, twice, because one reading is weather. If the needle then says the sack is lighter after you change how you pack it, you believe the *difference between readings on the same scales*, not either reading alone.

**Where the analogy stops working.** Scales read the same in every market; benchmarks read differently on every machine, every minute. So here the claim is never "the map is $18\times$ faster" — it is "on this stated workload, on this machine, over three runs, the map's allocations and bytes and time sat below the scan's, every time". The workload and the runs are part of the claim.

## Where we stopped
<!-- bite: fd896e77-a108-4e47-ad9c-cc0aa53a526c -->

`logwatch-go/` holds the complete Capstone 2 programme: parser, list-scan aggregator, bounded fetcher, deterministic renderer, atomic writer, full command, and the $12$-function suite passing under `go test` and `go test -race`, with the stub run matched. Nothing in it has been measured at scale. This lesson adds one test file — the workload, the before-copy, the benchmark pair and their equality test — swaps one field and one branch in `aggregate.go`, writes the README, and ships a clean copy. `menu/` is again untouched: the optimisation order it learned in [[languages/02-go/13-performance-and-runtime|lesson 13]] is being *applied* here, in a programme that now owns the consequences.

## Terms used in this lesson
<!-- bite: 3f3fae63-d440-4754-ab9d-b683515dc1c7 -->

1. **Workload**: The stated input a benchmark measures over — here $60{,}000$ entries over $2{,}000$ unique IPs and $20$ paths. A speedup without its workload attached is not a claim.
2. **Before-copy**: The old implementation kept beside the new one for measurement only — here the list scan living in `bench_test.go` after the swap, so the pair can run in one command.
3. **`allocs/op` and `B/op`**: The allocation count and bytes per benchmark operation, from `-benchmem`. In these runs they held still across repetitions while nanoseconds wobbled — allocations are read first.
4. **Equality gate**: A test asserting the before-copy and the production fold agree on totals, bytes, classes, paths and uniques — the swap is allowed only through it.

## Step 1: `internal/logwatch/bench_test.go` — part 1: build the workload
<!-- bite: 5dc1ce31-0526-407f-8c95-a7622651f5ae -->

Create `internal/logwatch/bench_test.go`. The workload is built deterministically — entry $i$ takes IP number $i \bmod 2000$, path $i \bmod 20$, statuses cycling $200, 200, 404, 301, 500$ — and built *before* any timer starts, because a benchmark that includes its own setup measures the setup:

```go
package logwatch

import (
	"fmt"
	"reflect"
	"strconv"
	"testing"
)

// workloadEntries builds the stated benchmark workload: n entries over
// uniques distinct IPs, 20 paths, statuses cycling 200, 200, 404, 301, 500.
// Building happens before the timer starts in every benchmark below.
func workloadEntries(n, uniques int) []Entry {
	statuses := []int{200, 200, 404, 301, 500}
	entries := make([]Entry, 0, n)
	for i := range n {
		ipNum := i % uniques
```
## Step 1: `internal/logwatch/bench_test.go` — part 2: the workload closes
<!-- bite: a9046dfc-d004-4050-9b3d-21cc9197bbe5 -->

Continued — the entry construction closes. Before running anything, write your prediction: with $60{,}000$ entries and a scan that walks up to $2{,}000$ seen IPs per entry, which shape wins, by roughly what kind of margin, and in which column — nanoseconds, bytes, or allocations — do you expect the clearest difference?

```go
		entries = append(entries, Entry{
			IP:     fmt.Sprintf("10.%d.%d.%d", ipNum/65536, (ipNum/256)%256, ipNum%256),
			Path:   fmt.Sprintf("/p%d", i%20),
			Status: statuses[i%len(statuses)],
			NBytes: i % 1000,
		})
	}
	return entries
}

```

**Done when** the workload builder exists and your written prediction names the workload ($60{,}000$ / $2{,}000$ / $20$) and the column you expect to carry the claim.

## Step 2: `internal/logwatch/bench_test.go` — part 3: the before-copy, first half
<!-- bite: 9e927439-6a3b-4508-99fe-90dec7c2641f -->

The [[languages/02-go/14-capstone-1-the-spec-and-the-parser|lesson 14]] scan, kept in the test file where benchmarks live. It is the same fold as `Summary.Add` except the unique-IP check — and the costs of that swap are stated in its comment, including the $2{,}000$ map inserts at the end that make its returned `Summary` valid:

```go
// summariseScan is the lesson 14 before-copy, kept only in this test
// file: the same fold as Summary.Add, except the unique-IP check scans
// a []string from the start on every entry. The seen map is filled from
// the slice at the end (uniques inserts) so the returned Summary is
// valid; that cost is part of what the pair below measures.
func summariseScan(entries []Entry) *Summary {
	s := &Summary{
		ByStatusClass: make(map[string]int),
		ByPath:        make(map[string]int),
		seen:          make(map[string]struct{}),
	}
	var seenList []string
	for _, e := range entries {
		s.Total++
		s.BytesTotal += e.NBytes
		s.ByStatusClass[strconv.Itoa(e.Status/100)+"xx"]++
		s.ByPath[e.Path]++
```
## Step 2: `internal/logwatch/bench_test.go` — part 4: the before-copy closes
<!-- bite: ba49c7db-3a76-4984-ab18-78bbfa5a7b4c -->

Continued — the scan, the append on a miss, and the closing map fill. Nothing else in the fold differs from production: same class strings, same counters, same sinks:

```go
		found := false
		for _, ip := range seenList {
			if ip == e.IP {
				found = true
				break
			}
		}
		if !found {
			seenList = append(seenList, e.IP)
		}
	}
	for _, ip := range seenList {
		s.seen[ip] = struct{}{}
	}
	return s
}

```
## Step 2: `internal/logwatch/bench_test.go` — part 5: the pair, sunk
<!-- bite: 4d67564a-191b-4034-aa48-99f59b9495e3 -->

Continued — both benchmarks assign into a package-level sink, so the compiler cannot prove the work dead and skip it; the timer resets after construction in each:

```go
var benchSink *Summary

func BenchmarkSummariseScan(b *testing.B) {
	entries := workloadEntries(60000, 2000)
	b.ResetTimer()
	for b.Loop() {
		benchSink = summariseScan(entries)
	}
}

func BenchmarkSummariseMap(b *testing.B) {
	entries := workloadEntries(60000, 2000)
	b.ResetTimer()
	for b.Loop() {
		benchSink = SummariseEntries(entries)
	}
}

```
## Step 2: `internal/logwatch/bench_test.go` — part 6: the equality gate
<!-- bite: 991328ac-3449-4811-a87a-c772d7e23aa8 -->

Continued — and the gate the swap must pass: on a smaller workload ($5{,}000$ entries, $300$ uniques), the before-copy and the production fold must agree on everything the summary reports:

```go
func TestSummariseScanMatchesMap(t *testing.T) {
	entries := workloadEntries(5000, 300)
	scan := summariseScan(entries)
	mapped := SummariseEntries(entries)
	if scan.Total != mapped.Total || scan.BytesTotal != mapped.BytesTotal ||
		scan.UniqueIPs() != mapped.UniqueIPs() ||
		!reflect.DeepEqual(scan.ByPath, mapped.ByPath) ||
		!reflect.DeepEqual(scan.ByStatusClass, mapped.ByStatusClass) {
		t.Errorf("scan probe disagrees with production fold: scan %d/%d/ips %d, map %d/%d/ips %d",
			scan.Total, scan.BytesTotal, scan.UniqueIPs(),
			mapped.Total, mapped.BytesTotal, mapped.UniqueIPs())
	}
}
```

**Done when** `go test -run TestSummariseScanMatchesMap ./...` passes *before* the swap — the before-copy is proven a faithful copy of the current (scan) behaviour, so the pair measures the representation and nothing else. (In this build it passes both before and after the swap, which is the point of a gate.)

## Step 2: Run the pair — three runs, allocations first
<!-- bite: b26ca6c9-79f2-457c-9f52-0fc3b14798a5 -->

From `logwatch-go/`:

```bash
go test -run '^$' -bench='Summarise(Scan|Map)' -benchmem -benchtime=1s -count=3 ./internal/logwatch/
```

Recorded here (`go1.26.10-X:nodwarf5 linux/amd64` during the capstone build; the run's own header named the machine):

```text
BenchmarkSummariseScan-8   	      10	 109377757 ns/op	  512849 B/op	   60052 allocs/op
BenchmarkSummariseScan-8   	      10	 106048737 ns/op	  512851 B/op	   60052 allocs/op
BenchmarkSummariseScan-8   	      10	 105389796 ns/op	  512851 B/op	   60052 allocs/op
BenchmarkSummariseMap-8    	     208	   5718311 ns/op	  412178 B/op	   60041 allocs/op
BenchmarkSummariseMap-8    	     210	   5679410 ns/op	  412177 B/op	   60041 allocs/op
BenchmarkSummariseMap-8    	     208	   5719402 ns/op	  412177 B/op	   60041 allocs/op
```

## Step 2: Reading the pair — allocations first
<!-- bite: 02c81465-44cf-4a15-ba1e-d1d661746076 -->

Read it the [[languages/02-go/13-performance-and-runtime|lesson 13]] way, in this order. Allocations first: $60052$ against $60041$ per operation, identical in all three runs of each shape — essentially tied, because both folds allocate one status-class string per entry ($60000$ of the total) and the scan's slice growth adds only its $11$. ## Step 2: Reading the pair — bytes and nanoseconds
<!-- bite: 0de29593-157b-4a32-b9ae-760303fdd65f -->

Bytes next: $512849$–$512851$ against $412177$–$412178$ B/op, map below scan in every run. Nanoseconds last, because they wobble: scan $105$–$109$ ms/op, map $5.68$–$5.72$ ms/op, map below scan in every pairing recorded. So the portable claims, workload attached, are the three inequalities — map bytes $<$ scan bytes, map allocs $<$ scan allocs (by $11$), map ns/op $<$ scan ns/op — true in all three recorded runs on $60{,}000$ entries over $2{,}000$ unique IPs. No exact ratio is promised: another machine, another run, another minute moves the digits while the orderings are what the next reader re-measures.

**Done when** your three runs print the same orderings (digits will differ; orderings should not), and your written prediction from Step 1 is checked against them — column by column.

## Seeing the measured pair
<!-- bite: 9bac1876-4bc9-46d8-ad46-21b6f09e4a2a -->

The recorded pair drawn to scale — nanoseconds on the long bars, bytes on the short ones, from the first recorded run of the three above:

![Measured benchmark bars from the capstone runs: list scan at 109377757 nanoseconds and 512849 bytes per operation against map at 5718311 nanoseconds and 412178 bytes per operation over 60000 entries and 2000 unique IPs, bars drawn proportional to the recorded first-run values, with allocations 60052 against 60041 in text](images/go-capstone-bench-bars.svg)

The picture is measured, not modelled: bar lengths are the recorded first-run values, and the allocation tie is in the labels because a bar for $60041$ against $60052$ would be invisible. That invisibility *is* the finding — the win was never in the allocation count.

## Step 3: `internal/logwatch/aggregate.go` — part 1: swap the representation, the type
<!-- bite: 11140d87-ac2a-44ae-8b3d-2fa6bb5f2fb8 -->

Now the swap, and only the swap: `seenIPs []string` becomes `seen map[string]struct{}`, the linear scan in `Add` becomes one map probe, and `NewSummary` makes the set. Everything else — the streaming reader, the ranking, the counters — is byte-for-byte the same logic (the `SummariseEntries` comment now says who uses it, which is why those lines differ). Replace `internal/logwatch/aggregate.go` with this file, printed in parts:

```go
package logwatch

import (
	"bufio"
	"io"
	"slices"
	"strconv"
)

// PathCount is one row of the top-paths ranking.
type PathCount struct {
	Path  string
	Count int
}

```
## Step 3: `internal/logwatch/aggregate.go` — part 2: the set is made
<!-- bite: f6ff6cba-3f50-4e87-8470-3a92ec36ec9d -->

Continued — the summary field is now the set, the constructor makes it, and `UniqueIPs` is its length:

```go
// Summary holds the running totals. One Summary folds any number of
// readers, one line at a time, without keeping the entries themselves.
type Summary struct {
	Total         int
	Malformed     int
	BytesTotal    int
	ByStatusClass map[string]int
	ByPath        map[string]int
	seen          map[string]struct{}
}

// NewSummary returns a Summary ready to fold into.
func NewSummary() *Summary {
	return &Summary{
		ByStatusClass: make(map[string]int),
		ByPath:        make(map[string]int),
		seen:          make(map[string]struct{}),
	}
}

```
## Step 3: `internal/logwatch/aggregate.go` — part 3: one probe instead of a scan
<!-- bite: 4eb3f604-aed7-4c8d-86f4-8e89f083b3a1 -->

Continued — `Add`'s last step is now a single probe: present, keep; absent, insert. The per-entry work no longer grows with the number of unique IPs:

```go
// UniqueIPs reports how many distinct hosts were seen.
func (s *Summary) UniqueIPs() int { return len(s.seen) }

// Add folds one parsed line into the totals. ok is false for a malformed
// line, which increments Malformed and nothing else.
func (s *Summary) Add(e Entry, ok bool) {
	if !ok {
		s.Malformed++
		return
	}
	s.Total++
	s.BytesTotal += e.NBytes
	s.ByStatusClass[strconv.Itoa(e.Status/100)+"xx"]++
	s.ByPath[e.Path]++
	if _, present := s.seen[e.IP]; !present {
		s.seen[e.IP] = struct{}{}
	}
}

```
## Step 3: `internal/logwatch/aggregate.go` — part 4: the stream is unchanged
<!-- bite: 0ce01bd2-118e-41d8-9977-c4489758668d -->

Continued — `AddReader` and `SummariseReader` exactly as Capstone 1 built them:

```go
// AddReader streams r line by line into the Summary. The scanner buffer
// is raised past the 64KiB default token limit, because log lines win
// no prize for shortness.
func (s *Summary) AddReader(r io.Reader) error {
	scanner := bufio.NewScanner(r)
	scanner.Buffer(make([]byte, 0, 64*1024), 1024*1024)
	for scanner.Scan() {
		e, ok := ParseLine(scanner.Text())
		s.Add(e, ok)
	}
	return scanner.Err()
}

// SummariseReader folds one reader into a fresh Summary.
func SummariseReader(r io.Reader) (*Summary, error) {
	s := NewSummary()
	if err := s.AddReader(r); err != nil {
		return nil, err
	}
	return s, nil
}

```
## Step 3: `internal/logwatch/aggregate.go` — part 5: folding entries
<!-- bite: f15b9849-3eab-4764-80fd-36fa0bf9bc9a -->

Continued — `SummariseEntries`, the fold the benchmarks measure, now over the set:

```go
// SummariseEntries folds already-parsed entries into a fresh Summary.
// The benchmarks use it, because they measure aggregation, not parsing.
func SummariseEntries(entries []Entry) *Summary {
	s := NewSummary()
	for _, e := range entries {
		s.Add(e, true)
	}
	return s
}

// TopPaths ranks paths by count, ties broken by path, so the printed
// order is the same on every run.
func (s *Summary) TopPaths(limit int) []PathCount {
	ranked := make([]PathCount, 0, len(s.ByPath))
	for path, count := range s.ByPath {
		ranked = append(ranked, PathCount{Path: path, Count: count})
	}
	slices.SortFunc(ranked, func(a, b PathCount) int {
		if a.Count != b.Count {
			return b.Count - a.Count
		}
		if a.Path < b.Path {
```
## Step 3: `internal/logwatch/aggregate.go` — part 6: the ranking closes the file
<!-- bite: 21ec6f12-6aa8-4e1c-8864-77cd3b12ee6c -->

Continued — `TopPaths`, unchanged, closing the file:

```go
			return -1
		}
		if a.Path > b.Path {
			return 1
		}
		return 0
	})
	if limit >= 0 && len(ranked) > limit {
		ranked = ranked[:limit]
	}
	return ranked
}
```

**Done when** `go test ./...` passes every test from Capstone 2 unchanged — including the exact-text render test and the equality gate — and `go vet ./...` is clean. If any test needed editing, the swap changed behaviour, and the swap is wrong.

## Step 3: Measure again — the pair, and the next residue
<!-- bite: 035cf08e-25c9-4f75-bad6-910298ad9d50 -->

Re-run the Step 2 command. In this build the pair runs in one command by construction (the before-copy lives in `bench_test.go`), so "again" *is* the three runs above — the scan column after the swap is the probe's, the map column is production's, and the equality gate between them passed in the same `go test` run. That is the honest shape of this optimisation: one measurement event, three repetitions, tests unchanged on both sides of it.

One residue the pair exposes, stated rather than optimised: $60041$ allocations is $60000$ status-class strings plus the counters — one `strconv.Itoa` allocation per entry, in both shapes. Interning the five class strings (`"0xx"` … `"5xx"`) would remove most of it, and [[languages/02-go/13-performance-and-runtime|lesson 13]]'s order says that is now the measured next step *if* this programme ever profiles hot. It is left undone here on purpose: the lesson's one measured pass was scan-against-map, and a second speculative pass without a profile would break the discipline the lesson teaches.

**Done when** your re-run prints map below scan in bytes and nanoseconds on your machine, and you can name the $60000$-allocation residue and why neither shape escapes it.

## Step 4: `README.md` — part 1: what it is and how to run it
<!-- bite: 8234bfca-ebdd-4f8d-91c1-db4c8a668018 -->

Create `README.md` at the project root — the stranger's door. Commands are indented code in the file itself, so the lesson can print it verbatim:

```text
# logwatch-go

A small standard-library-only Go command line programme: it reads web
access logs in Common Log Format, aggregates them in one streaming pass,
optionally fetches short summaries of URLs you name with bounded
concurrency, and prints a deterministic report — or writes it atomically
so a crash cannot leave a half-written file.

## Run

    go run ./cmd/logwatch-go data/sample.log
    go run ./cmd/logwatch-go --url http://127.0.0.1:18080/a --limit 2 data/sample.log
    go run ./cmd/logwatch-go --out report.txt data/sample.log

Flags: `--limit` caps concurrent fetches (default 3), `--url` repeats
for more URLs, `--timeout` bounds the fetching overall (default 10s),
`--out` writes the report atomically instead of printing it.

## Test
```
## Step 4: `README.md` — part 2: tests and layout
<!-- bite: 13302657-f09c-4bb4-a030-d3b9a242cc33 -->

Continued — how to test (including the race run and the benchmark pair), then the layout, closing the file:

```text

    go test ./...
    go test -race ./...
    go test -run '^$' -bench='Summarise(Scan|Map)' -benchmem ./internal/logwatch/

## Layout

- `cmd/logwatch-go/main.go` — flags, file opening, exit codes
- `internal/logwatch/parser.go` — CLF line parsing (`Entry`, `ParseLine`)
- `internal/logwatch/aggregate.go` — one-pass `Summary` folding
- `internal/logwatch/fetch.go` — bounded concurrent fetching, input order
- `internal/logwatch/report.go` — deterministic `Render`, `WriteAtomic`
- `data/sample.log` — the eight-line fixture from Capstone 1
- `bench_test.go` — the list-scan before-copy and the scan/map pair

Standard library only. No external network is needed: the tests fetch
from `httptest` stubs on `127.0.0.1`.
```

**Done when** a reader who never saw the lessons can run, test and navigate the programme from the README alone.

## Step 5: Ship it — run it from a clean copy
<!-- bite: 2ead59fa-d389-4cd4-9882-c1a5509e8873 -->

Copy the whole `logwatch-go/` folder to a fresh location (a new name, outside your working tree), and from that copy — as a user, not as the author — run the three commands the README promises:

```bash
go test ./...
go test -race ./...
go run ./cmd/logwatch-go data/sample.log
```

**Done when** the clean copy's suite passes (race run included) and its sample run prints the Capstone 1 totals — the shipped programme needs nothing from the folder it was copied out of.

## The Go in this lesson
<!-- bite: b4bda96f-a45f-428b-919b-521a494a9a38 -->

1. **Workload before benchmark**: $60{,}000$ entries, $2{,}000$ uniques, $20$ paths, built deterministically before the timer — the claim travels with its workload or it does not travel.
2. **Allocations first, repetitions always**: `-benchmem` with `-count=3`; allocation counts held still ($60052$ / $60041$) while nanoseconds wobbled — read the stable column first.
3. **The representation swap**: `[]string` scan to `map[string]struct{}` set — one probe per entry instead of a walk that grows with uniques — with the equality gate proving behaviour unchanged.
4. **Measured claims as inequalities**: map $< $ scan in bytes and nanoseconds on the stated workload in every recorded run; digits dated, orderings portable.
5. **Ship as a stranger**: README, then a clean copy exercised with only the README's commands.

## Common pitfalls and traps
<!-- bite: 1f1dee1e-7c6f-4afa-a052-b36024ff1bfc -->

1. **Benchmarking a workload that cannot feel the flaw.** At $8$ lines the scan wins on simplicity and the map never shows. The uniques and entries counts *are* the experiment.
2. **Quoting one run's nanoseconds as the result.** Three runs moved $105$–$109$ ms and $5.68$–$5.72$ ms. Quote orderings across repetitions, or say which run you mean.
3. **Reading ns/op before B/op.** The allocation columns are stable and the nanoseconds are weather; [[languages/02-go/13-performance-and-runtime|lesson 13]]'s order exists because allocs pointed at the cause ($60000$ class strings) that ns/op hid.
4. **Editing tests to fit the swap.** The suite is the contract. If `TestRenderExactText` needs new expected bytes, the representation change changed behaviour — revert, do not re-baseline.
5. **Tuning the collector around an algorithmic cost.** No `GOGC` setting removes a $60{,}000 \times 1{,}000$-average scan; the fix was a set, measured. Knobs last, as [[languages/02-go/13-performance-and-runtime|lesson 13]] insists.

## Check your understanding
<!-- bite: 0a910091-4901-4fa2-9f32-4791b9a4838a -->

Try each one before you open the answer.

1. <!-- q: mcq id="d7bf63d8" -->
   In all three recorded runs, the scan allocated $60052$ allocs/op and the map $60041$. What is the honest headline?

   - [ ] The map allocates far less
   - [x] Allocations are essentially tied; the win is in bytes and time
   - [ ] The scan allocates far less

   <details><summary>Answer</summary>

   The second. The $11$-allocation gap is the scan slice's growth, hiding under $60000$ per-entry class strings both shapes pay. Bytes ($512849$ vs $412177$+) and nanoseconds separate them; allocations tie.

   </details>

2. <!-- q: exact id="d7490635" answer="109377757" -->
   The first recorded scan run printed `109377757 ns/op`. Type that number.

   <details><summary>Answer</summary>

   $109377757$ — the first of the three recorded scan runs, on $60000$ entries over $2000$ unique IPs. The other scan runs read $106048737$ and $105389796$: the wobble is why lesson text quotes orderings, with this digit as the dated observation.

   </details>

3. <!-- q: gap id="6a8abcd8" answers="60000|60,000" -->
   Both shapes allocate one status-class string per entry. On the $60000$-entry workload that accounts for `___` of the $60041$ map allocations.

   <details><summary>Answer</summary>

   $60000$. The residue is identical in both shapes, which is why the allocation headline is a tie and the class-string interning is the stated next step.

   </details>

4. <!-- q: mcq id="eddf0c03" -->
   Why does the before-copy live in `bench_test.go` after the swap, rather than staying in `aggregate.go`?

   - [ ] Test files are faster
   - [x] The pair can then run in one command, and production carries no dead scan code
   - [ ] Go forbids two folds in one package

   <details><summary>Answer</summary>

   The second. Test files are where benchmarks live anyway; keeping the scan there lets one `-bench` run print both columns while the shipped package holds only the set version — and the equality gate in the same file proves the copy faithful.

   </details>

5. <!-- q: open id="43c25af1" -->
   A reviewer says: "Ship the interning of class strings too — it's obviously faster." Accept or decline, in the lesson's discipline?

   <details><summary>Answer</summary>

   Model answer: decline for now, or accept only as a separately measured pass. The profile-level evidence is the allocation residue ($60000$ strings), so interning is a *candidate* next optimisation — but this lesson ran one measured pass (scan against map). Folding a second, unbenchmarked change into the same shipping step is exactly the speculate-then-measure order [[languages/02-go/13-performance-and-runtime|lesson 13]] forbids. Name it, measure it next, if ever.

   </details>

6. <!-- q: exact id="18a02623" answer="2000" -->
   The workload is $60000$ entries over $2000$ unique IPs. On average, an entry that is a repeat finds its IP halfway through the scan's seen list. Type the average scan length for a repeat entry, approximately, as the workload's uniques count over two.

   <details><summary>Answer</summary>

   $\text{average} = 2000 / 2$ (half the seen list, put the values in)

   $\text{average} = 1000$ (divide)

   $1000$ string comparisons per repeat entry — the product with $60000$ entries is the cost the map probe removes.

   </details>

## Check your understanding: worked problems
<!-- bite: e81d14f0-754e-4d6e-9f01-93a22ad2b0fd -->

1. <!-- q: exact id="73402149" answer="100671" -->
   First recorded run: scan $512849$ B/op, map $412178$ B/op. How many fewer bytes per operation does the map allocate?

   <details><summary>Answer</summary>

   $\text{saved} = 512849 - 412178$ (put the values in)

   $\text{saved} = 100671$ (subtract)

   $100671$ bytes per operation on that run — and the ordering held in all three recorded runs ($512851$ vs $412177$ twice).

   </details>

2. <!-- q: exact id="7400bbb7" answer="11" -->
   Scan $60052$ allocs/op, map $60041$ allocs/op, on every recorded run. Type the per-operation allocation gap.

   <details><summary>Answer</summary>

   $\text{gap} = 60052 - 60041$ (put the values in)

   $\text{gap} = 11$ (subtract)

   $11$ — the slice growth, against $60000$ shared class-string allocations in both shapes.

   </details>

3. <!-- q: exact id="aad0652a" answer="60000000" -->
   A repeat-heavy log scan averages $1000$ comparisons per entry over $60000$ entries. Type the comparison count, as $1000 \times 60000$.

   <details><summary>Answer</summary>

   $\text{comparisons} = 1000 \times 60000$ (put the values in)

   $\text{comparisons} = 60000000$ (multiply)

   $60000000$ comparisons — the workload's arithmetic, and why the scan measured in whole tens of milliseconds where the probe measured in single ones.

   </details>

4. <!-- q: open id="3788e07b" -->
   A run on a $3000$-entry, $50$-unique workload shows scan and map within $5\%$ of each other. A teammate concludes the map swap was pointless. Correct the conclusion in two sentences.

   <details><summary>Answer</summary>

   Model answer: the small workload cannot feel the flaw — its scan cost is bounded by $3000 \times 25$ average comparisons, noise beside the fold's other work, so parity there says nothing about log scale. The claim was always workload-attached: on $60000$ entries over $2000$ uniques the map sat below the scan in bytes and nanoseconds in every recorded run, and that is the workload the swap was for.

   </details>

## Practice — independent task
<!-- bite: 11859162-7ec4-4575-9f57-4a79681ec8cc -->

In your `logwatch-go/`:

1. Re-run the Step 2 benchmark pair on your machine with `-count=3`, and write your three-pair table beside the lesson's recorded one. Predict first which column (allocs, bytes, ns) you expect to be most stable across your runs.
2. Run the suite one more time (`go test ./...`) and confirm the count: $13$ test functions including the equality gate ($20$ runs with subtests).

**Done when** your three runs keep the lesson's orderings (map below scan in bytes and ns/op; allocs within a handful), your stability prediction is checked against your own table, and the suite count is the lesson's.

## Your project so far
<!-- bite: a2903186-145e-4c5c-ab89-ff8f9d29e454 -->

```text
menu/
├── cmd/menu/main.go          ← lessons 12–13 (unchanged by the capstone)
└── internal/menu/            ← lesson 12 package plus lesson 13 report.go (unchanged)
menu-experiments/             ← lessons 02–13 standalone programmes (unchanged)
logwatch-go/
├── go.mod                    ← capstone 1: module logwatch
├── SPEC.md                   ← capstone 1: contract, v2 built in capstone 2
├── README.md                 ← capstone 3: run, test, layout — the stranger's door
├── data/sample.log           ← capstone 1: eight-line fixture
├── cmd/logwatch-go/
│   └── main.go               ← capstone 2: flags, fold, fetch, render, atomic write
└── internal/logwatch/
    ├── parser.go             ← capstone 1: CLF pattern, Entry, ParseLine
    ├── aggregate.go          ← capstone 3: map-set Summary (scan swapped out)
    ├── fetch.go              ← capstone 2: bounded FetchAll, input order
    ├── report.go             ← capstone 2: Render + WriteAtomic
    ├── parser_test.go        ← capstone 2: table-driven ParseLine (7 cases)
    ├── aggregate_test.go     ← capstone 2: totals, empty, entries-match
    ├── fetch_test.go         ← capstone 2: httptest stub, measured bound
    ├── report_test.go        ← capstone 2: exact text, atomic write on disk
    └── bench_test.go         ← capstone 3: workload, scan before-copy, the pair, gate
```

## Tradeoffs, limits and extensions
<!-- bite: 38166fc0-06e9-4948-81f7-60d8c792be27 -->

The map set trades a small, constant memory cost (one hash entry per unique IP) for removing a cost that grew with uniques — the right trade at log scale, and a wash at eight lines. The before-copy stays in the test file forever after: it costs nothing at runtime, and it keeps the measurement reproducible instead of a screenshot in a README. What this lesson did not do is also the boundary: no `sync.Pool`, no class-string interning, no `GOGC` tuning — each is a named candidate for a future measured pass, none adopted speculatively. Publisher packaging, a release binary policy and multi-arch builds are the natural next shipping step for a real tool; here, clean-copy verification is the shipping bar, stated plainly.

## Before moving on
<!-- bite: 4d03b291-51e0-41b0-97b5-f253850ab695 -->

The programme is measured, swapped, documented and shipped from a clean copy: $13$ test functions green including the equality gate, race-run clean, the scan-vs-map pair recorded with its workload attached, and the sample run printing Capstone 1's totals from a folder that owes nothing to the original. That is the real artefact this subject promised — assembled from the menu spine's mechanisms, in a new programme, by independent steps.

**Done when** your clean copy passes `go test ./...` and `go test -race ./...`, prints the sample totals, and your benchmark table keeps the lesson's orderings on your machine.

**Next:** [[languages/02-go/interview/index|the Go interview bank]] — say these answers out loud, question by question — and [[project-ideas|Project Ideas]], where the first production Go build belongs, since this course's notes remain `[reference]` until one exists.

## Related
<!-- bite: 18e960f7-d478-4bee-a313-e3ef94cbfa69 -->

- [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]] — the optimisation order this lesson executed
- [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]] — `-benchmem`, sinks, repetition
- [[languages/02-go/interview/index|Go interview prep]] — say it out loud, question by question
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 5eb6bed8-8310-481b-abc6-1b513ce860f4 -->

- **Run-verified:** the complete final programme assembled from the three capstone lessons' steps was built first in scratch (`/tmp/opencode/go-capstone/`, standard library only, `go version go1.26.10-X:nodwarf5 linux/amd64`) and run end to end: `go vet ./...` clean; `go test ./...` passing all $13$ test functions ($20$ runs including the $7$ parser subtests and the scan/map equality gate in `bench_test.go`); `go test -race ./...` passing the same suite; the benchmark pair under `-benchmem -count=3` printing the Step 2 lines (scan $60052$ allocs/op at $512849$–$512851$ B/op and $105$–$109$ ms/op; map $60041$ allocs/op at $412177$–$412178$ B/op and $5.68$–$5.72$ ms/op, on $60{,}000$ entries over $2{,}000$ unique IPs — inequalities, not ratios, are the claim); and the Capstone 2 stub run and sample totals unchanged after the swap. A clean copy in a fresh folder was exercised with the README's commands (tests, race run, sample run) as the shipping check.
- **Extraction:** the complete programmes were then extracted back out of the three written lessons (each file's fenced chunks gathered under its headings in order; for `aggregate.go` and `main.go` the latest printed version wins, and the Capstone 1 versions were checked separately against the interim scratch build) and compared byte for byte with the scratch originals that ran — every final file (`parser.go`, `aggregate.go`, `fetch.go`, `report.go`, full `main.go`, all five test files, `SPEC.md`, `go.mod`, `data/sample.log`, `README.md`) and both Capstone 1 intermediates (list-scan `aggregate.go`, interim `main.go`) came out identical, so this extraction is byte-identical. The extracted tree in a fresh folder was then re-run as the clean copy: `go vet ./...` clean, `go test ./...` passing $13$ test functions ($20$ runs including subtests), `go test -race ./...` passing the same suite, the sample run printing the Capstone 1 totals, and a short extracted-map benchmark printing $412177$ B/op, $60041$ allocs/op. The Step 5 stub programme of Capstone 2 lives outside the project tree and is excluded from this comparison, as its lesson states.
- **Level:** Intermediate → Advanced. **Covers:** Capstone part 3 of 3 — stated workload, allocation-first benchmark pair, representation swap behind an unchanged suite, README, clean-copy shipping.
- **Not run:** publisher packaging (building/uploading a distribution), any non-local network target, the class-string interning pass (named as the next candidate, deliberately not done), and timings on any machine but the authoring one — yours will differ in digits, and should keep the orderings.

*Source: [reference] — built for this course Dec 2026; closes the `logwatch-go/` capstone assembled from the `menu/` spine's mechanisms. The course's `[reference]` standing is unchanged: no production Go project stands behind these notes yet.*
