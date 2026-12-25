---
id: e76ce88d-80ad-4ebe-9066-658bbc72702f
kind: interview-bank
---

# Go Interview Questions: Concurrency and Runtime

The concurrency round: goroutines nobody joins for you, channels with a closing rule, a detector that reads races back to you, and a scheduler you may model but must not invent measurements for. Code here was run on `go1.26.10-X:nodwarf5 linux/amd64` while this bank was built; the deadlock and race outputs are real trimmed runs from those programmes, re-run for this bank.

## Goroutines, channels, select

### The goroutine and channel model
<!-- q: interview id="cb5a487d" level="intermediate" hot="2" -->

How do goroutines and channels fit together? Who is allowed to close a channel?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A goroutine is a function launched with `go`, scheduled by the runtime onto a small pool of OS threads; thousands are normal where hundreds of threads would not be.
- `main` returning ends the process immediately — goroutines are not joined — so below, `main` ranges the channel until the sender closes it, and the close is the join.
- An unbuffered channel is a rendezvous: send blocks until a receiver arrives, and vice versa. A buffered channel lets sends complete while room remains; capacity is a backpressure decision.
- Only the sender closes. Receiving from a closed channel drains then yields zero values with `ok` false; sending on one panics; closing twice panics.
- Direction types (`chan<- int`, `<-chan int`) enforce the rule at compile time, as `sendPrices` below may only send and its consumer only receives.

```go
package main

import "fmt"

func sendPrices(prices []int, out chan<- int) {
	defer close(out)
	for _, p := range prices {
		out <- p
	}
}

func main() {
	ch := make(chan int)
	go sendPrices([]int{3000, 2500, 1800}, ch)
	total := 0
	for p := range ch {
		total += p
	}
	fmt.Println("total:", total)
}
```

```text
total: 7300
```

**Follow-up:** Every goroutine you start needs what, exactly?

**Detail worth adding:** A known way to stop. A goroutine blocked forever on a channel is never collected — it leaks, holding its stack and whatever it references. "What makes this exit?" is the first review question for any `go` statement, and an unbounded goroutine-per-job spawn is the characteristic Go bug ([[languages/02-go/06-goroutines-and-channels|lesson 06]]).

**Revise:** [[languages/02-go/06-goroutines-and-channels|Goroutines and Channels]].

</details>

### Select fairness
<!-- q: interview id="839c305d" level="intermediate" hot="1" -->

Two cases of your `select` are ready at once. Which runs?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- One of them, chosen at random — pseudo-randomly, by the runtime. `select` is a deliberate fairness device, not a priority list: text order in the `select` is not preference order.
- Below, with both channels always ready, $20$ picks split $8$/$12$ between them in this run. Another run splits differently; both channels progressing over time is the promise, not any single pick.
- So never write `select` expecting case order to mean "try this first" — use nested selects or an explicit `default` probe if priority is the design.
- A `select` with only `default` and nothing ready is a busy loop: spin is not waiting.
- The two production idioms are timeout (`case <-time.After(d)`) and cancellation (`case <-ctx.Done()`), both shown in [[languages/02-go/06-goroutines-and-channels|lesson 06]].

```go
package main

import "fmt"

func main() {
	a := make(chan int, 1)
	b := make(chan int, 1)
	a <- 1
	b <- 2
	counts := map[int]int{}
	for i := 0; i < 20; i++ {
		select {
		case v := <-a:
			counts[v]++
			a <- v
		case v := <-b:
			counts[v]++
			b <- v
		}
	}
	fmt.Println("picks over 20 selects (1 from a, 2 from b):", counts)
}
```

```text
picks over 20 selects (1 from a, 2 from b): map[1:8 2:12]
```

**Follow-up:** Why would the designers make fairness random instead of first-ready?

**Detail worth adding:** Deterministic first-ready starves the later case forever under load — a ready channel at the top would always win, and the others would never run. Random choice is the cheap fairness mechanism: no queues, no bookkeeping, and over many picks every ready case progresses. That one sentence is the whole [[languages/02-go/06-goroutines-and-channels|lesson 06]] `select` section ([[languages/02-go/06-goroutines-and-channels|lesson 06]]).

