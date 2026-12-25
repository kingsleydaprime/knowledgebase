---
id: 920b8ab0-d6cb-49dd-b3cb-320f5f58c135
---

# Concurrency Patterns

**Concurrency patterns are tried-and-tested arrangements of goroutines that share work without stepping on each other.**

## Before you start
<!-- bite: 812c234a-6653-4601-85d4-b85d4c41f006 -->

You need the `menu/` program from [[languages/02-go/06-goroutines-and-channels|06 — Goroutines and Channels]]: a goroutine sending prices over an unbuffered channel, `main` ranging until the sender closes it, and the counter-with-a-mutex shape drawn but not yet raced. You should be able to say who closes a channel and why, and what `select` does when two cases are ready. This lesson keeps that report job and rebuilds it as a bounded pool of workers, then puts the detector that was only a fragment in [[languages/02-go/06-goroutines-and-channels|lesson 06]] to work on the counter.

After this lesson you will be able to:

1. Protect shared state with a `sync.Mutex`, wait with a `sync.WaitGroup`, initialise once with `sync.Once`, and count with `sync/atomic`.
2. Build a worker pool and a fan-in merge, and chain pipeline stages whose closes propagate downstream.
3. Say what `errgroup` adds over a hand-rolled `WaitGroup`, and when its dependency is worth it.
4. Run a racy programme under the race detector, read its report, and fix the race it names.

## What concurrency patterns are
<!-- bite: 713af246-c256-48ab-b80f-dcc311e7290d -->

A goroutine and a channel are primitives, and primitives alone leave the same questions every time: how many workers, who closes which channel, what happens when one job fails, how does anybody know when it is done? But those questions have been answered the same way in enough programs that the answers have names. A pool fixes the worker count. A merge gives many senders one closing coordinator. A pipeline lets one stage's close start the next stage's close. This lesson is those arrangements, the `sync` tools underneath them, and the race detector that checks the sharing between them.

## Think of it like this
<!-- bite: 9e3695d7-e0b1-4c49-8e26-f529d33a629f -->

Think of a restaurant kitchen at full service. Several cooks share the order tickets, each one takes the next ticket free, cooks the whole dish, and puts the plate on the pass. One person checks every plate before it goes out, and the pass is where finished work waits for that check.

**Where the analogy stops working.** Cooks can see the ticket rail and pace themselves; goroutines cannot see a channel except by blocking on it, and a cook who stops mid-service in a kitchen is supervised, while a goroutine blocked on a full results channel blocks invisibly until something drains it or a stack dump exposes it. The rail, the pass and the checker all have to be built out of closes and counts, which is what the patterns below are.

## Where we stopped
<!-- bite: f97187f6-16e1-4282-8f7b-5571d5102db2 -->

`menu/main.go` holds the [[languages/02-go/06-goroutines-and-channels|lesson 06]] program: the [[languages/02-go/05-errors|lesson 05]] error lines, then one goroutine sending three prices while `main` sums them. `menu-experiments/` holds the twenty-two standalone programs from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/06-goroutines-and-channels|lesson 06]]. This lesson replaces the one-goroutine report with a three-worker pool subtracting a discount, adds experiments for the `sync` primitives, the pool, a pipeline, a fan-in merge, and a counter raced and then fixed, and keeps `errgroup` as a labelled fragment because the menu thread stays within the standard library.

## Terms used in this lesson
<!-- bite: d87b9f03-29a1-4fde-ac1f-68ac94edd046 -->

1. **Mutex**: A lock from the `sync` package. `Lock` acquires it, `Unlock` releases it, and only one goroutine holds it at a time, so the code between them runs without interleaving.
2. **`sync.WaitGroup`**: A counter with `Add`, `Done` and `Wait`. `Wait` blocks until the count returns to $0$, which is how the main goroutine learns the workers are finished.
3. **`sync.Once`**: A guard whose `Do` runs its function exactly once ever, however many goroutines call it at the same time, and makes every later call a no-op.
4. **`sync/atomic`**: Single-value operations, such as adding to an `atomic.Int64`, that are safe under concurrency without a lock.
5. **Worker pool**: A fixed number of goroutines ranging over one shared jobs channel, so the amount of concurrent work is bounded by the pool size rather than by the job list.
## Terms used in this lesson: continued
<!-- bite: b5d2a189-8ffe-4ab0-8113-5e409ebd86dc -->

6. **Fan-out and fan-in**: Splitting work across several goroutines (out) and converging their results onto one channel (in). A merge function is the fan-in half: many inputs forwarded to one output.
7. **Pipeline**: Stages connected by channels, each stage a goroutine that ranges its input, transforms each value, and forwards it. Closing propagates because each stage closes its own output when its input closes.
8. **Data race**: Two goroutines accessing the same memory at the same time with at least one write and no synchronisation between them. Go's memory model treats a data race as undefined behaviour, not as a merely stale read.
9. **`errgroup`**: A type from `golang.org/x/sync/errgroup` combining a `WaitGroup` with a first-error result and, in its `WithContext` form, cancellation of a shared context when the first error lands.

## `sync`
<!-- bite: 9210296d-8f5f-49ef-8961-27e8f04d7451 -->

```go
var mu sync.Mutex
mu.Lock()
defer mu.Unlock()
// critical section
```

The lock, the protected section, the deferred unlock: that triple is the whole everyday use. `defer` so an early return cannot leave the mutex held forever.

