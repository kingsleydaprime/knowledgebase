---
id: d1a303c1-7d50-40b6-9d89-248e382b3008
---

# Capstone 1: The Spec and the Parser

**Logwatch-go is a small command-line programme: it reads web access logs, aggregates the totals, fetches named URLs, and writes a crash-safe report.**

## Before you start
<!-- bite: 3a59269a-8b98-4366-a41c-674b3c5eb56d -->

You should be able to build composite types and sort map keys from [[languages/02-go/03-composite-types|03 — Composite Types]], use methods and consumer interfaces from [[languages/02-go/04-methods-and-interfaces|04 — Methods and Interfaces]], wrap errors with `%w` from [[languages/02-go/05-errors|05 — Errors]], stream text with `bufio` and `regexp` from [[languages/02-go/10-the-standard-library|10 — The Standard Library]], and read a module layout from [[languages/02-go/12-modules-and-project-layout|12 — Modules and Project Layout]].

After this lesson you will be able to:

1. State logwatch-go's input, output and refusal cases as a written spec before writing code.
2. Parse a line of the Common Log Format into a typed `Entry`, and count — never crash on — a malformed line.
3. Aggregate streamed entries into totals, status classes, top paths and unique IPs in one pass.
4. Run an interim version end to end on the sample log and predict its printed totals before you run it.

Study route: read the spec and the everyday picture, write your prediction for the sample log's totals, then build Steps 1–5 in order, running each step before starting the next. Stop after Step 5's run; the fetching, the atomic report and the tests are the next lesson's work.

## What logwatch-go is
<!-- bite: aa4a763d-7e04-442a-9e5c-2074e1862df4 -->

Until now every lesson built one mechanism and proved it in a scratch script inside `menu/` or `menu-experiments/`. What does building with all of them at once look like? A real, small programme with a name, a spec, and files that stay on disk after the lesson ends. **Logwatch-go** reads access-log files — the lines a web server writes for every request it serves — parses each line, totals what it finds, optionally fetches a summary of URLs you name, and writes a report. This lesson builds the first half: the spec, the parser and the aggregator, printing to the terminal. The next lesson adds the concurrent fetching, the atomic report file and the test suite; the last lesson measures the one deliberate flaw this lesson leaves in, and ships it.

## Think of it like this
<!-- bite: ef5cf822-9367-4ff3-96d1-ed9341f29228 -->

Think of the night-duty officer at a busy depot, reading the gate log. Every entry gets copied into the duty book in the same handwriting: who came, what they took, whether they were let through. A smudged line is not a crisis — it gets marked "unreadable" and the count moves on, because one bad line at 3 a.m. must never stop the book being finished by morning. At the end of the shift the officer can say how many vehicles passed, how many lines were smudged, and which gate was busiest.

**Where the analogy stops working.** The officer decides what a smudged line looks like by looking at it; the programme decides by one fixed pattern matched against the whole line. And the officer's judgement is the spec — here the spec has to exist *before* the programme, written down, because the pattern can only enforce decisions somebody already made.

## Where we stopped
<!-- bite: f549ae92-98a8-4087-942e-7085058766c5 -->

`menu/` holds the [[languages/02-go/12-modules-and-project-layout|lesson 12]]–[[languages/02-go/13-performance-and-runtime|lesson 13]] module: `cmd/menu/main.go` over `internal/menu`, with the [[languages/02-go/13-performance-and-runtime|lesson 13]] report renderer in both shapes and the benchmarks and profiles measured. `menu-experiments/` holds the forty-odd standalone programmes from [[languages/02-go/02-language-fundamentals|lesson 02]]–[[languages/02-go/13-performance-and-runtime|lesson 13]], outside the module. This capstone does not edit any of it. It gathers the mechanisms those lessons taught — parsing, maps, sorting, errors, streams — into one **new** programme, `logwatch-go/`, sitting beside `menu/` with its own module. The spine taught by guided steps; this capstone assembles by independent steps, with the spec and the contracts stated here and the filling-in left to you where the standard demands it.

## Terms used in this lesson
<!-- bite: 9f336fec-cc7b-4a63-b3d7-0b5f754e7721 -->