**Revise:** [[languages/02-go/06-goroutines-and-channels|Goroutines and Channels]].

</details>

### Deadlock: the fatal error
<!-- q: interview id="03e5ac00" level="intermediate" hot="2" -->

Your Go programme prints `fatal error: all goroutines are asleep - deadlock!`. What happened, and what does it not catch?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Every goroutine is blocked and none can ever wake: below, `main` sends on an unbuffered channel with no receiver, forever. The runtime detects the *all-asleep* case and stops the process with a stack dump.
- This is a real run of the programme below: first line `fatal error: all goroutines are asleep - deadlock!`, goroutine $1$ shown in `chan send`, exit status $2$.
- The detector is all-or-nothing: a *partial* deadlock — one goroutine hanging while others run — is invisible to it and shows up as a request that never returns.
- For a live server the same question is answered with the goroutine profile (`/debug/pprof/goroutine?debug=2`, `SIGQUIT` dump): a count that only climbs is a leak wearing deadlock's clothes.
- The fix is always structural: give the send a receiver, buffer deliberately, select on a done signal, or find who was supposed to close.

```go
package main

func main() {
	ch := make(chan int)
	ch <- 1
}
```

```text
fatal error: all goroutines are asleep - deadlock!

goroutine 1 [chan send]:
main.main()
```

**Follow-up:** The dump shows ten goroutines in `chan receive`. None of them is `main`. Deadlocked or leaked, and how do you tell?

**Detail worth adding:** Leaked, most likely: the programme is alive, so the runtime saw runnable work somewhere and stayed silent, while those ten wait on senders that will never send (or never close). Deadlock detection is a property of the whole process being asleep; a leak is per-goroutine permanence inside a living process. Same stack shapes, opposite remedies ([[languages/02-go/06-goroutines-and-channels|lesson 06]]).

**Revise:** [[languages/02-go/06-goroutines-and-channels|Goroutines and Channels]].

</details>

### Worker pools and fan-in
<!-- q: interview id="e8ffaf21" level="intermediate" hot="2" -->

You must process $10{,}000$ jobs. Why a pool, who closes what, and what order do results come back in?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A pool bounds concurrency at the worker count instead of letting traffic decide: a goroutine per job with no limit is a denial-of-service attack on your own database.
- Shape: $N$ workers range over one shared jobs channel; the producer sends all jobs then closes it; workers exit on range end; a coordinator waits on the `WaitGroup` then closes results.
- `wg.Add(1)` goes before every `go`, with `Done` deferred — adding inside the goroutine races `Wait`, which can see zero and return over unfinished work.
- Arrival order at the results channel is scheduling order, promised to nobody. Below, results are sorted by name before printing, which is the only reason the output is a promise: `beans 1620`, `jollof 2700`, `rice 2250`.
- Buffering results for every job removes one rendezvous entirely, so a worker never blocks on a slow collector; unbuffered results make the collector's pace part of the design (backpressure, or a deadlock in a smaller hat).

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

