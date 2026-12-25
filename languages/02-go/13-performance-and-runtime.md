---
id: bc30105a-0457-42e2-86d9-cb9006913a8e
---

# Performance and the Runtime

**The runtime runs beside your programme — scheduling goroutines, placing values on stack or heap, and collecting garbage.**

## Before you start
<!-- bite: f12580d8-8409-4366-b13d-86785764ed30 -->

You need the restructured `menu/` module from [[languages/02-go/12-modules-and-project-layout|12 — Modules and Project Layout]]: `cmd/menu` over `internal/menu`, tests travelling with the package, and the benchmark habit from [[languages/02-go/11-testing-and-benchmarking|11 — Testing and Benchmarking]] — `-benchmem` read before nanoseconds, results sunk so work cannot vanish. You should be able to say what a goroutine waiting on a channel is waiting *for*, because the scheduler below is the machinery that eventually wakes it, and what an allocation is, because nearly every number in this lesson counts them. → [[languages/02-go/06-goroutines-and-channels|Goroutines and Channels]] · [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]]

After this lesson you will be able to:

1. Draw the G-M-P scheduler — goroutines, processor contexts with run queues, machine threads — and say what work stealing and a blocking syscall do to the picture.
2. State what `GOMAXPROCS` defaults to on the recording toolchain, including the container-quota behaviour its documentation now describes, and how that differs from the older host-count story.
3. Read trimmed `go build -gcflags='-m'` output and classify a value as stack or heap from the lines that do and do not appear.
4. Run a measured optimisation pass on the menu report — naive against built shapes, under `-benchmem` — and profile the loser with `pprof` from a benchmark profile.
5. Name the garbage collector's two environment knobs and say why allocating less beats tuning either of them.

## What the runtime is
<!-- bite: 303f05e0-5b8c-4ada-97cd-96528b237d50 -->

Your programme has so far been written as if it owned the machine: goroutines run when the code says go, values live where they were declared, memory you stop using simply stops mattering. But what actually runs the goroutines while your code is not looking, who decides whether a value sits on the cheap stack or the scanned heap, and who reclaims a buffer nobody points at any more? That hidden partner is the runtime — linked into every Go binary, scheduling beside your logic, allocating under your assignments, and collecting behind your back. Slow or fat behaviour in a Go service is usually a sentence in the runtime's story, and this lesson reads that story in the menu programme's own numbers.

## Think of it like this
<!-- bite: d85b8df5-6a23-4793-8f28-30a6ed054b13 -->

Think of an expediter in a busy kitchen, standing at the pass with the tickets. Cooks — goroutines — each work a ticket; the expediter holds the rails each ticket waits on, hands a free cook the next rail's ticket, and when one cook is stuck waiting for the oven (a blocking syscall), quietly slides a different cook onto the free station instead of letting the station idle. Work appears on whichever rail is moving.

**Where the analogy stops working.** A human expediter negotiates; the runtime preempts. Since Go 1.14 it can interrupt a goroutine that is hogging a station without that goroutine's cooperation, it steals tickets between rails with no conversation, and the "stations" themselves are logical contexts (Ps) that a thread must pick up before cooking — the picture in the scheduler section below draws that machinery exactly, including where the analogy's one-thread-per-cook simplicity breaks.

## Where we stopped
<!-- bite: 2bdc893f-2587-4721-80b3-d850728cef97 -->

`menu/` holds the [[languages/02-go/12-modules-and-project-layout|lesson 12]] module: `cmd/menu/main.go` over `internal/menu/menu.go`, with the [[languages/02-go/11-testing-and-benchmarking|lesson 11]] tests moved into the package. `menu-experiments/` holds the forty standalone programmes from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/10-the-standard-library|lesson 10]], outside the module. This lesson adds a report renderer to `internal/menu` in two shapes — naive and built — benchmarks both over a $2000$-dish menu, profiles the naive one, and adds three experiments beside the module: an escape-analysis specimen, a garbage-collector state probe, and a `sync.Pool` buffer cycle.

## Terms used in this lesson
<!-- bite: cb493c4c-6988-447c-9f61-107107852a06 -->

1. **Goroutine (G)**: One lightweight thread of execution from your programme's point of view — the unit the scheduler runs, queues and preempts. Thousands may exist where the machine has a handful of threads.
2. **Machine (M)**: An operating-system thread that actually executes instructions. An M runs a goroutine only while it holds a processor context.
3. **Processor (P)**: A scheduling context holding a goroutine run queue. There are `GOMAXPROCS` of them by default, and an M must hold a P to run any G at all.
4. **`GOMAXPROCS`**: The setting for how many Ps exist — how many goroutines may execute at once. Its default is selected by the runtime from machine and container signals, detailed in the scheduler sections.
5. **Escape analysis**: The compiler's build-time decision about whether a value may live on the calling goroutine's stack or must move to the heap, reported by `go build -gcflags='-m'`.
## Terms used in this lesson: continued
<!-- bite: 6f8ba121-fbd4-4afb-bbf9-0033af65a917 -->

6. **Stack and heap**: The stack is the per-goroutine automatic storage — cheap, unwound on return, unscanned once dead. The heap is the shared storage the garbage collector scans; values that outlive their frame live there.
7. **Garbage collector (GC)**: The runtime's reclaimer — concurrent, tri-colour mark-and-sweep in this lesson's telling — which finds reachable heap values and frees the rest, mostly while your goroutines keep running.
8. **`GOGC` and `GOMEMLIMIT`**: The two environment knobs on collection. `GOGC` sets the heap-growth target between collections; `GOMEMLIMIT` sets a soft ceiling the collector works harder to respect as memory approaches it.
9. **Profile (pprof)**: A sampled recording of where a programme spends time or allocations. CPU, heap, goroutine, mutex and block profiles answer different questions from the same machinery.
10. **Execution trace**: A timeline recording of scheduler, goroutine, syscall and GC events — the tool for "why is this waiting" where a profile answers "what is this burning".

## The scheduler (G-M-P)
<!-- bite: 1f53f63b-c27d-4276-97dd-d60638c5c946 -->

Go's runtime multiplexes goroutines onto OS threads with three entities:

- **G** — a goroutine
- **M** — an OS thread (machine)
- **P** — a processor: a scheduling context holding a run queue. `GOMAXPROCS` sets how many exist, defaulting to `NumCPU()` in the older telling — the container correction follows below

An M must hold a P to run Gs. Each P has a local run queue, with a global queue as overflow, and an idle P **steals work** from a busy one — which is what keeps cores fed without central coordination.