`sync.RWMutex` allows many concurrent readers or one writer — worth it only when reads genuinely dominate, since it's slower than a plain `Mutex` under contention.

**Never copy a struct containing a mutex.** Once a type has a mutex field, all its methods need pointer receivers. Run-verified: `go vet` on a value-receiver method over a struct holding a `sync.Mutex` reports that the method passes the lock by value, because the copy carries a second, unrelated lock.

## `sync`: waiting, once, and atomics
<!-- bite: 17ef5485-1f90-470a-8f66-2875c6287f8b -->

```go
var wg sync.WaitGroup
for _, url := range urls {
	wg.Add(1)                     // BEFORE the go statement, always
	go func() {
		defer wg.Done()           // defer, so a panic still decrements
		fetch(url)
	}()
}
wg.Wait()
```

`wg.Add` inside the goroutine is a race — `Wait` may return before the goroutine has started, see the count at $0$, and let `main` walk away from unfinished workers. Increment first, launch second, decrement by `defer`.

## `sync`: once and atomics
<!-- bite: 8cbe18df-c5a6-478d-9a15-1c3616e0ddb1 -->

```go
var once sync.Once
once.Do(func() { conn = connect() })   // runs exactly once, even under concurrency
```

`sync.Once` is the correct lazy singleton. It's also the right answer to "how do I close this channel exactly once from several places".

`sync/atomic` for single values, cheaper than a mutex:

```go
var count atomic.Int64      // Go 1.19+ typed atomics
count.Add(1)
count.Load()
```

Worked example 1 runs all four tools in one programme, under the race detector, and prints both counts at exactly $5000$.

## Pattern 1 — worker pool
<!-- bite: 66a43798-4aa0-4c6e-a8a6-d502b519e428 -->

The most useful pattern, and the fix for unbounded spawning. A **fragment** — worked example 2 is complete:

```go
func workerPool(jobs []Job, n int) []Result {
	jobCh := make(chan Job)
	resCh := make(chan Result, len(jobs))
	var wg sync.WaitGroup

	for range n {                    // Go 1.22+ range-over-int
		wg.Add(1)
		go func() {
			defer wg.Done()
			for j := range jobCh {   // exits when jobCh closes
				resCh <- process(j)
			}
		}()
	}

	for _, j := range jobs { jobCh <- j }
	close(jobCh)                     // tells workers to finish
	wg.Wait()
	close(resCh)

	var out []Result
	for r := range resCh { out = append(out, r) }
	return out
}
```

## Pattern 1 — worker pool: choosing the number
<!-- bite: 79e3666c-84b8-44a3-9813-d81a95cc6fbd -->

The shape to internalise: **N goroutines ranging over one shared channel**, closed by the producer. Work distributes itself — a worker that finishes early takes the next job — so no manual partitioning.

`n` is your concurrency limit. Picking it: CPU-bound work → `runtime.NumCPU()`; I/O-bound → higher, bounded by what the downstream can take. An unbounded pool is a denial-of-service attack on your own database.

The number also decides what the pool cannot do: with the results channel buffered for every job, a worker can never block putting a result away, so the only rendezvous left is the jobs channel, and a free worker is never held up by a slow collector. Remove that buffer and the collector's pace enters the design — which is sometimes wanted, as backpressure, and sometimes a deadlock wearing a smaller hat.

## Pattern 2 — fan-out / fan-in
<!-- bite: 5f86d114-970c-40b1-99e1-7026c327d9fa -->

The merge is a **fragment** in shape — worked example 4 runs it complete over three sources:

```go
func merge(chans ...<-chan int) <-chan int {
	out := make(chan int)
	var wg sync.WaitGroup
	for _, c := range chans {
		wg.Add(1)
		go func(c <-chan int) {
			defer wg.Done()
			for v := range c { out <- v }
		}(c)
	}
	go func() { wg.Wait(); close(out) }()   // close after all senders finish
	return out
}
```

The `go func(){ wg.Wait(); close(out) }()` idiom is how you close a channel with multiple senders — no single sender knows when to close, so a coordinator does it. Fan-out is the mirror image: one producer, several workers each taking from, or fed by, their own channel, as in the pool above.

## Pattern 3 — pipeline
<!-- bite: bf54aaa8-5d63-4a6b-82eb-bc68469d8719 -->

Stages connected by channels, each stage a goroutine:

```go
func gen(nums ...int) <-chan int {
	out := make(chan int)
	go func() { defer close(out); for _, n := range nums { out <- n } }()
	return out
}

func sq(in <-chan int) <-chan int {
	out := make(chan int)
	go func() { defer close(out); for n := range in { out <- n * n } }()
	return out
}

for v := range sq(sq(gen(1, 2, 3))) { fmt.Println(v) }
```

Each stage closes its own output when its input closes, so closure propagates down the pipeline naturally. Worked example 3 runs this shape to four values.

## Pattern 3 — pipeline: when the consumer stops
<!-- bite: 8acf1f60-edc6-45f3-a3f0-07318aa952f6 -->

The catch: if a consumer stops early, upstream stages block forever on send and leak. Real pipelines take a `done` channel or a `context` in every stage — the `context` half of that sentence is the next lesson's whole subject, and the practice task below makes an early-stopping pipeline prove it can exit.

## Pattern 4 — `errgroup`
<!-- bite: bf224951-06cf-4c56-8e30-d11644b3e39f -->