1. **Access log**: The file a web server appends one line to per request. Each line records who asked, when, for what, what the server answered, and how many bytes it sent.
2. **Common Log Format (CLF)**: The standard shape of those lines — host, identity, user, timestamp in square brackets, the quoted request line, a three-digit status, and a byte count or a dash. Logwatch-go parses exactly this shape and nothing wider.
3. **Malformed line**: A line that is not in CLF shape — truncated, hand-edited, or from another format. Logwatch-go counts malformed lines and carries on; it never stops the run for one.
4. **Aggregate**: To fold many entries into running totals in a single pass, without keeping every entry in memory afterwards.
5. **Status class**: The first digit of the three-digit status, written like `2xx`. It groups answers by kind: `2xx` served, `3xx` redirected, `4xx` the client's fault, `5xx` the server's.
## Terms used in this lesson: the spec and the stream
<!-- bite: 31b19638-dd91-4cca-a712-aa434352f2fa -->

6. **Spec**: The written contract before code — inputs, outputs, and the refusal cases (what gets skipped, what gets counted, what errors). The parser's pattern is the spec made executable.
7. **Streaming**: Reading and processing one line at a time with `bufio.Scanner`, so a log larger than memory still parses. The aggregator consumes the stream; it never needs the whole file at once.

## Step 1: Write the spec before the code
<!-- bite: 0f30b2fc-372f-4c02-88bb-97e22d081c7c -->

Every earlier lesson could afford to discover its contract by running. A programme that will grow across three lessons cannot. Create the folder `logwatch-go/` beside `menu/` and write its module file first — no code yet:

```text
module logwatch

go 1.26.10
```

## Step 1: `SPEC.md` — the written contract
<!-- bite: 56270b8d-97f8-4c63-8de3-7b673505b8aa -->

The module file is three lines. Now the spec itself, into `logwatch-go/SPEC.md`:

```text
logwatch-go — spec v1

Input:  one or more CLF access-log files named on the command line.
Output (v1): a summary printed to stdout. Malformed lines are counted,
  never fatal. A missing input file is an error (exit non-zero, message
  on stderr naming the file).
Counts: valid lines, malformed lines, bytes served ('-' counts as 0),
  unique IPs, per-status-class totals, top-5 paths (ties by path).

Later (spec v2, Capstone 2): --url summaries fetched concurrently with
  a bound, and the same summary written as a report file atomically
  (temp file in the same directory, then rename over the target).
Refusals: unknown flags are usage errors; unparseable LINES are data
  (counted), unparseable FILES are the caller's error (reported).
```

**Done when** the spec file exists and names the CLF shape, the counted-not-fatal rule for malformed lines, and the v2 additions as later work — before any `.go` file is written. The module line `go 1.26.10` is the recording toolchain's version at build time; your `go mod init logwatch` writes your own toolchain's line there, and that difference is expected, not an error.

## Step 2: The sample log, and your prediction
<!-- bite: f6abfccd-243c-4575-906b-132d77e7c39a -->

Create `logwatch-go/data/sample.log` — eight lines, one of them deliberately not a log line, one with a dash for its byte count:

```text
203.0.113.7 - frank [10/Oct/2024:13:55:36 +0000] "GET /index.html HTTP/1.1" 200 2326
198.51.100.9 - - [10/Oct/2024:13:56:01 +0000] "GET /a.css HTTP/1.1" 200 845
203.0.113.7 - frank [10/Oct/2024:13:56:40 +0000] "GET /missing HTTP/1.1" 404 153
192.0.2.44 - - [10/Oct/2024:13:57:02 +0000] "POST /login HTTP/1.1" 302 -
203.0.113.7 - frank [10/Oct/2024:13:57:31 +0000] "GET /index.html HTTP/1.1" 200 2326
this line is not a log line and must be counted, not crash the run
198.51.100.9 - - [10/Oct/2024:13:58:10 +0000] "GET /api/items HTTP/1.1" 500 87
192.0.2.44 - - [10/Oct/2024:13:59:44 +0000] "GET /index.html HTTP/1.1" 200 2326
```