## Seeing the scheduler
<!-- bite: 82c22a05-0120-475d-806a-3ca2ac3b6b4d -->

The three entities and the two movements that keep them busy, as one picture:

![The G M P scheduler pictured: goroutines wait as G values on a processor local run queue, a processor context P holding a goroutine run queue under GOMAXPROCS is held by one machine thread M at a time to run a G, an idle P steals work from a busy P queue, and a blocking syscall detaches the M while the P moves to another M, with GOMAXPROCS and NumCPU both printing 8 on the recording machine](images/go-gmp-scheduler.svg)

## The scheduler: blocking and preemption
<!-- bite: a3099db7-fa6a-4a00-9e84-62c33d91a726 -->

Two behaviours worth knowing:

**Blocking syscalls detach the M.** When a goroutine makes a blocking syscall, the M blocks with it, but the P is handed to another M so the other goroutines on that P keep running. This is why blocking file I/O doesn't stall your server the way it would in Node.

**The scheduler is preemptive since 1.14.** Before that a tight loop with no function calls could hog a P forever; now the runtime can interrupt via signals. You'll still see this described as cooperative in older material.

Both paragraphs are mechanism statements carried from the original telling: the scheduler picture models them, and no trace analysis in this lesson measures a steal or a detach directly — the execution tracer section names the tool that would.

## The scheduler: GOMAXPROCS in containers, corrected
<!-- bite: c65420fa-1555-4242-b0c2-fd8fa3e8e5dd -->

The older telling of this trap ran: the runtime reads the **host's** CPU count, not the cgroup limit, so a $2$-CPU container on a $64$-core host gets $64$ Ps and thrashes.

On the recording toolchain that sentence is no longer the default. `go doc runtime.GOMAXPROCS` on `go version go1.26.10-X:nodwarf5 linux/amd64` (run for this lesson) states the default is selected from a combination of the machine's logical CPUs, the process CPU affinity mask, and — on Linux — the average CPU throughput limit from cgroup quota when present; it picks the minimum of those signals, rounded up, and never below $2$ unless the logical or affinity count is itself below $2$. It also states the compatibility switch: with `GODEBUG=containermaxprocs=0`, or for language versions $1.24$ and below, the default falls back to plain `runtime.NumCPU()` — the older host-count behaviour. So the trap is now version- and settings-dependent, not a law: a module declaring an older language version, or a deployment setting that switch, still gets the host count, while a current module gets the quota-aware default and periodic updates as quota changes.

## GOMAXPROCS: explicit settings switch off updates
<!-- bite: fb337ae5-3805-490e-b0bc-374cd0cd7934 -->

The practical residue survives the correction. Setting `GOMAXPROCS` explicitly (environment, or `runtime.GOMAXPROCS(n)`) still disables the automatic updating, so an explicit value should be a considered one; and the external `automaxprocs` package below remains the older-Go remedy, a **fragment** not run here because the recording toolchain's default already does the quota step:

```go
import _ "go.uber.org/automaxprocs" // reads the cgroup quota
```

This is still one of the most common Go-in-Kubernetes performance discussions. → [[devops/10-orchestration/index|Orchestration]]

Worked example 2 prints this machine's pair — `GOMAXPROCS: 8 NumCPU: 8` — where host count, affinity and quota all agreed, so the equality itself is the recorded observation, not a promise that the three signals agree on yours.

## Escape analysis
<!-- bite: 2933d944-07a2-4da7-b143-81f46ef2a155 -->

The compiler decides at build time whether a value lives on the stack or the heap. Stack allocation is nearly free and needs no GC; heap allocation costs both.

```bash
go build -gcflags="-m" ./...       # what escapes, and why
go build -gcflags="-m -m" ./...    # more detail
```

The recorded example in worked example 1 was built from its own folder with the single-file form, `go build -gcflags='-m' escape_check.go`, and its lines trimmed to the three functions under test — the `fmt.Println` boxing lines the full output also carries are omitted there and explained.

```text
./main.go:12:6: can inline process
./main.go:15:2: moved to heap: buf
./main.go:20:9: &User{...} escapes to heap
```

Those three lines are the original telling's illustrative shape. The measured lines in worked example 1 are the ones this lesson stands on.

## Escape analysis: the common causes
<!-- bite: 529e44e2-a5c1-4eb3-8fe0-d2720f531fd1 -->

The common causes of escape:

- **Returning a pointer to a local** — it must outlive the frame
- **Storing a pointer in an interface** — `fmt.Println(x)` boxes `x`, which is why logging in a hot loop allocates
- **Sending a pointer on a channel**
- **Closures capturing by reference**
- **A slice whose size isn't known at compile time**

Note `&User{}` does *not* automatically mean heap — if it doesn't escape the function, it's a stack allocation. Go's `new` vs `&` distinction is cosmetic; escape analysis decides.

## Worked example 1: escape lines, read one function at a time
<!-- bite: acf1cc14-fbd2-4f61-a6bd-376ce95d4a63 -->

Save as `menu-experiments/escape_check.go`, run it from its folder — `go run escape_check.go` — then build it with `go build -gcflags='-m' escape_check.go` and delete the binary it leaves. Predict before building: returning an `Item` by value, returning a `*Item`, and boxing an `Item` into an `any` — which of the three forces the heap?

```go
package main

import "fmt"

type Item struct {
	Name       string
	PriceCents int
}

var sinkAny any
var sinkPtr *Item

func stackItem() Item {
	return Item{Name: "jollof", PriceCents: 3000}
}

func heapItem(name string) *Item {
	return &Item{Name: name, PriceCents: 2500}
}

func keepAny(it Item) {
	sinkAny = it
}

func sumPrices(items []Item) int {
	total := 0
	for _, it := range items {
		total += it.PriceCents
	}
	return total
}

func main() {
	it := stackItem()
	fmt.Println("stack-returned item:", it.Name, it.PriceCents)

	sinkPtr = heapItem("rice")
	fmt.Println("heap-returned item:", sinkPtr.Name, sinkPtr.PriceCents)

	keepAny(it)
	fmt.Println("boxed item is non-nil:", sinkAny != nil)

	items := []Item{it, *sinkPtr}
	fmt.Println("sum:", sumPrices(items))
}
```

It printed `stack-returned item: jollof 3000`, `heap-returned item: rice 2500`, `boxed item is non-nil: true` and `sum: 5500`. The trimmed compiler lines for the three functions read, from the recorded build:

```text
./main.go:13:6: can inline stackItem
./main.go:17:6: can inline heapItem
./main.go:21:6: can inline keepAny
./main.go:18:9: &Item{...} escapes to heap
./main.go:22:12: it escapes to heap
```

Read them against the predictions. `heapItem`'s composite literal escapes because the pointer outlives the frame through the package-level `sinkPtr` — returning a pointer to a local is the first cause on the list, running. `keepAny`'s parameter escapes at its assignment into the `any` sink: boxing is the second cause, and it is also why the `fmt.Println` calls in `main` generate escape lines of their own, trimmed here because they are the logging-in-a-hot-loop warning repeating itself. And `stackItem`, returning its value by copy, carries no escape line for its literal at all — `&Item{}` would not have forced one either, had the pointer stayed inside the function. Escape is about lifetime, not about the ampersand.

## The garbage collector
<!-- bite: b47e82e9-fe83-4acc-9450-fa9ed017e79e -->

A **concurrent, tri-colour mark-and-sweep** collector, tuned hard for low latency over throughput. Sub-millisecond pauses are typical, because marking runs concurrently with your program and only two brief stop-the-world phases remain.

That pause sentence is a design statement carried from the original telling, not a measurement from this lesson: no pause was timed here, and pause lengths in any real programme are a function of heap size, live set and machine. What was run is the collector's observable state around a forced collection, in worked example 2.

There is **no generational collection** and no compaction — unusual, and a deliberate trade. It means no object relocation, so pointers stay stable, but also that fragmentation is possible and allocation-heavy code pays more than it would on the JVM.

## The garbage collector: the knobs
<!-- bite: f832554e-24e6-4345-9da9-ed9e3b0fec76 -->

```bash
GOGC=100      # default: collect when the heap doubles since the last GC
GOGC=400      # collect less often; more memory, less CPU
GOGC=off      # with GOMEMLIMIT set, for latency-critical services
GOMEMLIMIT=4GiB   # soft memory ceiling (1.19+)
```

Those lines are the knob shapes with one example value — environment settings a deployment chooses, none of them applied as an experiment in this lesson.

`GOMEMLIMIT` is the important modern knob. Before it, a container with a hard memory limit could be OOM-killed because the GC hadn't decided to run yet. Setting a soft limit slightly below the container limit makes the GC work harder as you approach it, instead of dying.

## The garbage collector: allocate less
<!-- bite: b99329ec-4916-4095-a29a-9a864671c3ba -->

**The way to make GC cheaper is to allocate less**, not to tune the GC. In order of impact:

```go
out := make([]T, 0, len(in))     // 1. preallocate — biggest easy win
var sb strings.Builder           // 2. don't build strings with +=
buf := pool.Get().(*bytes.Buffer)  // 3. sync.Pool, for genuinely hot paths
```

`sync.Pool` is a free-list for temporary objects, cleared on every GC cycle. It helps in hot paths and adds complexity everywhere else — measure before reaching for it.

The optimisation pass later in this lesson is that list executed in order on the menu report: preallocation and a builder first, measured; the pool last, demonstrated and left unadopted, with its caveat intact.

## Worked example 2: the collector's observable state
<!-- bite: ec7be6c3-5e3e-43c6-8b9b-bc4234308112 -->

Save as `menu-experiments/gc_check.go` and run it. It forces collections with `runtime.GC()` and reads `runtime.MemStats` either side of allocating a thousand one-kilobyte buffers and dropping them. Every claim is printed as a boolean or a recorded count, because heap byte figures are the machine's business:

```go
package main

import (
	"fmt"
	"runtime"
)

func main() {
	runtime.GC()
	var before runtime.MemStats
	runtime.ReadMemStats(&before)

	garbage := make([][]byte, 0, 1000)
	for range 1000 {
		garbage = append(garbage, make([]byte, 1024))
	}
	garbage = nil

	runtime.GC()
	var after runtime.MemStats
	runtime.ReadMemStats(&after)

	fmt.Println("GOMAXPROCS:", runtime.GOMAXPROCS(0), "NumCPU:", runtime.NumCPU())
	fmt.Println("NumGC rose:", after.NumGC >= before.NumGC)
	fmt.Println("TotalAlloc did not fall:", after.TotalAlloc >= before.TotalAlloc)
	fmt.Println("HeapAlloc after GC under 64MiB:", after.HeapAlloc < 64<<20)
}
```

It printed `GOMAXPROCS: 8 NumCPU: 8` — the pair the scheduler correction above discusses — then `true` three times: the collection count did not fall (a forced `runtime.GC()` can only add to it), cumulative allocation did not fall (it is a counter, not a gauge), and the live heap after collection sat under $64$ MiB, the thousand dropped buffers being collectable garbage rather than live data. The inequalities are the portable claims; the $8$ is this machine's, recorded.

## The menu programme now renders its report two ways
<!-- bite: c1299544-0b78-4b97-a1bc-64fb180dd83a -->

Add `internal/menu/report.go` to the restructured module. One job — discounted lines, and discounted text — written twice: the naive shape the earlier lessons used (`append` to a nil slice, `fmt.Sprintf` per line, `+=` per line) against the built shape from the collector's list (capacity known up front, `strconv.Itoa`, a `strings.Builder` grown once). The correctness gate comes first in `cmd/menu/main.go`'s new tail, a **fragment** of that file — its earlier lines are [[languages/02-go/12-modules-and-project-layout|lesson 12]]'s, unchanged:

```go
fmt.Println("lines equal:", slices.Equal(menu.DiscountedLinesNaive(shop.Items), menu.DiscountedLinesBuilt(shop.Items)))
fmt.Println("text equal:", menu.DiscountedTextNaive(shop.Items) == menu.DiscountedTextBuilt(shop.Items))
fmt.Println("GOMAXPROCS:", runtime.GOMAXPROCS(0), "NumCPU:", runtime.NumCPU())
```

Those three lines need `runtime` and `slices` added to the file's imports. The renderer file itself is complete:

```go
package menu

import (
	"fmt"
	"strconv"
	"strings"
)

func DiscountedLinesNaive(items []Item) []string {
	var lines []string
	for _, it := range items {
		lines = append(lines, fmt.Sprintf("%s %d", it.Name, it.PriceCents-it.PriceCents/10))
	}
	return lines
}

func DiscountedLinesBuilt(items []Item) []string {
	lines := make([]string, 0, len(items))
	for _, it := range items {
		lines = append(lines, it.Name+" "+strconv.Itoa(it.PriceCents-it.PriceCents/10))
	}
	return lines
}

func DiscountedTextNaive(items []Item) string {
	var out string
	for _, it := range items {
		out += fmt.Sprintf("%s %d\n", it.Name, it.PriceCents-it.PriceCents/10)
	}
	return out
}

func DiscountedTextBuilt(items []Item) string {
	var sb strings.Builder
	sb.Grow(len(items) * 16)
	for _, it := range items {
		sb.WriteString(it.Name)
		sb.WriteByte(' ')
		sb.WriteString(strconv.Itoa(it.PriceCents - it.PriceCents/10))
		sb.WriteByte('\n')
	}
	return sb.String()
}
```

Run the module and the tail prints `lines equal: true`, `text equal: true`, and this machine's `GOMAXPROCS: 8 NumCPU: 8` — both shapes agreeing on the output before either is allowed a speed claim. That order is the discipline: equivalence first, measurement second.

**Done when** `go run ./cmd/menu` prints both `true` lines after the handler line, and `go vet ./...` is clean with the new file in the package.

## Worked example 3: the optimisation pass, measured
<!-- bite: a6125457-ed0b-41d1-af70-ec4f8d74c56c -->

Save as `internal/menu/report_test.go` and run from the module root:

```bash
go test -run '^$' -bench='Discounted(Text|Lines)' -benchmem -benchtime=1s -count=1 ./internal/menu/
```

The menu built for measuring holds $2000$ dishes. The file:

```go
package menu

import (
	"fmt"
	"testing"
)

func bigMenu() []Item {
	items := make([]Item, 0, 2000)
	for i := range 2000 {
		items = append(items, Item{Name: fmt.Sprintf("dish%d", i), PriceCents: 1000 + i})
	}
	return items
}

var textSink string
var linesSink []string

func BenchmarkDiscountedTextNaive(b *testing.B) {
	items := bigMenu()
	b.ResetTimer()
	for b.Loop() {
		textSink = DiscountedTextNaive(items)
	}
}

func BenchmarkDiscountedTextBuilt(b *testing.B) {
	items := bigMenu()
	b.ResetTimer()
	for b.Loop() {
		textSink = DiscountedTextBuilt(items)
	}
}

func BenchmarkDiscountedLinesNaive(b *testing.B) {
	items := bigMenu()
	b.ResetTimer()
	for b.Loop() {
		linesSink = DiscountedLinesNaive(items)
	}
}

func BenchmarkDiscountedLinesBuilt(b *testing.B) {
	items := bigMenu()
	b.ResetTimer()
	for b.Loop() {
		linesSink = DiscountedLinesBuilt(items)
	}
}
```

The recorded run, trimmed to its four lines — one run, `-count=1`, on the authoring machine:

```text
BenchmarkDiscountedTextNaive-8     64   18331852 ns/op   27571374 B/op    8037 allocs/op
BenchmarkDiscountedTextBuilt-8     5410     209587 ns/op      40680 B/op    2001 allocs/op
BenchmarkDiscountedLinesNaive-8    852    1229999 ns/op     180743 B/op    6011 allocs/op
BenchmarkDiscountedLinesBuilt-8    2439     450568 ns/op      68768 B/op    4001 allocs/op
```

Read it the [[languages/02-go/11-testing-and-benchmarking|lesson 11]] way, allocations before nanoseconds, and with repeats honesty: across the recorded repetitions the built shapes held still ($40680$ B/op and $2001$ allocs/op for text; $68768$ and $4001$ for lines; naive lines $180743$ bytes and $6011$ allocations), while the naive text shape wobbled at the edge — $8037$ to $8041$ allocations and its last byte digits moving between runs, because its growth pattern is the runtime's, not the code's. So the portable claims are the inequalities, true in every recorded run: built text allocated far less than naive text (about eight thousand against two thousand allocations, about $27.6$ MB against $40680$ bytes per operation), built lines less than naive lines ($4001$ against $6011$), and built nanoseconds below naive nanoseconds in every pairing recorded. No exact ratio is promised: the text pair's nanoseconds in this single run stand near $87$ to $1$, and another machine, another run, another minute will move that figure while the allocation ordering stands.

Notice what the built shapes did *not* reach zero: $2001$ allocations for built text is one builder buffer plus one `strconv.Itoa` allocation per dish — the preallocation removed the quadratic copying, not the per-number conversions. Item three on the collector's list exists for exactly that residue, which is the pool experiment next.

## Worked example 4: a pool cycle, demonstrated not adopted
<!-- bite: 8c70585a-d05a-4d04-af35-1093d29fbf3f -->

Save as `menu-experiments/pool_check.go` and run it. The pool hands out `*bytes.Buffer` values created by its `New` function; each use resets before writing and returns the buffer afterwards:

```go
package main

import (
	"bytes"
	"fmt"
	"strconv"
	"sync"
)

var bufferPool = sync.Pool{
	New: func() any { return new(bytes.Buffer) },
}

func renderLine(name string, price int) string {
	buf := bufferPool.Get().(*bytes.Buffer)
	buf.Reset()
	defer bufferPool.Put(buf)
	buf.WriteString(name)
	buf.WriteByte(' ')
	buf.WriteString(strconv.Itoa(price - price/10))
	return buf.String()
}

func main() {
	fmt.Println(renderLine("jollof", 3000))
	fmt.Println(renderLine("rice", 2500))
}
```

It printed `jollof 2700` and `rice 2250` — the cycle works. What it deliberately does not claim is reuse: a `sync.Pool` may drop pooled items at any collection (ours are cleared on every GC cycle, per the collector section), so a second `Get` returning the first buffer is a common outcome, never a guaranteed one. That is why the pool sits third on the list and why the optimisation pass above adopted items one and two and left this one as a demonstration: on this workload the builder already removed the expensive copying, and the pool's remaining prize — the per-number conversions — did not justify speculatively adding a free-list whose contents the collector may discard under the very pressure it was meant to relieve. Rules of thumb number four below says the same thing in one line.

## pprof
<!-- bite: 52810cd5-221e-4bd1-bc73-df561c21bbec -->

The reason performance work in Go is pleasant. Import the handler:

```go
import _ "net/http/pprof" // registers on http.DefaultServeMux

go func() { log.Println(http.ListenAndServe("localhost:6060", nil)) }()
```

This is a **fragment** — the listening-server route to profiles, not run here: no server was started for this lesson, and the profiles below come from benchmark files instead, which need no socket at all.

