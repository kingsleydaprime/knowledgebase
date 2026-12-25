---
id: e49174e1-d867-40f7-a047-d03c977650f2
kind: interview-bank
---

# Go Interview Questions: Stdlib, Testing and Modules

The working round: tests you write instead of mocks you maintain, benchmarks read allocation-first, a module file smaller than other ecosystems' lockfiles, and a standard library strong enough that reaching beyond it needs a reason. Code below was run on `go1.26.10-X:nodwarf5 linux/amd64` while this bank was built: capstone programmes as printed in [[languages/02-go/14-capstone-1-the-spec-and-the-parser|lesson 14]]–[[languages/02-go/16-capstone-3-benchmarks-and-shipping|lesson 16]], and the benchmark pairs from three recorded `-benchmem` runs of that programme.

## Testing

### Table-driven tests
<!-- q: interview id="f96f38d1" level="intermediate" hot="2" -->

How do you structure tests for a function with many input cases in Go?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- One test function, a slice of cases (`name`, input, want, wantOK), and a `t.Run` subtest per case — the capstone parser test below is the shape, with $7$ cases from valid lines through trailing junk to empty.
- Names are the diagnosis: on failure, `TestParseLine/trailing_junk_is_malformed` tells you which case broke before you read a line of output.
- The table states the spec in data: dash-bytes-count-as-zero is a row, not a paragraph, and adding a case is adding a row.
- Assert inside the subtest with `Fatalf` for shape errors (wrong `ok`) and `Errorf` for value mismatches, quoting got and want — the worst test failure is one you still have to debug.
- Run verbatim while this bank was built: `go test -v ./internal/logwatch/` printed `TestParseLine` with all $7$ subtests passing.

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

```text
=== RUN   TestParseLine
=== RUN   TestParseLine/valid_200_with_bytes
=== RUN   TestParseLine/dash_bytes_count_as_zero
=== RUN   TestParseLine/valid_404
=== RUN   TestParseLine/trailing_junk_is_malformed
=== RUN   TestParseLine/missing_timestamp_is_malformed
=== RUN   TestParseLine/plain_words_are_malformed
=== RUN   TestParseLine/empty_is_malformed
--- PASS: TestParseLine (0.00s)
```

**Follow-up:** When is a table the wrong tool?

**Detail worth adding:** When cases need different setups, different assertions, or shared expensive fixtures — then the table becomes a mini language of flags and branches, which is worse than three honest test functions. Tables earn their keep when cases differ only in input and expected output; that is exactly the parser's shape ([[languages/02-go/11-testing-and-benchmarking|lesson 11]]).

**Revise:** [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]].

</details>

### Test doubles: fakes over mocking frameworks
<!-- q: interview id="ad69b291" level="intermediate" hot="1" -->

How do you test code that depends on an interface, without a mocking framework?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Declare the interface at the consumer (file 01), then write a fake: a tiny struct with the same methods and canned behaviour. The bank's `FakeMenu` discounted $9999$ through the real `discounted` function with no framework in sight.
- Fakes are preferred over generated mocks when behaviour matters: the fake can be a working in-memory implementation whose behaviour tests can arrange by seeding its map.
- For HTTP specifically, `net/http/httptest` is the standard-library double: the capstone's fetch tests ran against an `httptest.NewServer` stub on `127.0.0.1` — $404$ and $200$ bodies, a concurrency-counting handler for the bound, and a cancelled context.
- A double must not out-talk the real thing: assert on the consumer's outputs (statuses, bytes, order), not on how many times the fake was called, unless call count *is* the contract.
- Recording fakes that capture arguments are fine; assertion-heavy mocks that re-implement the production logic in the test are bugs with green checkmarks.

**Follow-up:** Your fake and the real implementation drift apart. What does the type system do for you here?

**Detail worth adding:** Consumer-declared interfaces check the fake at every call site for free — if `Find` changes signature, the fake stops compiling at the `discounted(fake, ...)` line. Drift that still compiles is behavioural (the fake returns what the real one never would), which is why tests assert through the consumer's real outputs ([[languages/02-go/11-testing-and-benchmarking|lesson 11]]).

**Revise:** [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]].

</details>