Before building anything, write your prediction: valid lines, malformed lines, bytes served, unique IPs. The worked build below will check it.

**Done when** you have a written prediction for all four numbers. (The run will show $7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs — do not peek until you have yours.)

## Seeing the whole pipeline
<!-- bite: 604f116f-1537-4ab2-ab49-8a9312cb49c2 -->

The shape the three lessons build, in one picture. This lesson builds the left half; the right half arrives next lesson.

![Logwatch-go pipeline: access-log files feed a regexp parser that yields a typed entry or a malformed marker per line, an aggregator folds the stream into totals, status classes, top paths and unique IPs, then URL fetching and an atomic report writer complete the programme in the next lesson](images/go-capstone-pipeline.svg)

Read it left to right: files in, one item per line out of the parser (entry or malformed marker), one summary out of the aggregator. Everything after that summary is Capstone 2's half of the same pipeline.

## Step 3: `internal/logwatch/parser.go` — part 1: the entry and the pattern
<!-- bite: a332b9c7-fb08-40e4-a25b-af84c8928313 -->

Create `logwatch-go/internal/logwatch/parser.go`. The pattern is the whole-line discipline applied to CLF: anchored at both ends, compiled once, with capture groups in field order. A line that does not match is not an error: `ParseLine` reports it with its bool:

```go
package logwatch

import (
	"regexp"
	"strconv"
	"strings"
)

// Entry is one parsed access-log line. NBytes is 0 when the log says "-".
type Entry struct {
	IP        string
	Timestamp string
	Method    string
	Path      string
	Status    int
	NBytes    int
}

// logPattern is the Common Log Format shape, anchored to the whole line:
// host, identity, user, [timestamp], "METHOD path PROTOCOL", status, bytes.
var logPattern = regexp.MustCompile(`^(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) (\S+)" (\d{3}) (\d+|-)$`)
```

Two decisions are already visible: `\S+` for the host field admits any non-space token (the host may be a name or an IP), and the byte count allows `-`, because CLF uses a dash for "no body sent" — handled as the number $0$ in the next part.
## Step 3: `internal/logwatch/parser.go` — part 2: matching, half
<!-- bite: 76e24647-0b2b-450b-ab63-a45b1a5a70bd -->

Continued — the match starts here. `FindStringSubmatch` on the trimmed line returns nil for anything that is not exactly CLF, and the two `strconv.Atoi` calls are guarded even though the pattern only admits digits: a pattern is a promise the code still checks.

```go

// ParseLine parses one line. The bool is false for a malformed line; a
// malformed line is data to count, never a reason to stop the run.
func ParseLine(line string) (Entry, bool) {
	m := logPattern.FindStringSubmatch(strings.TrimSpace(line))
	if m == nil {
		return Entry{}, false
	}
	status, err := strconv.Atoi(m[6])
	if err != nil {
		return Entry{}, false
	}
	nbytes := 0
	if m[7] != "-" {
		nbytes, err = strconv.Atoi(m[7])
```
## Step 3: `internal/logwatch/parser.go` — part 3: the entry returns
<!-- bite: 359fc73c-8350-4d45-a46e-367a1b152482 -->

Continued — and closes the file. The dash branch is spec, not decoration: `Atoi("-")` would error, and CLF's dash means $0$ bytes.

```go
		if err != nil {
			return Entry{}, false
		}
	}
	return Entry{
		IP:        m[1],
		Timestamp: m[2],
		Method:    m[3],
		Path:      m[4],
		Status:    status,
		NBytes:    nbytes,
	}, true
}
```

**Done when** `parser.go` exists complete, and calling `ParseLine` on the sample's sixth line by hand returns `false` while the first line returns an entry with `Status` $200$ and `NBytes` $2326$.

## Step 4: `internal/logwatch/aggregate.go` — part 1: the summary type
<!-- bite: 13575cf0-bf03-4350-8359-1e344c1c0b17 -->

Create `internal/logwatch/aggregate.go`. `Summary` is a mutable accumulator (fields grow over the pass); `Add` folds one line at a time, whatever its source. The unique-IP check is a plain slice scan *on purpose* in this lesson: it is the version Capstone 3 will measure and replace, and the tests in Capstone 2 are written against its behaviour, not its internals:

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
## Step 4: `internal/logwatch/aggregate.go` — part 2: totals and the scan
<!-- bite: f7bffe9f-5f60-4afd-a43c-1425090c0fc0 -->

Continued — the type, its constructor, and `Add` itself. Note the scan: every entry walks `seenIPs` from the start until its IP is found or the slice ends. At $8$ sample lines that is nothing. At $60{,}000$ entries over $2{,}000$ IPs it is the flaw Capstone 3 exists to measure:

```go
// Summary holds the running totals. One Summary folds any number of
// readers, one line at a time, without keeping the entries themselves.
type Summary struct {
	Total         int
	Malformed     int
	BytesTotal    int
	ByStatusClass map[string]int
	ByPath        map[string]int
	seenIPs       []string
}