The one you'll actually reach for. From `golang.org/x/sync/errgroup`. This is a **fragment**: it needs that module, outside the standard library the menu thread stays within, so it is printed as the loop shape. The same shape was run in a scratch module during authoring:

```go
g, ctx := errgroup.WithContext(ctx)
g.SetLimit(10)                       // bounded concurrency, built in

for _, url := range urls {
	g.Go(func() error {
		return fetch(ctx, url)       // first error cancels ctx for everyone
	})
}
if err := g.Wait(); err != nil {
	return fmt.Errorf("fetching: %w", err)
}
```

This is `WaitGroup` + error propagation + cancellation in one type. `WithContext` cancels the shared context on the first non-nil error, so siblings stop instead of finishing pointless work. `SetLimit` makes it a worker pool without writing one.

## Pattern 4 — `errgroup`: run in a scratch module
<!-- bite: 9463b1c8-38d3-4801-86f0-6067bcd69ebf -->

In the scratch-module run recorded for this lesson, three fetches under a limit of $2$ all completed with order varying run to run, and a two-goroutine group whose first member returned an error reported that error from `Wait` while the sibling's context was cancelled. Not in the standard library, but effectively standard.

## The race detector
<!-- bite: 8214778b-8725-4840-8b65-124b6f62828d -->

```bash
go test -race ./...
go run -race .
go build -race
```

**Run this.** It instruments memory access and reports concurrent unsynchronised access with both stack traces. Worked example 5 runs it on a counter with no synchronisation at all; one recorded report, trimmed — the `==================` rules, addresses, goroutine numbers and file lines vary between runs and the second of the two reports is cut here — looked like this:

```text
==================
WARNING: DATA RACE
Read at 0x... by goroutine 9:
  main.main.func1()
Previous write at 0x... by goroutine 8:
  main.main.func1()
==================
... (a second report on the same address, trimmed)
Found 2 data race(s)
exit status 66
```

## The race detector: what it cannot see
<!-- bite: 140dbe2e-2f61-4ff8-b997-cbfdddb5f4e4 -->

The `exit status 66` line is what `go run` prints when the instrumented programme's detector fires, and the two stacks are the point: one goroutine reading, another writing, the same address, no lock between them. It's a **dynamic** detector — it only finds races on code paths that actually execute, so it needs decent test coverage to be useful. It costs ~10x CPU and ~5x memory, stated figures rather than measurements from this lesson, so it's a CI and local-test tool, not a production one. Wire it into the test job in [[devops/05-ci-cd/08-ci-pipelines|your CI pipeline]].

Go's memory model is explicit that a data race is undefined behaviour, not merely "a stale read". Anything unsynchronised is a bug even if it appears to work — and a racy counter that prints the right total once has proved nothing, as worked example 5's varying totals show. A clean `-race` run is likewise a statement about the paths that ran, which is why the detector belongs in tests that exercise the concurrency, not in a smoke check that never starts a second goroutine.

## Choosing between them
<!-- bite: c488fb36-2d5a-40a4-95b1-46129673df35 -->

| Situation | Use |
|---|---|
| Protecting shared state | `sync.Mutex` |
| One-off lazy initialisation | `sync.Once` |
| A counter | `sync/atomic` |
| Wait for N things, collect errors | `errgroup` |
| Bounded parallel work over a list | worker pool, or `errgroup.SetLimit` |
| Passing ownership of data between stages | channels |
| Cancellation and deadlines | `context` |

The failure mode to avoid is reaching for channels because they're the interesting feature. Most concurrent Go is a mutex and an `errgroup`.

## The menu program now reports with a pool
<!-- bite: de8ef618-e9d7-4311-ad0d-1b2d67dbbab0 -->

Replace `menu/main.go` with this lesson's version. The error lines stay. The report is now `discountedReport`: three workers range over one jobs channel subtracting ten percent, a buffered results channel holds all three lines so no worker waits on the collector, and the lines are sorted by name before printing, because pool completion order is not promised. Run it and `go vet ./...` from inside `menu/`:

```go
package main

import (
	"errors"
	"fmt"
	"net/http"
	"slices"
	"sync"
)

var ErrNotFound = errors.New("not found")

type ValidationError struct {
	Field  string
	Reason string
}

func (e *ValidationError) Error() string {
	return fmt.Sprintf("validation failed on %s: %s", e.Field, e.Reason)
}

type Item struct {
	Name       string
	PriceCents int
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
	switch {
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound
	default:
		var vErr *ValidationError
		if errors.As(err, &vErr) {
			return http.StatusBadRequest
		}
		return http.StatusInternalServerError
	}
}

type ReportLine struct {
	Name            string
	DiscountedCents int
}

func discountedReport(items []Item, workers int) []ReportLine {
	jobs := make(chan Item)
	results := make(chan ReportLine, len(items))
	var wg sync.WaitGroup
	for i := 0; i < workers; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for it := range jobs {
				results <- ReportLine{Name: it.Name, DiscountedCents: it.PriceCents - it.PriceCents/10}
			}
		}()
	}
	for _, it := range items {
		jobs <- it
	}
	close(jobs)
	wg.Wait()
	close(results)
	var out []ReportLine
	for line := range results {
		out = append(out, line)
	}
	slices.SortFunc(out, func(a, b ReportLine) int {
		if a.Name < b.Name {
			return -1
		}
		if a.Name > b.Name {
			return 1
		}
		return 0
	})
	return out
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
	for _, line := range discountedReport(menu.Items, 3) {
		fmt.Println(line.Name, line.DiscountedCents)
	}
}
```