### Benchmarks that don't lie
<!-- q: interview id="a638dc5b" level="advanced" hot="2" -->

A benchmark says your change is $2\times$ faster. What do you check before believing it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Allocations before nanoseconds: run `-benchmem` and read `B/op` and `allocs/op` first. In the capstone's three recorded runs on $60{,}000$ entries over $2{,}000$ unique IPs, the list-scan version allocated $60052$ allocs/op at $512849$–$512851$ B/op *every run*, while its nanoseconds wobbled $105$–$109$ ms/op.
- The map version's allocations held at $60041$ and $412177$–$412178$ B/op across the same three runs, with nanoseconds $5.68$–$5.72$ ms/op. So the portable claims are the inequalities with the workload attached: map nanoseconds below scan nanoseconds, and map bytes below scan bytes, in every recorded run on that workload — not an exact ratio for other machines.
- Sink the result to a package-level variable, or the compiler may prove the work dead and benchmark nothing.
- Build the workload outside the timer (`ResetTimer` after construction), and say what the workload *is* — entries, uniques, paths — because a speedup without a workload is marketing.
- Repeat (`-count=3` or more): a single run's nanoseconds are a dated observation, while allocation counts in these runs never moved.

```go
func BenchmarkSummariseScan(b *testing.B) {
	entries := workloadEntries(60000, 2000)
	b.ResetTimer()
	for b.Loop() {
		benchSink = summariseScan(entries)
	}
```

```text
BenchmarkSummariseScan-8   	      10	 109377757 ns/op	  512849 B/op	   60052 allocs/op
BenchmarkSummariseScan-8   	      10	 106048737 ns/op	  512851 B/op	   60052 allocs/op
BenchmarkSummariseScan-8   	      10	 105389796 ns/op	  512851 B/op	   60052 allocs/op
BenchmarkSummariseMap-8    	     208	   5718311 ns/op	  412178 B/op	   60041 allocs/op
BenchmarkSummariseMap-8    	     210	   5679410 ns/op	  412177 B/op	   60041 allocs/op
BenchmarkSummariseMap-8    	     208	   5719402 ns/op	  412177 B/op	   60041 allocs/op
```

**Follow-up:** Allocs are nearly tied ($60052$ vs $60041$) but bytes and time are not. What is taking the allocation budget?

**Detail worth adding:** The per-entry status-class string: `strconv.Itoa(e.Status/100)+"xx"` allocates once per entry in *both* versions — $60{,}000$ of the $60{,}041$ — so the scan-vs-map difference is only the slice growth ($11$ allocations), hiding under an identical per-entry cost. [[languages/02-go/13-performance-and-runtime|Lesson 13]]'s optimisation pass showed the same shape: built text still allocated $2001$ times for $2000$ dishes, one per number conversion. Name the residue, do not race to `sync.Pool` for it ([[languages/02-go/13-performance-and-runtime|lesson 13]], [[languages/02-go/16-capstone-3-benchmarks-and-shipping|Capstone 3]]).

**Revise:** [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]].

</details>

### Fuzzing, with bounded honesty
<!-- q: interview id="3f7eb07e" level="advanced" hot="1" -->

What does Go fuzzing add beyond your table tests, and how long is long enough to claim anything?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A fuzz target is a test function taking generated input; the seeds you add run as ordinary unit tests forever, and the fuzzer explores mutations beyond them for a bounded `-fuzztime`.
- The claim is always bounded: this bank's parser was fuzzed in a scratch copy for $10$ seconds — about $447{,}601$ executions, PASS — which is evidence about that parser on that day, not a proof.
- The first $10$-second run *failed* at $0.69$ seconds, and the failure is the lesson: my invariant said status must be $100$–$599$, but the spec's `\d{3}` admits `000`. The fuzzer found my wrong assumption, not a parser crash; correcting the invariant to the spec's $0$–$999$ made the rerun pass.
- Fuzz invariants must be spec statements ("never panic", "status is three digits", "re-encoding parses again"), because the fuzzer is tireless at finding the gap between what you wrote and what you meant.
- A failing input is saved as a corpus file and becomes a regression test; delete it and you own the bug again next run.

**Follow-up:** The fuzzer found no crash in $10$ seconds. What have you proved?