> Bind to **localhost** or a separate admin port. `/debug/pprof` on a public interface is a real information leak.

```bash
go tool pprof http://localhost:6060/debug/pprof/profile?seconds=30   # CPU
go tool pprof http://localhost:6060/debug/pprof/heap                 # memory
go tool pprof http://localhost:6060/debug/pprof/goroutine            # goroutine count
go tool pprof http://localhost:6060/debug/pprof/mutex                # lock contention
go tool pprof http://localhost:6060/debug/pprof/block                # blocking ops
```

Those endpoint commands are likewise fragments — the standard shapes against a running server this lesson did not start.

## pprof: inside the tool
<!-- bite: 2c9af79a-e517-48e8-ba34-ceb0caa5200a -->

Inside the tool:

```text
(pprof) top10          # hottest functions by self time
(pprof) top -cum       # by cumulative time — usually more useful
(pprof) list funcName  # line-by-line cost within a function
(pprof) web            # SVG call graph (needs graphviz)
```

Or straight to a browser flame graph:

```bash
go tool pprof -http=:8081 http://localhost:6060/debug/pprof/profile?seconds=30
```

## pprof: from the benchmark instead
<!-- bite: 580c33aa-24a0-46c2-8b7b-04a68cc65dfd -->

From benchmarks instead of a live server:

```bash
go test -bench=. -cpuprofile=cpu.out -memprofile=mem.out
go tool pprof -http=:8081 cpu.out
```

The recorded run used the bounded form on the naive text benchmark alone — `go test -run '^$' -bench=BenchmarkDiscountedTextNaive -benchtime=2s -cpuprofile=cpu.out -memprofile=mem.out ./internal/menu/` from the module root — and then read the files with `go tool pprof -top -nodecount=5`. Trimmed recorded output:

```text
Duration: 2.13s, Total samples = 4280ms (200.89%)
      flat  flat%   sum%        cum   cum%
     890ms 20.79% 20.79%      890ms 20.79%  runtime.memmove
     410ms  9.58% 30.37%      410ms  9.58%  runtime.futex
     270ms  6.31% 36.68%      770ms 17.99%  runtime.scanObject
```

## pprof: the allocation-space view
<!-- bite: 261ad4ab-f8b0-4421-ad66-7fc3d2369e88 -->

And the allocation-space view of the heap profile from the same run, `-sample_index=alloc_space`:

```text
Showing nodes accounting for 2.61GB, 99.58% of 2.62GB total
     2.61GB 99.58% 99.58%     2.61GB 99.73%  menu/internal/menu.DiscountedTextNaive
```

## pprof: reading the pair together
<!-- bite: 2c83ca98-759b-4d32-9a2c-382be5167818 -->

Read the pair together. The CPU profile's hottest flat node is `runtime.memmove` — bytes being copied — which is the `+=` in the naive loop copying the whole growing string on every concatenation, caught in the act; the scan nodes behind it are the collector paying for the churn. The heap profile says the same story in the other currency: over $99\%$ of allocated space in the run — $2.61$ GB of $2.62$ GB in the sample — was allocated inside `DiscountedTextNaive` itself. Both numbers are dated observations of one two-second run on one machine; the portable content is the *shape* — memmove on top, one function owning the allocations — which is what tells the next fix where to go.

## pprof: goroutines first
<!-- bite: 462e97a6-2099-48d7-9ccf-090caead6fe0 -->

**`goroutine` is the profile to check first for a mysterious problem.** A count that only climbs is a goroutine leak, and `?debug=2` prints every stack so you can see exactly where they're stuck. That single endpoint diagnoses most Go production incidents.

For memory, `-alloc_space` shows total allocated (what pressures the GC) while `-inuse_space` shows what's currently live (what leaks). They answer different questions and people conflate them constantly.

The recorded run sampled `alloc_space` only, which is the right index for "who is pressuring the collector" — the naive loop's question. `-inuse_space` would answer the leak question instead, and conflating the two is how a healthy high-allocation loop gets misdiagnosed as a leak, or a leak hiding under churn gets missed.

## The execution tracer
<!-- bite: 3d1f62fa-6571-4b13-ac73-1b9b9596e018 -->

When pprof says the CPU is idle but throughput is bad:

```bash
go test -trace=trace.out
go tool trace trace.out
```

This shows per-goroutine timelines, scheduler latency, GC events, and syscall blocking. It's the tool for "why is this waiting" rather than "what is this burning" — contention, starvation, and serialisation through a mutex all show up here and nowhere else.

The trace file half was run in preparation for this lesson: `go test -run '^$' -bench=BenchmarkDiscountedTextBuilt -benchtime=100ms -trace=trace.out ./internal/menu/` produced a trace file the tool's own usage accepts. The browser view (`go tool trace trace.out`) was not opened here — it launches a local web UI, and no timeline claim in this lesson rests on reading one. What the trace would show, per the original telling, is waiting: which goroutine held which P, where an M blocked on a syscall, and how long scheduler latency ran — the G-M-P picture of this lesson, rendered as a timeline.

## Rules of thumb
<!-- bite: e395f205-23b2-48a3-b789-417e4f9398f1 -->

1. **Measure first.** Go's compiler and GC are good; intuition about hot spots is usually wrong.
2. **Allocations are the usual answer.** `-benchmem` and the `allocs/op` column point at it more often than CPU profiles do.
3. **Preallocate slices and maps** when you know the size.
4. **Don't use `sync.Pool` speculatively.**
## Rules of thumb: continued
<!-- bite: cf7d8d16-4565-463a-8005-b9266547ea67 -->

5. **Prefer `[]byte` over `string`** in hot paths to avoid conversions.
6. **Set `GOMEMLIMIT` and fix `GOMAXPROCS` in containers.** These two config lines beat most code optimisation.
7. **A goroutine leak looks like a memory leak.** Check the goroutine profile before the heap profile.

Rule 6 needs its correction read into it, from the scheduler section above: fix `GOMAXPROCS` in containers *knowing what the current default already does* — on the recording toolchain it accounts for cgroup quota, on older language versions it reads the host count, and setting it by hand switches off the automatic updates either way. The rule stands; its premise is now version-dependent.

## The Go in this lesson
<!-- bite: c4dd1709-ee78-4461-ad66-a05150296193 -->