// NewSummary returns a Summary ready to fold into.
func NewSummary() *Summary {
	return &Summary{
		ByStatusClass: make(map[string]int),
		ByPath:        make(map[string]int),
	}
}

// UniqueIPs reports how many distinct hosts were seen.
func (s *Summary) UniqueIPs() int { return len(s.seenIPs) }

```
## Step 4: `internal/logwatch/aggregate.go` — part 3: `Add` and the stream
<!-- bite: 28fbb659-d38d-4d2e-b17b-6ed6a2260a1f -->

Continued — `Add` in full, then the streaming reader. The scanner buffer is raised past the default $64$ KiB token limit, because log lines win no prize for shortness:

```go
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
	for _, ip := range s.seenIPs {
		if ip == e.IP {
			return
		}
	}
	s.seenIPs = append(s.seenIPs, e.IP)
}

```
## Step 4: `internal/logwatch/aggregate.go` — part 4: folding readers and entries
<!-- bite: 9f2a421e-4782-44f6-bf0d-5c95c78c3875 -->

Continued — `AddReader` streams any `io.Reader` line by line into the same summary, so two files named on the command line fold into one set of totals; `SummariseEntries` folds already-parsed entries, which is the door Capstone 3's benchmarks will walk through:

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
## Step 4: `internal/logwatch/aggregate.go` — part 5: ranking the paths
<!-- bite: 659d08bf-0349-4743-8152-9c7296881f44 -->

Continued — `TopPaths` sorts by count descending, ties broken by path ascending, so the printed order is the same on every run and the tests in the next lesson can compare exact text:

```go
// SummariseEntries folds already-parsed entries into a fresh Summary.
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
## Step 4: `internal/logwatch/aggregate.go` — part 6: the ranking closes
<!-- bite: 00c69eed-a063-4978-a280-206e22574aa6 -->

Continued — the sort comparator and the limit, closing the file:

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

**Done when** `aggregate.go` exists complete, and you can say, before running anything, what `Add` does with a malformed line (`ok` false: increment `Malformed`, nothing else) and why the top-paths tie-break is alphabetical.

## Step 5: `cmd/logwatch-go/main.go` — part 1: opening the files
<!-- bite: a6f5e96a-76b1-409e-b917-694bb3d0bc7b -->

Create `cmd/logwatch-go/main.go` — the interim version. It takes log files as arguments, folds each into one summary in argument order, and prints it. The next lesson replaces this file in full with flags, fetching and the atomic report, so its shape here is deliberately plain:

```go
package main

import (
	"fmt"
	"os"
	"slices"
	"strings"

	"logwatch/internal/logwatch"
)

```
## Step 5: `cmd/logwatch-go/main.go` — part 2: the run function
<!-- bite: 4f3cf2d9-9984-484d-969e-caf683a3a7b0 -->

Continued — `run` returns errors instead of exiting, and wraps file failures with the file's name and `%w`, so the message at the top names both the file and the cause:

```go
func run(args []string) error {
	if len(args) == 0 {
		return fmt.Errorf("name at least one log file")
	}
	summary := logwatch.NewSummary()
	for _, path := range args {
		f, err := os.Open(path)
		if err != nil {
			return fmt.Errorf("opening %s: %w", path, err)
		}
		err = summary.AddReader(f)
		closeErr := f.Close()
```
## Step 5: `cmd/logwatch-go/main.go` — part 3: closing the run
<!-- bite: 9fced9e0-0d58-4611-a498-75b858ff8333 -->