**Done when** it prints the wrapped lookup with status $404$, then `beans 1620`, `jollof 2700`, `rice 2250` in that sorted order on every run — the workers finish in whatever order they finish, and the sort is what makes the output a promise.

## Worked example 1: the `sync` primitives, counted
<!-- bite: 02440c98-c6cd-44b4-9afb-0cb5ffa26c71 -->

Save as `menu-experiments/sync_check.go` and run it with `go run -race sync_check.go`. Fifty goroutines each call `once.Do(connect)`, increment a mutex-guarded counter $100$ times, and add $1$ to an `atomic.Int64` $100$ times. `wg.Add(1)` happens before every `go`, and `Done` is deferred:

```go
package main

import (
	"fmt"
	"sync"
	"sync/atomic"
)

func main() {
	var mu sync.Mutex
	mutexCount := 0
	var atomicCount atomic.Int64

	var once sync.Once
	connect := func() {
		fmt.Println("connecting once")
	}

	var wg sync.WaitGroup
	for i := 0; i < 50; i++ {
		wg.Add(1)
		go func() {
			once.Do(connect)
			defer wg.Done()
			for j := 0; j < 100; j++ {
				mu.Lock()
				mutexCount++
				mu.Unlock()
				atomicCount.Add(1)
			}
		}()
	}
	once.Do(connect)
	wg.Wait()
	fmt.Println("mutex count:", mutexCount)
	fmt.Println("atomic count:", atomicCount.Load())
}
```

It printed `connecting once` exactly once — fifty concurrent `Do` calls plus one more from `main` after the loop, and the function ran a single time — then `mutex count: 5000` and `atomic count: 5000`, with no race report. $50 \times 100 = 5000$ by each route: the mutex serialised the increments, the atomic made each addition indivisible, and `Wait` returned only after the last `Done`.

## Worked example 2: a worker pool over six dishes
<!-- bite: 60e9f0f4-0459-4bb9-b620-d037a0c3baf1 -->

Save as `menu-experiments/worker_pool_check.go` and run it with `go run -race worker_pool_check.go`. The Pattern 1 fragment completed: jobs are dishes, processing is the ten-percent discount, results are buffered for all six jobs, and the output is sorted by name:

```go
package main

import (
	"fmt"
	"slices"
	"sync"
)

type Job struct {
	Name       string
	PriceCents int
}

func workerPool(jobs []Job, n int) []Job {
	jobCh := make(chan Job)
	resCh := make(chan Job, len(jobs))
	var wg sync.WaitGroup
	for i := 0; i < n; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for j := range jobCh {
				j.PriceCents = j.PriceCents - j.PriceCents/10
				resCh <- j
			}
		}()
	}
	for _, j := range jobs {
		jobCh <- j
	}
	close(jobCh)
	wg.Wait()
	close(resCh)
	var out []Job
	for r := range resCh {
		out = append(out, r)
	}
	slices.SortFunc(out, func(a, b Job) int {
		if a.Name < b.Name {
			return -1
		}
		if a.Name > b.Name {
			return 1
		}
		return 0
	})
	return out
}

func main() {
	jobs := []Job{
		{Name: "jollof", PriceCents: 3000},
		{Name: "rice", PriceCents: 2500},
		{Name: "beans", PriceCents: 1800},
		{Name: "garri", PriceCents: 1000},
		{Name: "semo", PriceCents: 2000},
		{Name: "yam", PriceCents: 1500},
	}
	for _, line := range workerPool(jobs, 3) {
		fmt.Println(line.Name, line.PriceCents)
	}
}
```

It printed the six discounted prices sorted: `beans 1620`, `garri 900`, `jollof 2700`, `rice 2250`, `semo 1800`, `yam 1350`. Arrival order at the results channel varies with scheduling; the sort is the only reason the print order is a promise. The producer closed `jobCh` after the last send, the coordinator-free close of `resCh` waited for `wg.Wait`, and no job was processed twice or lost: six sends in, six results out.

## Seeing the worker pool
<!-- bite: 2f79fedf-1c67-49ad-92bf-eb7813439f36 -->

The topology from worked example 2 as one picture. The assignment of dishes to workers in the picture is one modelled distribution drawn for clarity; the real distribution is dynamic — whichever worker frees first takes the next job — so do not read the pairing as a promise the program makes.

![The worker pool topology pictured: one producer feeds six jobs into one shared jobs channel, three workers range over that channel and each takes the next job it can reach, results flow into one results channel buffered for six, and the collector ranges the results and sorts by name, the six discounted prices totalling 10620 cents](images/go-worker-pool.svg)

## Worked example 3: a pipeline squares twice
<!-- bite: e70d84a7-03ba-4502-83a4-9712986d8719 -->

Save as `menu-experiments/pipeline_check.go` and run it. `gen` feeds $1, 2, 3, 4$; the first `sq` squares each value; the second `sq` squares again. Each stage's deferred close is the only closing signal the next stage needs:

```go
package main

import "fmt"

func gen(nums ...int) <-chan int {
	out := make(chan int)
	go func() {
		defer close(out)
		for _, n := range nums {
			out <- n
		}
	}()
	return out
}

func sq(in <-chan int) <-chan int {
	out := make(chan int)
	go func() {
		defer close(out)
		for n := range in {
			out <- n * n
		}
	}()
	return out
}

func main() {
	for v := range sq(sq(gen(1, 2, 3, 4))) {
		fmt.Println(v)
	}
}
```