**Detail worth adding:** Nothing universal — you have sampled $447{,}601$ inputs near your seeds and found no violation of the stated invariants. That is still worth more than zero samples, and far less than a proof. Interviewers trust the candidate who says "bounded, $10$ seconds, these invariants" over the one who says "fuzzed, so it's safe" ([[languages/02-go/11-testing-and-benchmarking|lesson 11]]).

**Revise:** [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]].

</details>

## Modules and the standard library

### go.mod and minimal version selection
<!-- q: interview id="64f13086" level="intermediate" hot="1" -->

How does Go choose dependency versions when your module and a dependency disagree?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Minimal version selection: the build uses the *lowest* version satisfying every requirement in the module graph — the main module requiring `foo v1.2.0` and a dependency requiring `v1.4.0` builds with `v1.4.0`, even if `v1.9.0` exists.
- Upgrading is therefore explicit: `go get foo@v1.9.0` raises your requirement on purpose, instead of a resolver silently taking the newest.
- `go.mod` records module path and Go version; `go.sum` records the checksums that make a build reproducible. Neither is hand-edited for versions — `go get` and `go mod tidy` are.
- A new major version carries its suffix in the import path (`foo/v2`), so two majors can coexist in one build — the module system makes the breaking change visible in imports.
- The capstone here is the honest special case: standard library only, `go.mod` is three lines, and the whole reproducibility argument is those three lines.

**Follow-up:** MVS picks the minimum. Doesn't that leave you on old, vulnerable versions?

**Detail worth adding:** Only if you never ask otherwise: `go get -u` and explicit requires move the floor deliberately, and review sees the bump as a diff in `go.mod`. The design trades "newest by default" for "nothing changes unannounced" — which is why a Go upgrade review is a paragraph, not a lockfile archaeology expedition ([[languages/02-go/12-modules-and-project-layout|lesson 12]]).

**Revise:** [[languages/02-go/12-modules-and-project-layout|Modules and Project Layout]].

</details>

### Project layout: is pkg/ official?
<!-- q: interview id="90a1deb5" level="intermediate" hot="1" -->

Where do you put `cmd/`, `internal/`, and is `pkg/` required?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `pkg/` is not official. It is a community convention from the pre-modules era; nothing in the toolchain treats it specially.
- `cmd/<name>/main.go` holds one `main` package per binary — the capstone's `cmd/logwatch-go` — kept thin, calling into library packages.
- `internal/` is enforced by the compiler: code under it can be imported only by its parent tree, which is a real boundary, not a naming suggestion.
- The restructured menu module of [[languages/02-go/12-modules-and-project-layout|lesson 12]] is the shape: `cmd/menu` over `internal/menu`, package paths `menu/cmd/menu` and `menu/internal/menu` from `go list`.
- Layout follows importability: if a package has no importer outside the module, it has no business claiming a public `pkg/` path.

**Follow-up:** Why does `internal/` compile-enforce anything that a naming convention does not?

**Detail worth adding:** The import resolver refuses paths crossing the boundary: `internal/menu` is importable only from within the tree rooted at `menu`'s parent. A convention named `pkg/` would happily let any module import your half-finished types and freeze them into your API. The compiler rule is what lets you refactor internals freely ([[languages/02-go/12-modules-and-project-layout|lesson 12]]).

**Revise:** [[languages/02-go/12-modules-and-project-layout|Modules and Project Layout]].

</details>

### Standard-library sufficiency
<!-- q: interview id="3ccdba1b" level="intermediate" hot="2" -->

"Go has no framework, so real services need Gin/Echo." Respond.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `net/http` is a production HTTP server, not a toy you replace on day one: routing, middleware chaining, timeouts on `http.Server`, graceful context — [[languages/02-go/10-the-standard-library|lesson 10]] built the menu handler on it directly.
- Since Go $1.22$, method-aware patterns in `ServeMux` (`GET /dishes/{name}`) removed most of the remaining reason to pull in a router at all; the frameworks section covers what a router still adds.
- The stdlib case is cultural as much as technical: `io.Reader`/`Writer`, `encoding/json`, `log/slog`, `net/http/httptest` compose without a dependency graph, which is why this whole course, capstone included, is standard-library only.
- Reach beyond it with a named gap: a generated client, an ORM's migration story, protobuf — this course names gRPC/protobuf as a gap rather than pretending the stdlib covers it.
- A dependency is a maintenance commitment: every import is someone else's release cadence inside your binary, so the burden of proof sits on the import.