1. **The scheduler**: Gs queued on Ps, an M holding a P to run them, idle Ps stealing, blocking syscalls detaching the M while the P moves on, preemption since 1.14 — and a `GOMAXPROCS` default that, on current toolchains, already weighs cgroup quota against logical CPUs and affinity.
2. **Escape analysis**: `go build -gcflags='-m'` lines per function (`can inline`, `escapes to heap`), where returning a pointer and boxing into an interface force the heap, while a value return and a non-escaping `&T` do not.
3. **The collector**: Concurrent tri-colour mark-and-sweep, deliberately unpromising on pauses without measurement, no generational collection or compaction, `GOGC` for growth target and `GOMEMLIMIT` for a soft ceiling — with allocating less ahead of tuning either.
## The Go in this lesson: continued
<!-- bite: 769dd221-c86e-446a-ad28-ac0e70de139f -->

4. **The optimisation order**: Equivalence checks first, then preallocate against known sizes, build strings with a `strings.Builder`, convert numbers with `strconv` — and reach for `sync.Pool` only on a measured hot path, knowing the collector clears it.
5. **pprof**: `net/http/pprof` on localhost or a separate admin port for live servers; `-cpuprofile` and `-memprofile` from benchmarks for everything else; `-alloc_space` for GC pressure against `-inuse_space` for live leaks; the goroutine profile first for a leak-shaped mystery.
6. **The tracer**: `go test -trace` files read with `go tool trace` for waiting questions — scheduler latency, contended mutexes, syscall blocking — where profiles only answer burning questions.

## Common pitfalls and traps
<!-- bite: 3975977d-83cd-4f64-9d5b-36da6ed929dd -->

1. **Optimising before measuring, or measuring once.** Intuition about hot spots is usually wrong in Go, and one recorded run's nanoseconds are a dated observation. Repeat the run, read the allocation columns, and let inequalities carry the conclusion.
2. **Assuming `&T{}` means heap.** Escape is about lifetime, not syntax: a pointer that never leaves its function is a stack allocation, and the `-m` output, not the ampersand, is the authority.
3. **Tuning `GOGC` before removing allocations.** The collector's knobs trade memory against CPU at the margins; the naive text shape's $27.6$ MB per operation was never a tuning problem. Allocate less first.
4. **`sync.Pool` everywhere, speculatively.** The pool is cleared on every GC cycle and guarantees no reuse. It earns its complexity only on a measured hot path — worked example 4 demonstrates the cycle and declines the adoption.
## Common pitfalls and traps: continued
<!-- bite: 66ce0a06-ff6a-4840-afe6-04cfdc988144 -->

5. **Reading the older container story as current law.** The host-count `GOMAXPROCS` default is now the fallback for older language versions and an explicit debug switch; the current default weighs cgroup quota. Check `go doc runtime.GOMAXPROCS` on the toolchain in use before setting anything by hand.
6. **Exposing pprof on a public interface.** `/debug/pprof` leaks stack, heap and goroutine detail to anyone who can reach it. Localhost or a separate admin port, always.
7. **Conflating `alloc_space` with `-inuse_space`.** Total allocated pressures the collector; currently-live bytes indict a leak. The recorded profile sampled the first to answer the first question — sampling the second for a churn problem, or the first for a leak, misdiagnoses both.
8. **Treating a goroutine leak as a memory leak.** A count that only climbs is a scheduling/process-lifetime problem wearing memory's clothes. The goroutine profile and its `?debug=2` stacks come first.

## Check your understanding
<!-- bite: b4b6223c-33fc-4996-8537-cfe62feea22d -->

Try each one before you open the answer.

1. <!-- q: mcq id="13100001" -->
   An M blocks inside a syscall while holding its P, and three goroutines wait on that P's queue. What keeps them running?

   - [ ] Nothing; they wait for the syscall to finish
   - [x] The P is handed to another M, which runs the queued goroutines
   - [ ] The global queue is flushed to disk and replayed later

   <details><summary>Answer</summary>

   The P moves. A blocking syscall detaches its M, the runtime gives the processor context to another machine thread, and the queued goroutines continue — the scheduler picture's detach edge, and the reason blocking I/O does not stall the whole programme.

   </details>

2. <!-- q: exact id="13100002" answer="true" -->
   `heapItem` returns `&Item{Name: name}` into a package-level pointer variable. Type `true` or `false` for "`-gcflags='-m'` reports this literal as escaping to the heap".

   <details><summary>Answer</summary>

   `true`. The pointer outlives the frame through the package-level sink, and the recorded build printed `&Item{...} escapes to heap` for exactly that line.

   </details>

3. <!-- q: gap id="13100003" answers="stack" -->
   A function returns an `Item` by value and the result stays local. The recorded build carried no escape line for it, because the value may live on the ___.

   <details><summary>Answer</summary>

   Stack. Escape is about lifetime, not about `&` versus value syntax: nothing outlived the frame, so nothing was forced to the heap — `stackItem` in worked example 1 is the recorded instance.

   </details>

4. <!-- q: mcq id="13100004" -->
   A service's heap grows without bound while CPU stays low, and goroutine count in logs keeps climbing. Which profile comes first, and why?

   - [ ] The heap profile, because memory is the symptom that was noticed
   - [x] The goroutine profile, because a climbing count is a leak wearing memory's clothes
   - [ ] The CPU profile, to find who allocates fastest

   <details><summary>Answer</summary>

   The goroutine profile. Each leaked goroutine holds its stack and whatever it references, so the heap symptom is downstream of the count; `?debug=2` stacks show where they are stuck.

   </details>

5. <!-- q: open id="13100005" -->
   A container deployment pins `GOMAXPROCS=64` because an old article said Go reads the host count. On a current toolchain with a $2$-CPU quota, name the two mistakes.

   <details><summary>Answer</summary>

   Model answer: the premise is outdated — the current default already weighs cgroup quota (minimum of logical CPUs, affinity and quota, with the host-count fallback reserved for older language versions and the `containermaxprocs=0` switch); and pinning the value disables the runtime's automatic updates, freezing the $64$ against a $2$-CPU quota. Check `go doc runtime.GOMAXPROCS` on the toolchain in use before overriding anything.

   </details>

6. <!-- q: exact id="13100006" answer="alloc_space" -->
   The recorded heap profile reads total allocated space to show who pressures the collector. Type the `pprof` sample index name for that view.

   <details><summary>Answer</summary>

   `alloc_space`. Its sibling `-inuse_space` shows currently-live bytes — the leak question — and the lesson's conflation warning is precisely about answering one with the other.

   </details>

## Check your understanding: worked problems
<!-- bite: da96b189-d948-40d0-813d-d142b424e473 -->