It printed `1`, `16`, `81`, `256` — each input squared twice, in input order, because there is one goroutine per stage and each stage forwards in the order it receives. When `gen` exhausted its list it closed its output; the first `sq` saw its range end, exited, and closed its own output by the same defer; the second `sq` did likewise, and the `for range` in `main` ended. Closure travelled the whole chain with no coordinator.

## Worked example 4: fan-in from three sources
<!-- bite: 44ea0ca6-98b0-4324-a9a2-c51d3fd46e11 -->

Save as `menu-experiments/fanin_check.go` and run it. The Pattern 2 merge, complete: three sources each send two values and close their own channel; the merge forwards everything to one output and a coordinator goroutine closes that output after its `WaitGroup` drains. The collected values are sorted before printing, because merge arrival order is scheduling order:

```go
package main

import (
	"fmt"
	"slices"
	"sync"
)

func merge(chans ...<-chan int) <-chan int {
	out := make(chan int)
	var wg sync.WaitGroup
	for _, c := range chans {
		wg.Add(1)
		go func(c <-chan int) {
			defer wg.Done()
			for v := range c {
				out <- v
			}
		}(c)
	}
	go func() {
		wg.Wait()
		close(out)
	}()
	return out
}

func source(values []int) <-chan int {
	out := make(chan int)
	go func() {
		defer close(out)
		for _, v := range values {
			out <- v
		}
	}()
	return out
}

func main() {
	a := source([]int{1, 2})
	b := source([]int{3, 4})
	c := source([]int{5, 6})
	var got []int
	for v := range merge(a, b, c) {
		got = append(got, v)
	}
	slices.Sort(got)
	fmt.Println("merged sorted:", got)
}
```

It printed `merged sorted: [1 2 3 4 5 6]`. Without the sort the same six values would arrive in an order the scheduler chose — a run may interleave the sources any way that respects each source's own order. What is guaranteed is the count and the close: three sources, six values, one output closed exactly once by the coordinator after all three forwarders finished.

## Worked example 5: the race detector catches a counter
<!-- bite: 30f1bf25-0743-4d41-a145-1da09d30a05e -->

Save as `menu-experiments/race_check.go`. Four goroutines each increment one shared `counter` $25000$ times with no synchronisation at all — the [[languages/02-go/06-goroutines-and-channels|lesson 06]] `Counter` fragment with its mutex removed. Run it first plainly, then under the detector:

```bash
go run race_check.go
go run -race race_check.go
```

```go
package main

import (
	"fmt"
	"sync"
)

func main() {
	counter := 0
	const goroutines = 4
	const increments = 25000
	var wg sync.WaitGroup
	for i := 0; i < goroutines; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for j := 0; j < increments; j++ {
				counter++
			}
		}()
	}
	wg.Wait()
	fmt.Println("final counter:", counter, "expected:", goroutines*increments)
}
```

The plain run printed a total below the expected $100000$ — $66225$ in the recorded run — and the exact number is not promised: further recorded plain runs printed $68120$, $64609$ and $57223$. Each lost increment is a read-modify-write interleaving: two goroutines read the same value, both add one, both write back, and one increment vanishes. The `-race` run printed the detector report quoted in the race-detector bite — the data-race warning with both goroutine stacks on the counter line, its found-two-races summary line, exit status $66$ — and its own final counter, $87339$ that time. The detector fired before the count mattered: it reports the unsynchronised accesses themselves, not the wrong total they produce.

## Seeing the race before and after
<!-- bite: d766b5e8-6804-4318-9898-3e55703c599c -->

The lost update from worked example 5 as one picture, modelled at the smallest scale that shows it — two goroutines, one increment each — beside the mutex fix at the programme's own scale.

![The data race before and after pictured: before, with no synchronisation, two goroutines both read the counter at 0 and both write 1 so one increment is lost and the race detector reports both accesses with a data-race warning, after, a mutex lets only one goroutine increment at a time so four goroutines by 25000 increments reach exactly 100000 with the detector silent](images/go-race-before-after.svg)

## Worked example 5: the fixed counter
<!-- bite: 722e5864-330e-4f9c-8813-7561e814e0a5 -->

Save as `menu-experiments/race_fixed_check.go` and run it with `go run -race race_fixed_check.go`. The [[languages/02-go/06-goroutines-and-channels|lesson 06]] fragment completed: pointer receivers because the struct holds a mutex, `Lock` and deferred `Unlock` around the only write:

```go
package main

import (
	"fmt"
	"sync"
)

type Counter struct {
	mu sync.Mutex
	n  int
}

func (c *Counter) Inc() {
	c.mu.Lock()
	c.n++
	c.mu.Unlock()
}

func main() {
	counter := &Counter{}
	const goroutines = 4
	const increments = 25000
	var wg sync.WaitGroup
	for i := 0; i < goroutines; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for j := 0; j < increments; j++ {
				counter.Inc()
			}
		}()
	}
	wg.Wait()
	fmt.Println("final counter:", counter.n, "expected:", goroutines*increments)
}
```

It printed `final counter: 100000 expected: 100000` with no detector report. $4 \times 25000 = 100000$, every increment serialised through the one mutex, and `wg.Wait` returned only after the last worker's deferred `Done`. The fix is boring in exactly the way the Choosing table promises: shared state went to a mutex, and the race is gone because the interleaving that lost increments can no longer occur.