**Follow-up:** When would you actually take Chi or Gin over `net/http`?

**Detail worth adding:** When a feature the router provides — richer middleware ecosystems, specific routing ergonomics your team already knows — outweighs one more module in `go.mod` and its transitive graph. That is a team-and-feature answer, not a capability answer: the backend frameworks subject in this vault takes exactly that position, with `net/http` taught first ([[languages/02-go/10-the-standard-library|lesson 10]]).

**Revise:** [[languages/02-go/10-the-standard-library|The Standard Library]].

</details>

### slog and JSON choices
<!-- q: interview id="b0fd2730" level="intermediate" hot="1" -->

How do you log in Go now, and what does structured logging buy during an incident?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `log/slog` ships with the standard library: handlers render structured records, JSON below, and key-value attributes travel with every line.
- The run below — `logger.Info("dish served", "name", "jollof", "price_cents", 3000)` to a JSON handler — printed one object with time, level, message and both attributes; machines grep key-values at 3 a.m. where prose gets skimmed wrong.
- Keep log calls boring and at boundaries: errors logged once, where context is known, not at every wrapping layer on the way up.
- `encoding/json` marshals exported fields only, and honours backtick tags — the `Dish` struct below is why the keys render as `name` and `price_cents`.
- A nil slice marshals as `null` while an empty one marshals as `[]`, with identical lengths — printed below. For APIs, that difference is a contract decision, not a detail.

```go
package main

import (
	"bytes"
	"fmt"
	"log/slog"
)

func main() {
	var buf bytes.Buffer
	logger := slog.New(slog.NewJSONHandler(&buf, nil))
	logger.Info("dish served", "name", "jollof", "price_cents", 3000)
	fmt.Print(buf.String())
}
```

```text
{"time":"...","level":"INFO","msg":"dish served","name":"jollof","price_cents":3000}
```

And the slice-length twin, from the second programme run beside it:

```go
package main

import (
	"encoding/json"
	"fmt"
)

type Dish struct {
	Name  string   `json:"name"`
	Price int      `json:"price_cents"`
	Tags  []string `json:"tags"`
}

func main() {
	var nilTags Dish
	emptyTags := Dish{Tags: []string{}}
	a, _ := json.Marshal(nilTags)
	b, _ := json.Marshal(emptyTags)
	fmt.Println("nil slice:", string(a))
	fmt.Println("empty slice:", string(b))
	fmt.Println("len both:", len(nilTags.Tags), len(emptyTags.Tags))
}
```

```text
nil slice: {"name":"","price_cents":0,"tags":null}
empty slice: {"name":"","price_cents":0,"tags":[]}
len both: 0 0
```

**Follow-up:** Your handler logs the same error at three layers. What should change?

**Detail worth adding:** Log it once, at the layer that knows what to do about it, with the fields an incident query needs (request ID, route, status). The three identical lines cost disk and, worse, train the reader to skim past the fourth. Wrap with `%w` up the stack for identity, log with `slog` at the edge for evidence ([[languages/02-go/10-the-standard-library|lesson 10]]).

**Revise:** [[languages/02-go/10-the-standard-library|The Standard Library]].

</details>

## Runtime claims

### Escape analysis: measured vs modelled
<!-- q: interview id="c07d3a19" level="advanced" hot="1" -->

"`&T{}` allocates on the heap." True, and how would you prove a specific claim?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- False as stated: escape is about lifetime, not syntax. A `&T{}` that never leaves its function is a stack allocation; `new` versus `&` changes nothing.
- Prove it per function with `go build -gcflags='-m'`: in this run, returning an `Item` by value carried no escape line (stack), returning `&Item{}` into a package-level pointer escaped (`&Item{...} escapes to heap`), and boxing an `Item` into an `any` escaped (`it escapes to heap`).
- The common causes are lifetime causes: returning a pointer to a local that outlives the frame, storing into an interface (every `fmt.Println` boxes), sending a pointer on a channel, a closure capturing by reference.
- Measured lines beat rules of thumb: [[languages/02-go/13-performance-and-runtime|lesson 13]] trimmed its `-m` output to the three functions under test and let the compiler's lines, not the ampersand, be the authority.
- The behavioural consequence is allocation counts, which benchmarks read with `-benchmem` — claim the counts you measured, labelled with the run.