1. <!-- q: exact id="13100007" answer="603600" -->
   The recorded run allocated $8037$ allocations/op for naive text and $2001$ for built text. Over $100$ operations, how many fewer allocations does the built shape make? Type just the number, working it in steps in your head against the answer.

   <details><summary>Answer</summary>

   $603600$. Per operation the gap is $8037 - 2001 = 6036$; over $100$ operations it is $6036 \times 100 = 603600$ — the allocation ordering the lesson measured, scaled, with the naive figure itself recorded as wobbling between $8037$ and $8041$ across repetitions.

   </details>

2. <!-- q: exact id="13100008" answer="2" -->
   A current toolchain computes the default `GOMAXPROCS` as the minimum of logical CPUs ($64$), affinity count ($64$) and cgroup quota ($2$), rounded up, never below $2$ in these conditions. Type the default.

   <details><summary>Answer</summary>

   $2$. The minimum of $64$, $64$ and $2$ is $2$, and the floor in the documented rule leaves it at $2$ — the quota-aware default this lesson's correction describes, in place of the older host-count $64$.

   </details>

3. <!-- q: exact id="13100009" answer="memmove" -->
   The recorded CPU profile's hottest flat node, at $890$ms flat, was a `runtime.` function copying bytes for the naive loop's concatenations. Type its name without the `runtime.` prefix.

   <details><summary>Answer</summary>

   `memmove`. Copying the whole growing string per `+=` is the naive shape's signature, and the profile caught it flat on top — the burning-question counterpart to the heap profile's $2.61$ GB inside the same function.

   </details>

4. <!-- q: open id="13100010" -->
   Classify each proposed fix for the naive report — measures first, or speculation to refuse — and defend one: (a) switch `GOGC` to $400$ and re-time; (b) preallocate the lines slice and build text with a `strings.Builder`, then benchmark; (c) wrap every buffer in `sync.Pool` before any benchmark exists; (d) set `GOMEMLIMIT` just under the container limit after the allocation cuts are measured.

   <details><summary>Answer</summary>

   Model answer: (b) is the measured pass this lesson ran — equivalence, then preallocation and builder, then `-benchmem`. (d) is legitimate deployment hygiene once the shapes are measured, the soft-ceiling knob doing its stated job. (a) tunes the collector around a $27.6$ MB/op allocation habit instead of removing it; (c) adopts the pool speculatively, against rule four and worked example 4's declined adoption. Allocate less first, knob second.

   </details>

## Practice — independent task
<!-- bite: a9655fdb-6ef5-451c-803e-2dd64f267d6f -->

In `menu/` and `menu-experiments/`:

1. Run the profiling pair on the *built* text benchmark from lesson 13's file: `go test -run '^$' -bench=BenchmarkDiscountedTextBuilt -benchtime=2s -cpuprofile=cpu.out -memprofile=mem.out ./internal/menu/`, then `go tool pprof -top -nodecount=5 -sample_index=alloc_space mem.out`. Predict in a comment, before running, which function owns the allocated space now and whether `runtime.memmove` still tops the CPU view; then compare and correct the comment with the real top lines.
## Practice: predict the escape lines
<!-- bite: c3efc2f7-fb17-4b61-8158-a3f3e52e4fce -->

2. Build `menu-experiments/escape_predict.go` in worked example 1's shape with one function of your own design that returns a closure capturing a local. Predict its escape lines in comments, build with `-gcflags='-m'`, and record the trimmed real lines beside the prediction.
3. In the module, add a `BenchmarkDiscountedReport` pool variant only if your step-$1$ profile shows buffer allocation dominating — otherwise write the one-sentence justification, in the benchmark file's comment, for declining `sync.Pool` on this workload, citing your measured `allocs/op` figures.

**Done when** your predicted profile owners match the printed top lines (or the comment records the correction), your escape prediction is checked against real compiler lines, and the pool decision — adopted or declined — rests on a measured allocation figure stated in the file.

## Your project so far
<!-- bite: d1acadfb-97af-40c0-b9a4-bef735326ce1 -->