func workerPool(jobs []Job, workers int) []Job {
	jobCh := make(chan Job)
	resCh := make(chan Job, len(jobs))
	var wg sync.WaitGroup
	for range workers {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for j := range jobCh {
				j.PriceCents -= j.PriceCents / 10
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
	for j := range resCh {
		out = append(out, j)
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
	jobs := []Job{{"jollof", 3000}, {"rice", 2500}, {"beans", 1800}}
	for _, j := range workerPool(jobs, 3) {
		fmt.Println(j.Name, j.PriceCents)
	}
}
```

```text
beans 1620
jollof 2700
rice 2250
```

**Follow-up:** Many goroutines send into one output channel. Who closes it?

**Detail worth adding:** A coordinator, never one of the senders: `go func() { wg.Wait(); close(out) }()` is the fan-in idiom from [[languages/02-go/07-concurrency-patterns|lesson 07]], because no single sender knows when the last value is sent, and closing early makes the next send panic. The capstone's `FetchAll` uses exactly this shape with an index channel so results also keep input order ([[languages/02-go/07-concurrency-patterns|lesson 07]]).

**Revise:** [[languages/02-go/07-concurrency-patterns|Concurrency Patterns]].

</details>

## Detectors, context, runtime

### Reading a race detector report
<!-- q: interview id="e9491277" level="advanced" hot="2" -->

This report landed in CI. Read it to me: what raced, where, and what do you fix?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `WARNING: DATA RACE` with two accesses to one address from two goroutines, at least one a write, no synchronisation between them — here goroutines $9$ and $10$ on the `counter++` line of the programme below.
- The report is trimmed from a real `-race` run of that programme: two reports on the same address, `Found 2 data race(s)`, exit status $66$. Addresses and goroutine numbers vary run to run; the two stacks on one line are the content.
- The plain run printed $60784$ against an expected $100000$ (recorded runs of the same shape printed $66225$, $57223$ and others): each lost increment is two goroutines reading the same value, adding one, and writing back the same total.
- Go's memory model calls a data race undefined behaviour, not "a stale read" — a racy run that prints the right total once has proved nothing.
- The fix is boring on purpose: a mutex serialises the increment ([[languages/02-go/07-concurrency-patterns|lesson 07]]'s fixed counter prints exactly $100000$ under `-race`, silent), or an atomic for single values, or a channel if ownership is really moving.

```go
package main

import (
	"fmt"
	"sync"
)

func main() {
	counter := 0
	var wg sync.WaitGroup
	for i := 0; i < 4; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for j := 0; j < 25000; j++ {
				counter++
			}
		}()
	}
	wg.Wait()
	fmt.Println("final counter:", counter, "expected:", 4*25000)
}
```

```text
==================
WARNING: DATA RACE
Read at 0x... by goroutine 10:
  main.main.func1()
      .../race.go:16

Previous write at 0x... by goroutine 9:
  main.main.func1()
      .../race.go:16
==================
... (a second report on the same address, trimmed)
Found 2 data race(s)
exit status 66
```

**Follow-up:** The suite passed `go test -race` last week. Can you tell the interviewer the code is race-free?

**Detail worth adding:** No, and saying so is the answer they want. The detector is dynamic — it instruments accesses on paths that actually execute. A clean run proves the paths that ran; concurrency that never happened in the test was never checked, which is why `-race` belongs in tests that exercise the parallel paths, not in a smoke check ([[languages/02-go/07-concurrency-patterns|lesson 07]]).

**Revise:** [[languages/02-go/07-concurrency-patterns|Concurrency Patterns]].

</details>

### Context cancellation propagation
<!-- q: interview id="3e3346aa" level="intermediate" hot="2" -->

What does cancelling a context actually reach, and what stays untouched?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Cancellation flows down the tree only: cancelling a parent cancels every descendant, and below, cancelling `childA` cancelled its grandchild while `childB` and the parent kept a nil error.
- The values are printed, not asserted from memory: `grandchild context canceled | childB <nil> | parent <nil>`, then after the parent cancel, `childB context canceled`.
- Every blocking call in the subtree must cooperate: pass the `ctx` into the request, the query, the select — a context ignored is a cancellation that never happened.
- `ctx.Done()` closing is the signal; `ctx.Err()` is the report (`context canceled` vs `context deadline exceeded`). Check `Err()` after `Done`, don't infer from timing.
- Always call the `cancel` function you were handed — the vet check in this probe's first version flagged discarded cancels as a leak, correctly.

```go
package main

import (
	"context"
	"fmt"
)

func main() {
	parent, cancel := context.WithCancel(context.Background())
	defer cancel()
	childA, cancelA := context.WithCancel(parent)
	grandchild, cancelGrandchild := context.WithCancel(childA)
	defer cancelGrandchild()
	childB, cancelB := context.WithCancel(parent)
	defer cancelB()
	defer cancelA()
	cancelA()
	fmt.Println("after cancel childA: grandchild", grandchild.Err(), "| childB", childB.Err(), "| parent", parent.Err())
	cancel()
	fmt.Println("after cancel parent: childB", childB.Err())
}
```

```text
after cancel childA: grandchild context canceled | childB <nil> | parent <nil>
after cancel parent: childB context canceled
```

**Follow-up:** A handler spawns a goroutine with the request context to do background work after responding. Sound?

**Detail worth adding:** No — request contexts are cancelled when the request ends, so the background work is cancelled mid-flight by design. Detach deliberately (`context.WithoutCancel`, or a fresh background context with its own timeout), and say why in a comment. Contexts carry lifetime, not just values ([[languages/02-go/08-context|lesson 08]]).

**Revise:** [[languages/02-go/08-context|Context]].

</details>

### WithValue and the junk drawer
<!-- q: interview id="501683e8" level="advanced" hot="1" -->

`context.WithValue` everywhere — request IDs, users, config, a database handle. What's wrong with this picture?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Context is for signals that scale across call boundaries — cancellation, deadlines, and request-scoped values like a request ID. The moment it becomes a general parameter bag, signatures stop telling the truth.
- Keys must be unexported types, not strings: below, the typed key `requestIDKey` and the bare string `"request-id"` have the same spelling and are *different keys* — the typed lookup still returns `req-42` after the string was overwritten.
- Values in context are invisible to the compiler and to reviewers: needed data belongs in explicit parameters, where missing it is a compile error.
- A value found deep in a call tree cannot be enforced either — `(nil, true)` games and type assertions scattered through helpers are the junk-dealer smell.
- Rule of thumb from [[languages/02-go/08-context|lesson 08]]: if a helper cannot do its job without your value, it should take the value as an argument; context carries `Done` and genuine request-scoped metadata.

```go
package main

import (
	"context"
	"fmt"
)

type ctxKey string

const requestIDKey ctxKey = "request-id"

func main() {
	ctx := context.WithValue(context.Background(), requestIDKey, "req-42")
	fmt.Println("typed key:", ctx.Value(requestIDKey))
	ctx2 := context.WithValue(ctx, "request-id", "bare string key")
	fmt.Println("same spelling, different key:", ctx2.Value(requestIDKey), "|", ctx2.Value("request-id"))
}
```

```text
typed key: req-42
same spelling, different key: req-42 | bare string key
```

**Follow-up:** String keys compile and work. Why does the typed-key discipline still matter?

**Detail worth adding:** Because string keys collide across packages by construction — any library can (and will) choose `"request-id"` independently, and one overwrites the other silently, as the second line above shows by design. An unexported defined type makes your key unforgeable outside your package, which is the whole point ([[languages/02-go/08-context|lesson 08]]).

**Revise:** [[languages/02-go/08-context|Context]].

</details>

### GOMAXPROCS in containers, corrected
<!-- q: interview id="fe11c8e2" level="advanced" hot="2" -->

"Go reads the host CPU count and ignores your container limit, so set `GOMAXPROCS=2` by hand." True?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- That was the old default, and interviewers still ask it in that form. On a current toolchain it is no longer the default.
- `go doc runtime.GOMAXPROCS` on `go1.26.10-X:nodwarf5` states the default is the minimum of logical CPUs, the affinity mask, and — on Linux — the average cgroup quota if present, rounded up, never below $2$ in those conditions, with periodic updates as signals change.
- The host-count behaviour survives as the fallback: `GODEBUG=containermaxprocs=0`, or a module at language version $1.24$ and below, defaults to plain `runtime.NumCPU()`.
- Setting `GOMAXPROCS` explicitly (env or `runtime.GOMAXPROCS(n)`) disables the automatic updates either way, so a hand-set value should be a considered, deliberate one.
- On this machine both numbers printed $8$ — `GOMAXPROCS: 8 NumCPU: 8` — where all three signals agreed; that equality is a recorded observation, not a promise about your container.

```go
package main

import (
	"fmt"
	"runtime"
)

func main() {
	fmt.Println("GOMAXPROCS:", runtime.GOMAXPROCS(0), "NumCPU:", runtime.NumCPU(), "version:", runtime.Version())
}
```

```text
GOMAXPROCS: 8 NumCPU: 8 version: go1.26.10-X:nodwarf5
```

**Follow-up:** Your service declares `go 1.21` in `go.mod` and runs on a $2$-CPU quota on a $64$-core host. What is its default, and what do you quote?

**Detail worth adding:** At language version $1.21$ the fallback applies, so the default is the host count — the old trap, alive for exactly this reason. The complete answer names the version condition, checks `go doc runtime.GOMAXPROCS` on the toolchain in use, and only then decides whether to set the value or the external `automaxprocs` remedy. Naming *both* forms, with the condition that selects each, is the strong answer ([[languages/02-go/13-performance-and-runtime|lesson 13]]).

**Revise:** [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]].

</details>

### The G-M-P scheduler, honestly
<!-- q: interview id="913d3181" level="advanced" hot="1" -->

Explain the G-M-P scheduler. Which parts would you measure, and which are you modelling?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- G is a goroutine, M an OS thread, P a processor context holding a run queue. An M must hold a P to run any G, and there are `GOMAXPROCS` Ps by default.
- Each P has a local queue with a global overflow; an idle P steals work from a busy one, which is what keeps cores fed without central coordination.
- A blocking syscall detaches the M, and the P is handed to another M so queued goroutines keep running — the reason blocking I/O does not stall the process the way it would per-thread.
- The scheduler has been preemptive since Go $1.14$: a tight loop can be interrupted by signal, where older material still describes it as cooperative.
- Honesty clause: [[languages/02-go/13-performance-and-runtime|lesson 13]]'s picture models the steal and detach edges. No trace in that lesson measured a steal or a detach directly — `go test -trace` + `go tool trace` is the tool that would, and that boundary belongs in the answer.

**Follow-up:** A goroutine spins in a tight loop with no calls. Pre-1.14 problem, current problem, or non-problem?

**Detail worth adding:** A pre-1.14 problem: without signals, a loop with no function calls could hog a P indefinitely. Since $1.14$ the runtime preempts it, so the spin wastes its own core but no longer starves its siblings — still a bug as behaviour, no longer a scheduler hostage situation ([[languages/02-go/13-performance-and-runtime|lesson 13]]).

**Revise:** [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]].

</details>

### Blocking code that scales
<!-- q: interview id="4110dac2" level="intermediate" hot="2" -->

Go has no `async`/`await`. How does a Go server handle $10{,}000$ mostly-idle connections without colouring every function?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- You write ordinary blocking code — read, write, query, sleep — and the runtime parks blocked goroutines and runs others on the freed threads. There is no async/sync split in the library surface, so no function colouring.
- Because goroutines start at a couple of KiB of stack (stated runtime figures, not measured here) against roughly MiB for an OS thread, connection-per-goroutine is affordable where thread-per-connection is not.
- The scaling argument is the scheduler's, not the syntax's: blocking detaches the M while the P moves on, and idle Ps steal — the G-M-P picture above is the mechanism underneath this answer.
- Java reached a similar place with virtual threads in version $21$, per the course's stated contrast; Node's single-threaded async model is the opposite trade. Both contrasts are stated, not exercised, in the Go lessons.
- The discipline that makes it safe is bounds: pools for worker concurrency, contexts for lifetimes, and a known exit for every goroutine you start.

**Follow-up:** If blocking is fine, why does anything ever need `context`?

**Detail worth adding:** Because "blocked" and "abandoned" differ: without a context, a goroutine blocked on a slow downstream stays blocked holding its request, its connection and its memory. Context is how blocking code says *stop waiting* — the deadline and cancellation half of the same design ([[languages/02-go/08-context|lesson 08]]).

**Revise:** [[languages/02-go/06-goroutines-and-channels|Goroutines and Channels]].

</details>

## Related
- [[languages/02-go/interview/01-language-and-errors|Language and Errors]] — the values moving between these goroutines
- [[languages/02-go/interview/03-stdlib-testing-and-modules|Stdlib, Testing and Modules]] — `-race` in CI, benchmarks that don't lie
- [[languages/02-go/15-capstone-2-concurrency-tests-and-atomic-reports|Capstone 2]] — a bounded pool over `httptest`, race-run for real

*Source: [reference] — code run on `go1.26.10-X:nodwarf5` (see the bank index); scheduler timings and stack-size figures are labelled stated, not measured, where they appear.*