```go
package main

import "fmt"

type Item struct {
	Name       string
	PriceCents int
}

var sinkPtr *Item
var sinkAny any

func stackItem() Item { return Item{Name: "jollof", PriceCents: 3000} }

func heapItem(name string) *Item {
	return &Item{Name: name, PriceCents: 2500}
}

func keepAny(it Item) { sinkAny = it }

func main() {
	it := stackItem()
	sinkPtr = heapItem("rice")
	keepAny(it)
	fmt.Println(it.Name, sinkPtr.Name, sinkAny != nil)
}
```

```text
jollof rice true
./escape.go:13:6: can inline stackItem
./escape.go:15:6: can inline heapItem
./escape.go:16:9: &Item{...} escapes to heap
./escape.go:19:35: it escapes to heap
```

**Follow-up:** Your hot loop logs each iteration with `fmt.Println`. Why does it allocate even though nothing is returned?

**Detail worth adding:** Each argument is boxed into the `any` parameter of `Println` — the interface-store cause, escaping at the call — so the log line is an allocation per argument per iteration. That is why [[languages/02-go/13-performance-and-runtime|lesson 13]]'s allocation-first reading often finds the logger inside the profile before it finds the algorithm ([[languages/02-go/13-performance-and-runtime|lesson 13]]).

**Revise:** [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]].

</details>

### The allocator's order of attack
<!-- q: interview id="4110dac3" level="advanced" hot="1" -->

Old article: "turn `GOGC` up and add a `sync.Pool`, that's Go performance tuning." Your response?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Allocate less first; tune the collector second. [[languages/02-go/13-performance-and-runtime|Lesson 13]]'s measured pass is the order executed: preallocate slices and maps at known sizes, build strings with a `strings.Builder`, convert numbers with `strconv` — then re-measure.
- The numbers: built text allocated $40680$ B/op against the naive shape's $27571374$ B/op in the recorded run, an inequality that held across repetitions while nanoseconds wobbled. No collector knob produces that gap; removing allocations does.
- `sync.Pool` sits third for a reason: it is cleared on every GC cycle and guarantees no reuse, so it earns its complexity only on a measured hot path. [[languages/02-go/13-performance-and-runtime|Lesson 13]] demonstrated the pool cycle and explicitly declined to adopt it.
- `GOGC` trades heap-growth headroom against collection frequency at the margins, and `GOMEMLIMIT` is the modern soft ceiling worth setting just under a container limit — deployment hygiene after the shapes are measured, not instead of measuring.
- And check the goroutine profile before the heap when memory climbs while CPU is low: a leak looks like memory growth but is usually a scheduling problem.

**Follow-up:** Your profile shows `runtime.memmove` on top. Which line of your code is that, in effect?

**Detail worth adding:** The `+=` in a string-building loop, copying the whole growing string on every concatenation — [[languages/02-go/13-performance-and-runtime|lesson 13]]'s heap profile put $99.58\%$ of allocated space inside the same naive function, the two profiles telling one story in two currencies. Replace the concatenation with a builder and the memmove collapses with the allocation count ([[languages/02-go/13-performance-and-runtime|lesson 13]]).

**Revise:** [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]].

</details>

## Related
- [[languages/02-go/interview/01-language-and-errors|Language and Errors]] — the fakes and interfaces these tests lean on
- [[languages/02-go/interview/02-concurrency-and-runtime|Concurrency and Runtime]] — `-race`, the scheduler, the corrected `GOMAXPROCS`
- [[languages/02-go/16-capstone-3-benchmarks-and-shipping|Capstone 3]] — the scan-vs-map pair measured on $60{,}000$ entries

*Source: [reference] — code run on `go1.26.10-X:nodwarf5` (see the bank index); benchmark digits are per-run observations with the workload attached, never promises.*