Continued — the close-error is kept if the read succeeded, and any failure is reported once, wrapped with its path:

```go
		if err == nil {
			err = closeErr
		}
		if err != nil {
			return fmt.Errorf("reading %s: %w", path, err)
		}
	}
	printSummary(summary, args)
	return nil
}

```
## Step 5: `cmd/logwatch-go/main.go` — part 4: printing the summary
<!-- bite: 5e4c0103-40d8-4a8b-bb94-3ff1abb50f1b -->

Continued — `printSummary` is the interim renderer: sources in argument order, classes sorted, top paths from `TopPaths`. Capstone 2's `Render` will produce these same first lines from the same summary:

```go
func printSummary(s *logwatch.Summary, sources []string) {
	fmt.Printf("sources: %s\n", strings.Join(sources, ", "))
	fmt.Printf("valid lines: %d\n", s.Total)
	fmt.Printf("malformed lines: %d\n", s.Malformed)
	fmt.Printf("bytes served: %d\n", s.BytesTotal)
	fmt.Printf("unique IPs: %d\n", s.UniqueIPs())
	classes := make([]string, 0, len(s.ByStatusClass))
	for class := range s.ByStatusClass {
		classes = append(classes, class)
	}
	slices.Sort(classes)
	parts := make([]string, 0, len(classes))
	for _, class := range classes {
		parts = append(parts, fmt.Sprintf("%s=%d", class, s.ByStatusClass[class]))
	}
	fmt.Printf("status classes: %s\n", strings.Join(parts, " "))
	fmt.Println("top paths:")
	for _, row := range s.TopPaths(5) {
		fmt.Printf("%6d  %s\n", row.Count, row.Path)
	}
}

```
## Step 5: `cmd/logwatch-go/main.go` — part 5: the entry guard
<!-- bite: 9eeacf80-ec7e-4d7f-b404-9ba4d057947d -->

Continued — `main` is the only place that exits, converting the returned error into the stderr banner and status $1$:

```go
func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, "logwatch-go:", err)
		os.Exit(1)
	}
}
```

**Done when** the interim command exists and you can say, before running it, what folding two files in sequence buys you (one stream of lines, one summary, argument order).

## Step 5: Run it, and check your prediction
<!-- bite: d17ec23f-240d-4b3e-8e92-3f28ef27469e -->

From `logwatch-go/`:

```bash
go run ./cmd/logwatch-go data/sample.log
```