## The Go in this lesson
<!-- bite: b1db5289-bfc3-4116-9948-c489a5b59dfc -->

1. **`sync.Mutex` and `sync.RWMutex`**: One holder at a time, or many readers against one writer. Pointer receivers mandatory once a type holds a lock; `go vet` reports value copies.
2. **`sync.WaitGroup`**: `Add` before `go`, `Done` deferred, `Wait` in the coordinator. Get the order wrong and `Wait` can return over unfinished work.
3. **`sync.Once` and `sync/atomic`**: Exactly-once initialisation under concurrency, and cheap single-value arithmetic without a lock.

## The Go in this lesson: continued
<!-- bite: 54613f77-f925-440c-a7cb-8aa2bf66e9be -->

4. **Worker pools**: A fixed `n` ranging over one jobs channel, results buffered or drained by design, closed by the producer and then by a coordinator after `Wait`.
5. **Fan-in merge and pipelines**: A coordinator closes a multi-sender output; a pipeline's stages close their own outputs so closure propagates without a coordinator at all.
6. **`errgroup`**: The pool, the first error, and cancellation in one module type, with `SetLimit` bounding concurrency.
7. **The race detector**: `go run -race` and `go test -race` reporting unsynchronised accesses with both stacks — dynamic, path-dependent, and a test tool rather than a production one.

## Common pitfalls and traps
<!-- bite: 58fa714e-451c-430b-a52b-c1f57c44a87a -->

1. **`wg.Add(1)` inside the goroutine.** `Wait` may see a zero counter and return while the worker has not even started. Add before `go`, always.
2. **Copying a struct that holds a mutex.** The copy carries its own unrelated lock, so the protection silently stops being mutual. Pointer receivers, and `go vet` catches the value-receiver form.
3. **Unbounded spawning.** A goroutine per job with no pool is a resource decision made by your traffic instead of by you. Bound it, or use `errgroup.SetLimit`.
4. **`RWMutex` by reflex.** It costs more than a plain mutex under contention and pays only when reads genuinely dominate. Measure, or leave it plain.
## Common pitfalls and traps: continued
<!-- bite: 1971bd25-5c40-4e77-afd4-ae3715d9462d -->

5. **Closing a multi-sender channel from one sender.** The other senders may still be sending, and the next send panics. A coordinator closes after a `WaitGroup` drains.
6. **Trusting pool or merge arrival order.** Workers finish when they finish. Sort at the output, or make the result order-insensitive, before anything downstream depends on sequence.
7. **Stopping a pipeline early with no exit signal.** The consumer leaves, upstream stages block on send forever, and the goroutines leak. Every stage needs a `done` channel or a `context`.
8. **Treating one clean `-race` run as proof.** The detector sees only executed paths. Races on untested interleavings stay invisible, and a racy total that happened to come out right proves nothing either.

## Check your understanding
<!-- bite: f6b2bb4b-6c47-4cbb-8e40-604c579e1ec1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="45e89eb5" -->
   `wg.Add(1)` is the first line inside each spawned goroutine, and `main` calls `wg.Wait()` right after the loop. What can go wrong?

   - [ ] Nothing; the count is correct by the time workers run
   - [x] `Wait` can return before any goroutine runs its `Add`, so `main` exits over unfinished work
   - [ ] The programme deadlocks at the first `Wait`

   <details><summary>Answer</summary>

   `Wait` returns over unfinished work. Scheduling decides whether a goroutine's first line runs before `main` reaches `Wait`; if it does not, the counter is still $0$ and `Wait` succeeds instantly. `Add` belongs before the `go` statement.

   </details>

2. <!-- q: exact id="d06522bb" answer="100000" -->
   Four goroutines each call a mutex-guarded `Inc()` $25000$ times on one shared counter. Type the final value.

   <details><summary>Answer</summary>

   $100000$. $4 \times 25000 = 100000$, every increment serialised by the one mutex, so none is lost — that is the fixed programme's printed total, and the total the racy version kept missing.

   </details>

3. <!-- q: gap id="bcefb4b9" answers="mutex|lock" -->
   A struct gains a `sync.Mutex` field. Its methods must take pointer receivers, because copying the struct would copy the ___, giving the copy a lock unrelated to the original's.

   <details><summary>Answer</summary>

   The mutex (the lock). Two copies of a lock are two locks: mutual exclusion between the original and the copy is exactly what stops existing, silently. `go vet` reports the value-receiver form as passing the lock by value.

   </details>

4. <!-- q: mcq id="20a4ad28" -->
   When does `sync.RWMutex` earn its keep over a plain `sync.Mutex`?

   - [ ] Always; more readers is strictly better
   - [ ] When writes dominate the workload
   - [x] When reads genuinely dominate and the code is not heavily contended

   <details><summary>Answer</summary>

   When reads genuinely dominate. Under contention the `RWMutex` is the slower of the two, so the many-readers shape has to be the workload's real shape before it pays.

   </details>

5. <!-- q: open id="359b25d4" -->
   A service starts one goroutine per database query, with no limit. Name the failure this invites, the pattern that bounds it, and how the bound is chosen for I/O-bound work.

   <details><summary>Answer</summary>

   Model answer: an unbounded pool is a denial-of-service attack on your own database — a traffic spike becomes unbounded concurrency against the downstream. The worker-pool pattern (or `errgroup.SetLimit`) bounds it; for I/O-bound work the bound goes higher than the CPU count but stays limited by what the downstream can take.

   </details>