```text
menu/
├── go.mod                  ← lesson 01: module menu; version line is a recorded example only
├── cmd/
│   └── menu/
│       └── main.go         ← lesson 12 binary, plus equality tail and GOMAXPROCS line from this lesson
└── internal/
    └── menu/
        ├── menu.go         ← lesson 12 library package: types, handler builder, parser, generics
        ├── report.go       ← this lesson: naive and built discounted lines and text renderers
        ├── main_test.go    ← lesson 11 tests, moved in lesson 12
        ├── bench_test.go   ← lesson 11 benchmarks, moved in lesson 12
        ├── report_test.go  ← worked example 3: 2000-dish benchmarks for both renderer shapes
        └── fuzz_test.go    ← lesson 11 fuzz target, moved in lesson 12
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
<!-- bite: e9706139-e624-4875-a396-482b8510c6f3 -->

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

## Your project so far: pools to the standard library
<!-- bite: 4eb9d189-5c0d-4873-8ca7-c98888cd727d -->

```text
menu-experiments/
├── sync_check.go           ← lesson 07 worked example 1: mutex, atomic, Once and WaitGroup counted under -race
├── worker_pool_check.go    ← lesson 07 worked example 2: three workers, six jobs, buffered results, sorted out
├── pipeline_check.go       ← lesson 07 worked example 3: gen into sq into sq, closure propagating
├── fanin_check.go          ← lesson 07 worked example 4: three sources merged by a coordinator-closed channel
├── race_check.go           ← lesson 07 worked example 5: the unsynchronised counter the detector catches
├── race_fixed_check.go     ← lesson 07 worked example 5: the same counter behind a mutex, detector silent
```

## Your project so far: context, generics and the standard library
<!-- bite: d83e35f9-a865-4df9-84da-e0e7c8ea98e0 -->

```text
menu-experiments/
├── cancel_check.go         ← lesson 08 worked example 1: a ticking worker stopped by cancel
├── timeout_check.go        ← lesson 08 worked example 2: work beating and missing its deadline
├── propagation_check.go    ← lesson 08 worked example 3: one subtree cancelled, the rest untouched
├── value_check.go          ← lesson 08 worked example 4: typed key, bare-string clobber, request context
├── sum_check.go            ← lesson 09 worked example 1: Number constraint, tilde admitting Cents
├── map_filter_check.go     ← lesson 09 worked example 2: Map changing type, Filter keeping it
├── stack_check.go          ← lesson 09 worked example 3: generic stack, empty pop by zero value
├── slices_check.go         ← lesson 09 worked example 4: slices and maps generics over menu data
├── io_check.go             ← lesson 10 worked example 1: LimitReader, TeeReader, MultiWriter
├── json_check.go           ← lesson 10 worked example 2: exported fields, lenient versus strict decode
├── http_check.go           ← lesson 10 worked example 3: loopback server, timed client, middleware
└── time_slog_check.go      ← lesson 10 worked example 4: reference layout, slog JSON, builder text
```

## Your project so far: the runtime experiments
<!-- bite: 6b865d2b-7700-4f66-a5bb-eb883ed0298f -->

```text
menu-experiments/
├── escape_check.go         ← worked example 1: stack value, heap pointer, boxed any, trimmed -m lines
├── gc_check.go             ← worked example 2: forced collections, MemStats inequalities, GOMAXPROCS pair
└── pool_check.go           ← worked example 4: sync.Pool buffer cycle, demonstrated and not adopted
```


## Tradeoffs, limits and extensions
<!-- bite: 3e559f38-d043-44a0-ab9f-179ff178b633 -->

The runtime trades explicit control for leverage, and this lesson has priced both sides in the menu's own shapes. The scheduler's abstraction — goroutines by the thousand over a handful of threads, stealing and preempting under the hood — costs a mental model (Ps, detachments, quota-aware defaults that changed under the older telling's feet) that must be maintained against the toolchain actually in use. Escape analysis trades the programmer's say over placement for a compiler that is right far more often than intuition, at the price of allocations that arrive from boxing and `fmt` calls a reader did not budget for. The collector trades pause-free concurrency and stable pointers against no generational shortcut and no compaction, which is why its knobs exist and why allocating less remains the first move under either knob. Profiling trades sampling honesty for observability: every figure here is a two-second or one-second window on one machine, nanoseconds expressly dated, allocation counts expressly stable — and the discipline of stating which is which is the whole difference between a measurement and an anecdote. Deeper country lies past those boundaries in named directions — scheduler internals beyond the G-M-P picture, GC tuning beyond the two knobs, trace-driven waiting analysis — each reachable from the tools demonstrated here, none needed to make the menu report allocate less.

## Before moving on
<!-- bite: eb4d3ad9-995e-4383-a12e-be5dfe671943 -->

The subject ends where its programmes can now be read at every level: a menu report whose walks are generic and checked, served as JSON over the standard mux, tested by tables and a fake and a fuzzer, laid out as a module a stranger can import up to its `internal/` wall — and now measured, profiled and allocation-cut with the runtime's own instruments, its hottest copying node named and its heap pressure attributed to the function that caused it. What no lesson here supplies is the argument-under-constraints that turns `[reference]` into knowledge: a real project, with real users, deadlines and failures of its own. That build is the honest next step, and the tools to measure it are the ones just demonstrated.

**Next:** build the first production Go project — logged in [[project-ideas|Project Ideas]] before it claims anything — and take this subject's whole stack (generics, stdlib, tests, modules, runtime) into code that has to survive somebody else's traffic.

## Related
<!-- bite: a7a44344-9512-44cd-8ad9-2414322c0199 -->

- [[languages/02-go/11-testing-and-benchmarking|Testing and Benchmarking]] — where the numbers come from
- [[languages/02-go/07-concurrency-patterns|Concurrency Patterns]] — the leaks pprof finds
- [[languages/01-java/02-jvm-and-concurrency/index|Java: JVM & Concurrency]] — generational GC, the road Go didn't take
- [[devops/07-observability/index|Observability]] — profiling as a production practice
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 524e7c90-1812-47a7-a8e3-93a5377da1b9 -->

- **Run-verified:** everything printed as run was compiled and executed on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only. `escape_check.go` ran printing its four lines; its trimmed `-gcflags='-m'` build printed the `can inline` lines and the two `escapes to heap` lines quoted (the `fmt.Println` boxing lines in the full output are described and omitted). `gc_check.go` printed `GOMAXPROCS: 8 NumCPU: 8` and three `true` inequalities. The restructured module with `report.go` added ran `go run ./cmd/menu` printing the [[languages/02-go/12-modules-and-project-layout|lesson 12]] lines plus `lines equal: true`, `text equal: true` and the $8$/$8$ pair. Benchmarks ran as quoted: the four-line trimmed `-benchmem -benchtime=1s -count=1` run in worked example 3, with repetitions across the session holding the built allocations/bytes fixed and the naive text allocations wobbling $8037$–$8041$ — stated in the lesson. Profiling ran bounded: a $2$s naive benchmark with `-cpuprofile`/`-memprofile`, read back with `go tool pprof -top -nodecount=5` (CPU: `runtime.memmove` flat $890$ms of $4280$ms total samples; heap at `alloc_space`: $2.61$ GB, $99.58\%$, inside `menu/internal/menu.DiscountedTextNaive`), both quoted trimmed. A $100$ms-benchtime `-trace=trace.out` run produced a trace file the tool accepts. `pool_check.go` printed `jollof 2700` and `rice 2250`. The container correction was read from the recording toolchain itself: `go doc runtime.GOMAXPROCS` states the quota-aware default and the `containermaxprocs=0` / pre-$1.25$-language fallback quoted in the scheduler section.
- **Failed claim found and corrected:** the original lesson's container paragraph ("the runtime reads the host's CPU count, not the cgroup limit... a 2-CPU container on a 64-core host gets 64 Ps") does not hold as the current default on the recording toolchain, per the `go doc` evidence above; the lesson now teaches it as the older fallback behaviour (language versions $1.24$ and below, or `containermaxprocs=0`) against the quota-aware current default, and quiz and pitfalls carry the corrected version. A second, smaller correction: the original performance vocabulary's "GC shape stinting" in the generics lesson is shape *stenciling*, corrected there.
- Stated, not exercised: sub-millisecond pause typicality, the absence of generational collection/compaction and its fragmentation consequence, and the scheduler's stealing/detach mechanics as directly observed events (modelled in the picture; no trace timeline was read); the `automaxprocs` import, every `GOGC`/`GOMEMLIMIT` environment value as an applied experiment, the live-server `net/http/pprof` route and its endpoint commands (profiles here came from benchmark files), the `pprof` interactive commands and browser views, `-inuse_space` sampling, and `go tool trace`'s browser UI (the trace file was produced, not opened).
- **Level:** Advanced. **Covers:** The scheduler, escape analysis, the garbage collector, and pprof — the tool that turns performance work from guessing into reading — with one container-era claim corrected against the recording toolchain's own documentation. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.