What it printed here (`go1.26.10-X:nodwarf5 linux/amd64`, standard library only):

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
```

## Step 5: Check the prediction
<!-- bite: ef8feccc-2d58-4611-87f9-b7e4b7db0cfc -->

Compare with your Step 2 prediction line by line: $8$ lines in, $7 + 1$ accounted; bytes $2326 + 845 + 153 + 0 + 2326 + 87 + 2326 = 8063$ (the dash counted $0$); three distinct IPs (`203.0.113.7`, `198.51.100.9`, `192.0.2.44`). If a number disagrees, the disagreement is in your prediction or in the pattern — find which before continuing; that check *is* the exercise. Two refusal shapes to try while you are here: no arguments prints `logwatch-go: name at least one log file` and exits $1$; a missing file prints `logwatch-go: opening missing.log: open missing.log: no such file or directory` and exits $1$.

**Done when** the run matches your prediction or you have found and named the line where it did not.

## The Go in this lesson
<!-- bite: d126b5c1-fb76-4319-bd0c-d2de079c354d -->

1. **`regexp` anchored to the whole line**: `^…$` with capture groups, compiled once at package level — trailing junk makes a line malformed instead of silently truncated.
2. **A bool, not an error, for malformed lines**: `ParseLine` returns `(Entry, bool)`; the caller (`Summary.Add`) is the single place that turns "not a log line" into a count.
3. **`bufio.Scanner` streaming with a raised buffer**: one line at a time from any `io.Reader`, so files larger than memory still aggregate in one pass.
4. **Maps plus a deliberate scan**: `ByStatusClass` and `ByPath` are maps from the first version; the unique-IP list is a slice scan left slow on purpose for Capstone 3 to measure.
5. **Deterministic ranking**: sort by $(-\text{count}, \text{path})$ so ties print identically on every run — and so next lesson's tests can compare exact report text.

## Common pitfalls and traps
<!-- bite: 8d5ed8d7-fa4c-4ac7-849c-563da625ba16 -->

1. **Raising (or exiting) on a malformed line.** One bad line must become a count, not a crash — `ParseLine` returning `false` is the spec's counted-not-fatal rule as code.
2. **An unanchored pattern.** Without `^…$`, a line with trailing junk parses as valid and the rest of its meaning is silently dropped. Whole line or it did not parse.
3. **Forgetting the dash.** CLF writes `-` for zero bytes; the `m[7] != "-"` branch is spec, not decoration, and `strconv.Atoi` on a dash is an error path you would otherwise meet in production.
4. **Materialising the file.** Reading a whole log into memory works until it does not; the scanner costs nothing extra and scales.
5. **Unstable top-N.** Sorting by count alone leaves ties to map iteration order, which is randomised — the path tie-break is what makes every run (and every test) identical.

## Check your understanding
<!-- bite: 2ee109bb-7191-4331-81c6-e481bbd8f2b1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="acefe4ff" -->
   A ninth sample line is `10.0.0.1 - - [10/Oct/2024:14:00:00 +0000] "GET /index.html HTTP/1.1" 200 100 trailing`. What does logwatch-go count it as?

   - [ ] A valid line (the prefix matched)
   - [x] A malformed line — the pattern is anchored to the whole line
   - [ ] An error that stops the run

   <details><summary>Answer</summary>

   Malformed. The `^…$` anchors mean trailing junk fails the match, `ParseLine` returns `false`, and the summary counts it and carries on. An unanchored version would have accepted it, which is exactly the silent-truncation bug the spec forbids.

   </details>

2. <!-- q: exact id="6dacc8fe" answer="8063" -->
   The sample log's byte counts are $2326, 845, 153, -, 2326, 87, 2326$ over its seven valid lines. How many bytes does the summary report?

   <details><summary>Answer</summary>

   $\text{total} = 2326 + 845$ (add the first two)

   $\text{total} = 3171$ (add)

   $\text{total} = 3171 + 153$ (add the third)

   $\text{total} = 3324$ (add)

   $\text{total} = 3324 + 0$ (the dash counts as $0$)

   $\text{total} = 3324$ (add)

   $\text{total} = 3324 + 2326$ (add the fifth)

   $\text{total} = 5650$ (add)

   $\text{total} = 5650 + 87$ (add the sixth)

   $\text{total} = 5737$ (add)

   $\text{total} = 5737 + 2326$ (add the seventh)

   $\text{total} = 8063$ (add)

   $8063$ bytes — matching the Step 5 run.

   </details>

3. <!-- q: gap id="92a37f52" answers="false" -->
   In `Summary.Add`, a malformed line arrives with `ok` equal to `___` and increments only `Malformed`.

   <details><summary>Answer</summary>

   `false`. The bool is the parser's malformed-line marker as a value; counting it (and only counting it) is the whole branch.

   </details>

4. <!-- q: mcq id="aa8fbf96" -->
   Why is `TopPaths` sorted by count descending and then path ascending, instead of by count alone?

   - [ ] Count alone sorts faster
   - [x] Ties then print in one fixed order on every run, so output and tests are stable
   - [ ] Map iteration order becomes alphabetical by itself

   <details><summary>Answer</summary>

   The second. Map iteration order is randomised deliberately, so a count-only sort leaves equal-count paths in whatever order the map happened to give. The path tie-break makes the ranking a total order: same inputs, same printed lines, every run.

   </details>

5. <!-- q: open id="8c4c9009" -->
   The caller passes two log files. Explain, in your own words, what folding each file into one `Summary` in argument order hands the printer, and why the totals are still a single pass per file.

   <details><summary>Answer</summary>

   Model answer: one `Summary` accumulates both files' lines back to back — each `AddReader` streams its file line by line into the same counters, so the printer sees one merged set of totals. No list of entries is built; the scanner is the streaming, and the pass is per line, not per file held in memory.

   </details>

6. <!-- q: mcq id="0dccf07e" -->
   Where should the "count malformed, never stop" decision live?

   - [ ] In every caller of the parser
   - [x] In `ParseLine` returning `false`, with `Summary.Add` owning the counting
   - [ ] In the sample log never containing a bad line

   <details><summary>Answer</summary>

   In the parser/caller split shown: `ParseLine` reports "not a log line" as a value (`false`), and `Add` is the single place that turns values into the malformed count. Callers cannot forget the rule because there is nowhere else for it to be forgotten.

   </details>

## Check your understanding: worked problems
<!-- bite: 88559763-c6ad-45cf-87ff-40f9a927e577 -->

1. <!-- q: exact id="b3ff5e00" answer="3" -->
   A log has $40$ lines: $37$ match CLF and $3$ do not. The summary's `Total` and `Malformed` read $37$ and $3$. How many lines were read in all?

   <details><summary>Answer</summary>

   $\text{read} = 37 + 3$ (valid plus malformed, put the values in)

   $\text{read} = 40$ (add)

   $40$ — every line is accounted exactly once; that accounting is the spec's promise.

   </details>

2. <!-- q: exact id="83599cf6" answer="4" -->
   Status codes $200, 301, 404, 500, 204$ are aggregated. To how many distinct status classes do they contribute?

   <details><summary>Answer</summary>

   $\text{set} = \{2xx\}$ (from $200$)

   $\text{set} = \{2xx, 3xx\}$ (add $301$)

   $\text{set} = \{2xx, 3xx, 4xx\}$ (add $404$)

   $\text{set} = \{2xx, 3xx, 4xx, 5xx\}$ (add $500$)

   $\text{set} = \{2xx, 3xx, 4xx, 5xx\}$ ($204$ is already $2xx$)

   $\text{distinct} = 4$ (count the set)

   $4$ — two of the five codes share the $2xx$ class.

   </details>

3. <!-- q: exact id="5eac4878" answer="0" -->
   A valid line ends with the byte count `-`. The parser converts it with a branch that yields $0$ for the dash. Type the `NBytes` value it reports.

   <details><summary>Answer</summary>

   $\text{NBytes} = 0$ (the dash branch, no digits read)

   $0$ — CLF's dash means no body was sent, and the spec counts it as zero bytes.

   </details>

4. <!-- q: gap id="2def041b" answers="Malformed" -->
   In `Summary.Add`, the `!ok` branch increments `summary.___` and returns.

   <details><summary>Answer</summary>

   `Malformed`. The branch is the whole counted-not-fatal rule in one counter.

   </details>

## Practice — independent task
<!-- bite: b963b3fe-71cd-46f1-b513-99a1b92fd21f -->

In your `logwatch-go/`:

1. Append three lines of your own to a copy of the sample log: one valid `POST` with a dash byte count, one line with trailing junk after a valid prefix, one line missing the bracketed timestamp. Predict each line's parse result *before* running.
2. Run the interim command on your copy (`go run ./cmd/logwatch-go your-copy.log`) and check the three predictions against the printed totals, explaining any mismatch as a pattern question (which part of CLF did your line violate?).

**Done when** all three lines are classified as predicted — valid-with-zero-bytes, malformed-for-trailing-junk, malformed-for-missing-timestamp — and you can name the anchor or group rule responsible for each refusal.

## Your project so far
<!-- bite: 3cf6bdd0-fc64-43f3-9e7d-606bef58eaa9 -->

```text
menu/
├── cmd/menu/main.go          ← lessons 12–13: module binary, equality tail and GOMAXPROCS line
└── internal/menu/            ← lesson 12 package, plus report.go from lesson 13 (unchanged here)
menu-experiments/             ← lessons 02–13 standalone programmes (unchanged here)
logwatch-go/
├── go.mod                    ← capstone 1: module logwatch (your toolchain's go line)
├── SPEC.md                   ← capstone 1: the written contract, before code
├── data/sample.log           ← capstone 1: eight lines, one malformed, one dash
├── cmd/logwatch-go/
│   └── main.go               ← capstone 1: interim command, prints the summary
└── internal/logwatch/
    ├── parser.go             ← capstone 1: CLF pattern, Entry, ParseLine
    └── aggregate.go          ← capstone 1: one-pass Summary (list-scan IPs for now)
```

The gathering, stated honestly: `menu/` taught each mechanism on the menu spine; `logwatch-go/` is a new programme that assembles those mechanisms (regexp and scanner streaming from [[languages/02-go/03-composite-types|lesson 03]] and [[languages/02-go/10-the-standard-library|lesson 10]], maps and sorting from [[languages/02-go/03-composite-types|lesson 03]], wrapped errors from [[languages/02-go/05-errors|lesson 05]]) into a tool with its own name and module. Nothing in `menu/` was edited to make room for it.

## Tradeoffs, limits and extensions
<!-- bite: 6ae4e89a-7a4a-4304-a2cc-8c329c38a02e -->

The pattern is deliberately narrow: CLF only, space-separated fields, a host token that may be a name or an IP. Real servers also emit the combined variant (referrer and user-agent fields appended), IPv6 hosts, and query strings — each is a spec change first and a pattern change second, which is why the spec exists. The aggregator keeps `ByPath` whole in memory (bounded by distinct paths, not lines) — the right trade for a summary tool. The list-scan unique-IP check is left deliberately slow: profiling an already-optimal version teaches nothing, and Capstone 3 measures the swap the honest way, tests unchanged.

## Before moving on
<!-- bite: cdd5e6d9-8140-4810-9bfa-b890445dfc53 -->

The spec is written, the sample is predicted and matched, and the left half of the pipeline runs end to end: files stream in, every line is classified (entry or malformed, never a crash), and one summary comes out with stable ordering. What the programme cannot yet do is everything the spec deferred — fetching URL summaries with a bound instead of flooding, writing the report so a crash cannot tear it, and proving all of it with tests that survive the next lesson's edits.

**Done when** `go run ./cmd/logwatch-go data/sample.log` prints the Step 5 totals from your own prediction, and you can classify a fresh line as valid or malformed by naming the anchor rule it satisfies or breaks.

**Next:** [[languages/02-go/15-capstone-2-concurrency-tests-and-atomic-reports|15 — Capstone 2: Concurrency, Tests and Atomic Reports]]. Bounded concurrent fetching over channels, the atomic report writer, and the test suite that locks the behaviour in before anything is optimised.

## Related
<!-- bite: 9970dd66-e9f7-4384-810d-fbe52ccbc369 -->

- [[languages/02-go/03-composite-types|Composite Types]] — maps, comma-ok, sorted keys
- [[languages/02-go/10-the-standard-library|The Standard Library]] — `bufio`, `regexp`, `io` streaming
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 09827bac-fa48-4331-a337-c338dcb00ba7 -->

- **Run-verified:** the complete intermediate programme assembled from this lesson's steps — `parser.go`, the list-scan `aggregate.go`, the interim `main.go`, `SPEC.md`, `go.mod` and `data/sample.log` — was built first in scratch as its own module and run on this machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only: `go vet ./...` clean, and `go run ./cmd/logwatch-go data/sample.log` printed the Step 5 totals ($7$ valid, $1$ malformed, $8063$ bytes, $3$ unique IPs, classes $4/1/1/1$, `/index.html` at $3$). The no-argument and missing-file refusals printed the messages and exit $1$ quoted there. Lesson files are printed in parts from the scratch files that ran; the final capstone lesson reports the independent re-extraction check over the finished programme.
- **Level:** Intermediate. **Covers:** Capstone part 1 of 3 — spec, CLF parser with an anchored regexp, one-pass aggregation, interim printed summary.
- **Reported, not run:** combined-log variants, IPv6 host handling beyond `\S+`, and any real server's log — the sample is the lesson's own fixture, and your practice log is yours.

*Source: [reference] — built for this course Dec 2026; the Common Log Format shape is the server-standard line the pattern encodes.*