6. <!-- q: mcq id="5a51b16a" -->
   A programme passes `go run -race` cleanly on a short smoke test that starts no goroutines. What has been proved about its concurrency?

   - [x] Nothing; the detector only reports on code paths that actually execute
   - [ ] That the programme is race-free
   - [ ] That races would have been reported if any existed

   <details><summary>Answer</summary>

   Nothing. The detector is dynamic: it instruments accesses it sees run. Concurrency that never happened in the test was never checked, which is why `-race` belongs in tests that exercise the parallel paths.

   </details>

## Check your understanding: worked problems
<!-- bite: 233463ca-4dc4-4eea-ac5a-8ba0826dffd5 -->

1. <!-- q: exact id="b030afa9" answer="6" -->
   A worker pool with $3$ workers processes a list of $6$ jobs, each job taken exactly once from the shared channel. Type how many jobs are processed in total.

   <details><summary>Answer</summary>

   $6$. The pool size bounds how many run at once, not how many run: $3$ workers take turns until the producer's close drains the channel, and every job lands exactly once.

   </details>

2. <!-- q: exact id="18b78199" answer="81" -->
   A pipeline feeds one value $3$ through two squaring stages in sequence: the first sends $3 \times 3$, the second squares what it receives. Type the final value.

   <details><summary>Answer</summary>

   $81$. Stage one: $3 \times 3 = 9$. Stage two: $9 \times 9 = 81$. The worked example's $3$ travelled exactly this route to its printed $81$.

   </details>

3. <!-- q: exact id="e234ae45" answer="context canceled" accept="context canceled" -->
   An `errgroup.WithContext` group runs three fetches; the first returns a non-nil error. A sibling blocked on `<-ctx.Done()` then returns `ctx.Err()`. Type that error's text.

   <details><summary>Answer</summary>

   `context canceled`. `WithContext` cancels the shared context when the first error lands, so the sibling's `Done` closes and `ctx.Err()` reports `context.Canceled` — pointless work stops instead of running to completion.

   </details>

4. <!-- q: open id="e43dcfba" -->
   Two goroutines share a counter starting at $0$, with no synchronisation. The interleaving is: both read $0$, then both write $1$. Type-equivalent reasoning: what final value does this pair of increments leave, how many increments were lost, and what does `go run -race` report instead of a wrong total?

   <details><summary>Answer</summary>

   Model answer: the pair leaves $1$, not $2$ — one increment is lost, because both increments read the same $0$ and wrote the same $1$. The detector does not report the total; it reports the accesses themselves, a data-race warning with both goroutines' stacks on the shared address, which is why it catches the bug even on a run whose total happens to look right.

   </details>

## Practice — independent task
<!-- bite: 1141fd8e-bebe-4049-93f2-526a3048bc2e -->

In `menu/` and `menu-experiments/`:

1. In the menu program, call `discountedReport` once with $1$ worker and once with $3$, printing both. Predict first whether the sorted output lines differ, then run and compare.
2. Write `menu-experiments/pipeline_stop_check.go`: the worked example 3 pipeline, except the consumer stops after the first value and every stage also selects on a shared `done` channel closed by `main` at that point. Run it under a $5$ second timeout.
3. Write `menu-experiments/vetcopylock_check.go`: a `Counter` struct holding a `sync.Mutex` with a value-receiver `Inc`, then run `go vet` on the file and record the exact line it prints before fixing the receiver.

**Done when** the $1$-worker and $3$-worker runs print identical sorted lines, the early-stopping pipeline exits on its own well inside the timeout with no blocked stage left behind, and your recorded `go vet` line names the lock being passed by value.

## Your project so far
<!-- bite: 5f9c188d-0ee5-4e51-9822-364b0cc1638a -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 07: errors as in lesson 05; a three-worker pool discounts the report, lines sorted by name
menu-experiments/
├── zero_check.go           ← lesson 02 worked example 1: zero values, buffer and mutex
├── string_bytes.go         ← lesson 02 worked example 2: bytes versus runes
├── divide_check.go         ← lesson 02 worked example 3: multiple returns and discard
├── named_return_check.go   ← lesson 02 worked example 4: named return catching a panic
├── defer_check.go          ← lesson 02 worked example 5: LIFO defer trace
├── slice_growth.go         ← lesson 03 worked example 1: append growth measured
├── slice_alias.go          ← lesson 03 worked example 2: aliasing trap and defences
├── maps_check.go           ← lesson 03 worked example 3: comma-ok and sorted keys
├── structs_check.go        ← lesson 03 worked example 4: tags, embedding, sets
├── receivers_check.go      ← lesson 04 worked example 1: receivers and Celsius
├── interfaces_check.go     ← lesson 04 worked example 2: satisfaction, io.Copy, assertions
├── consumer_check.go       ← lesson 04 worked example 3: consumer interface and fake
├── nil_trap_check.go       ← lesson 04 worked example 4: the typed-nil trap and fix
├── errors_wrap_check.go    ← lesson 05 worked example 1: the wrapping chain, Is versus ==
├── errors_typed_check.go   ← lesson 05 worked example 2: As through a custom Unwrap type
├── status_check.go         ← lesson 05 worked example 3: one function, four statuses
└── recover_check.go        ← lesson 05 worked example 4: Recoverer around a panicking handler, via httptest
```

## Your project so far: the concurrency experiments
<!-- bite: bc9e23e7-e3ea-4ab7-b052-87f4b210e534 -->

```text
menu-experiments/
├── goroutine_check.go      ← lesson 06 worked example 1: a goroutine hands a message over an unbuffered channel
├── channel_check.go        ← lesson 06 worked example 2: buffered send, close, range, drained receive
├── select_check.go         ← lesson 06 worked example 3: select timeouts and the random ready pick
├── deadlock_check.go       ← lesson 06 worked example 4: the all-asleep deadlock, crashes on purpose
├── panic_goroutine_check.go ← lesson 06 worked example 5: a worker panic the parent cannot recover
├── sync_check.go           ← worked example 1: mutex, atomic, Once and WaitGroup counted under -race
├── worker_pool_check.go    ← worked example 2: three workers, six jobs, buffered results, sorted out
├── pipeline_check.go       ← worked example 3: gen into sq into sq, closure propagating
├── fanin_check.go          ← worked example 4: three sources merged by a coordinator-closed channel
├── race_check.go           ← worked example 5: the unsynchronised counter the detector catches
└── race_fixed_check.go     ← worked example 5: the same counter behind a mutex, detector silent
```

## Tradeoffs, limits and extensions
<!-- bite: fb8f1b17-8810-4dd3-b4a5-682f6bd71345 -->

Every pattern here trades a promise for a bound. The pool bounds concurrency and gives back arrival order; sorting at the output is the usual price of a readable result. The merge buys a single closeable output and pays a coordinator goroutine per merge. The pipeline buys composition and pays with an exit problem at every stage that needs solving before you stop a consumer early. `errgroup` buys the first-error-plus-cancellation shape whole, at the price of a module dependency the menu thread deliberately does not take — the hand-rolled pool above is the same arrangement with the seams showing. The race detector buys certainty about executed paths at a heavy runtime cost, which is why it lives in tests and CI rather than in the shipped binary. None of these patterns is the interesting feature; they are the arrangements that keep the interesting feature from leaking goroutines, losing increments, or taking the database down under a spike.

## Before moving on
<!-- bite: 3c08b1db-995f-4914-b9f8-71b56aadcdfa -->

The primitives now have working shapes: a counter a detector caught and then cleared, a pool of three doing the menu's discounting with its output sorted into a promise, a pipeline whose closes chase each other downstream, and a merge that closes exactly once. What none of them can yet do gracefully is stop on purpose mid-flight — tell a pool of workers, a pipeline stage three calls deep, and a database query in one breath that the work is abandoned and should cease. That single shared signal, threaded through every call, is the next lesson.

**Next:** [[languages/02-go/08-context|08 — Context]]. Cancellation and deadlines propagated across API boundaries, the propagation tree, and the `WithValue` discipline that keeps a context from becoming a junk drawer.

## Related
<!-- bite: 2caabf3a-47ea-4689-a77d-16cf88f24afb -->

- [[languages/02-go/06-goroutines-and-channels|Goroutines and Channels]] — the primitives underneath
- [[languages/02-go/08-context|Context]] — the cancellation these patterns thread through
- [[languages/02-go/11-testing-and-benchmarking|Testing]] — where `-race` lives
- [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Java: Concurrency]] — executors and the same patterns with threads
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: c47d2964-d2fe-42ec-9ea0-4c17de4b3ff4 -->

- **Run-verified:** the complete programmes printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each with `go vet <file>` clean and the parallel ones run under the detector — `sync_check.go` (`go run -race`: `connecting once` printed once across fifty goroutines, both counts exactly $5000$, no report), `worker_pool_check.go` (`-race` clean; the six sorted discounted lines as traced, total $10620$), `pipeline_check.go` (`1, 16, 81, 256`), `fanin_check.go` (`merged sorted: [1 2 3 4 5 6]`; the unsorted arrival order is scheduling's and the lesson says so), `race_check.go` (plain runs printed $66225$, $68120$, $64609$ and $57223$ against an expected $100000$ — below expectation every recorded run, exact number varying and not promised; the `-race` run printed the data-race warning with both goroutine stacks on the counter line, its found-two-races summary, exit status $66$, final counter $87339$ that run — the report block in the lesson is that output trimmed, addresses and lines marked as varying), and `race_fixed_check.go` (`-race` clean, final counter exactly $100000$). The menu program above was run as a module and printed its five lines. The `go vet` lock-copy claim was run as a separate fragment: a value-receiver method over a struct holding `sync.Mutex` reports "Inc passes lock by value", exit $1$. The `errgroup` fragment was run in a scratch module against `golang.org/x/sync v0.25.0`: three fetches under `SetLimit(2)` completed (`all fetched`, fetch order varying between recordings), and a group whose first member returned `boom` reported `errgroup wait: boom` from `Wait` with the sibling's context cancelled — it is printed as a fragment here only because the menu thread stays standard-library only.
- Stated, not measured: the race detector's ~10x CPU and ~5x memory costs, the `RWMutex`-under-contention cost comparison, and the pool-sizing guidance (`runtime.NumCPU()` for CPU-bound work, higher but downstream-bounded for I/O-bound). The worker-to-job pairing in the pool picture is modelled for the drawing, as its bite says; the programme's own distribution is dynamic.
- **Level:** Intermediate → Advanced. **Covers:** the `sync` package, worker pools, fan-out/fan-in, pipelines, `errgroup`, and the race detector run for real. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.
