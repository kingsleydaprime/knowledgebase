---
id: 954eabc5-7659-457e-a30b-eb657892c92a
---

# Goroutines and Channels

**A goroutine is a function running at the same time as the rest of the program, and a channel is the pipe two goroutines use to hand values to each other.**

## Before you start
<!-- bite: b087dccf-e2c1-4f94-9631-c7dfadecbf91 -->

You need the `menu/` program from [[languages/02-go/05-errors|05 — Errors]]: `Find` returning `(Item, error)`, a wrapped sentinel, a typed validation error, and one `statusFor` mapping errors to statuses. You should be able to say what `panic` and `recover` do in one goroutine, because this lesson is about what happens when there is more than one. This lesson keeps that program's failure lines and adds a concurrent report job to it: a goroutine sends the dish prices over a channel while `main` adds them up.

After this lesson you will be able to:

1. Start a goroutine, say what its small starting stack buys, and say why `main` returning ends everything.
2. Hand values over unbuffered and buffered channels, and state the closing rules without hesitating.
3. Use `select` for waiting on several channels at once, including the timeout and cancellation shapes.
4. Recognise a deadlock, a goroutine leak, and the one job a mutex does better than a channel.

## What goroutines and channels are
<!-- bite: 65537435-ede8-451e-97d4-3b589422f948 -->

Everything so far has run one thing at a time, in order. But a chat server has to listen to thousands of people at once, and one slow user must not hold up everyone else. What runs the worker for each conversation while the rest carries on? A goroutine — a function launched with the keyword `go`, scheduled by the Go runtime onto a small pool of operating system threads. And what passes the message between the worker and the rest of the program? A channel, a typed pipe with a send side and a receive side. This lesson is those two primitives, the rules that keep them from hanging, and the deadlock that waits when the rules are broken.

## Think of it like this
<!-- bite: def61d7d-fd63-4ffb-a620-4f4b5ffbb217 -->

Think of a serving hatch in a kitchen. One cook plates the food and slides it onto the hatch; another cook on the other side picks it up and carries it out. With no shelf on the hatch, the first cook stands there holding the plate until the second cook arrives — they meet, the plate changes hands, and both walk away.

**Where the analogy stops working.** A real hatch never punishes you for sliding a plate through with nobody there: the plate just sits. An unbuffered channel blocks the sender in mid-statement until a receiver arrives, and if nobody ever arrives the whole program can freeze forever. The blocking is not a delivery queue. It is a meeting.

## Where we stopped
<!-- bite: b7e2ba21-4a22-4a7c-86a4-cd2a4de0c787 -->

`menu/main.go` holds the [[languages/02-go/05-errors|lesson 05]] program: `Find` returning `(Item, error)`, the wrapped sentinel, the typed validation error, and `statusFor` printing $404$ and $400$. `menu-experiments/` holds the seventeen standalone programs from [[languages/02-go/02-language-fundamentals|lesson 02]] to [[languages/02-go/05-errors|lesson 05]]. This lesson adds a report job to the menu program — prices sent over a channel by a goroutine, summed by `main` — and five experiments: a rendezvous, a buffered channel closed and ranged, a `select` with a timeout, and two programmes that crash on purpose, one deadlocked and one panicking in a worker.

## Terms used in this lesson
<!-- bite: d0dc86ab-16d2-441d-9e83-f112fa512a0d -->

1. **Goroutine**: A function running concurrently with the rest of the program, started by a `go` statement and scheduled by the Go runtime onto operating system threads. It is not joined automatically when `main` returns.
2. **Channel**: A typed pipe between goroutines. Values enter with `ch <- v` and leave with `v := <-ch`. The value type is part of the channel's type: `chan int` carries integers.
3. **Unbuffered channel**: A channel with capacity $0$. A send blocks until a receiver is ready, and a receive blocks until a sender is ready. The meeting of the two is called a **rendezvous**.
4. **Buffered channel**: A channel created with a capacity, `make(chan int, 10)`. Sends complete while room remains; a send into a full buffer blocks.
5. **Close**: The `close(ch)` operation a sender performs to say no more values are coming. Receivers drain the remaining values, then see the zero value with `ok` equal to `false`.
## Terms used in this lesson: continued
<!-- bite: 97fb1172-98c3-49df-857b-0336be5e7c66 -->

6. **Send-only and receive-only directions**: Restricted channel types, `chan<- int` and `<-chan int`, used in function parameters to say which side a function may use. The restriction is checked at compile time.
7. **`select`**: A statement that waits until one of several channel operations can proceed, then runs that case. If several are ready at once, one is chosen at random.
8. **Deadlock**: A standstill where every goroutine that could move is blocked waiting for another blocked goroutine. The runtime detects the case where *all* goroutines are asleep and stops the program with a fatal error.
9. **Goroutine leak**: A goroutine blocked forever on a channel operation, never collected and never told to stop. The program keeps running, but the goroutine, and whatever it holds, stays.

## Goroutines
<!-- bite: 4cbfd361-1dfc-4f4b-a225-6a23b8ed3a88 -->

```go
go doWork()                          // that's it
go func() { fmt.Println("hi") }()    // anonymous
```

That is the whole syntax: the keyword `go` in front of a function call. A goroutine starts with a small stack — around `2KB`, stated as the runtime's usual figure, growing as needed — against roughly `1MB` for an operating system thread, also stated rather than measured here. Hundreds of thousands of goroutines is normal; hundreds of thousands of threads is not. This is the **green threads / M:N** model: many goroutines multiplexed onto few operating system threads. → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime & Concurrency Models]]

The consequence for how you write code: **you write blocking code and it scales anyway.** There is no `async`/`await`, so there is no function colouring — no split between async and sync versions of every library. When a goroutine blocks on I/O, the scheduler parks it and runs another on that thread. Java reached a similar place with virtual threads in version 21; Node never did. Those two claims are stated for contrast, not exercised here.

**Done when** you can write the `go` form for a named function and for an anonymous one from memory.

## Goroutines: three things that bite immediately
<!-- bite: 4c3f9f41-eb67-4f85-9ef9-61a25e3443d9 -->

**`main` returning kills everything.** Goroutines are not joined automatically:

```go
func main() {
	go fmt.Println("may never print")
	// main returns; the process exits
}
```

The goroutine may or may not be scheduled before `main` returns — there is no guarantee either way, which is exactly the problem. Worked example 1 replaces the guess with a receive, so the handover is certain.

**Goroutines leak, and nothing tells you.** A goroutine blocked forever on a channel is never collected. Unbounded spawning — one per request, per file, per loop iteration, with no bound and no exit path — is *the* characteristic Go bug.

> **Every goroutine you start needs a known way to stop.** If you can't say what makes it exit, you've written a leak.

## Goroutines: the panic that crosses goroutines
<!-- bite: 3dcf5011-2e9e-4f62-a8b0-56072242013c -->

**A panic in any goroutine kills the whole process.** `recover` in the parent does not help, because `recover` only sees its own goroutine — the rule [[languages/02-go/05-errors|lesson 05]] stated and worked example 5 now demonstrates. Anything spawned needs its own recovery if a panic there shouldn't be fatal. → [[languages/02-go/05-errors|Errors]]

## Channels
<!-- bite: bb0e3eb8-5d09-4fc1-8a12-291456c02d2b -->

_"Don't communicate by sharing memory; share memory by communicating."_

```go
ch := make(chan int)        // unbuffered
ch := make(chan int, 10)    // buffered, capacity 10

ch <- 42        // send
v := <-ch       // receive
close(ch)
```

**Unbuffered channels are a rendezvous.** A send blocks until a receiver is ready, and vice versa. That's a synchronisation point, not just a queue — the two goroutines meet.

**Buffered channels** let the sender continue until the buffer fills. Use them when you deliberately want slack between producer and consumer; the capacity is a backpressure decision, not a performance tweak.

## Channels: closing and ranging
<!-- bite: 8bd66d8e-f3b3-406f-859a-bbc74266220c -->

```go
close(ch)               // sender closes; NEVER the receiver
v, ok := <-ch           // ok is false once drained and closed
for v := range ch { }   // loops until the channel is closed
```

Rules that matter:

- **Only the sender closes.** A receiver closing causes a send on a closed channel → panic.
- **Sending on a closed channel panics.** Receiving from one returns zero values forever.
- **Closing twice panics.**
- Closing is a *broadcast*: every receiver unblocks. That's why a `chan struct{}` closed as a signal is the idiomatic "stop everyone" primitive.

## Channels: closing as a broadcast
<!-- bite: 8845ebc1-3764-4e32-b30e-ff1d773bc202 -->

```go
done := make(chan struct{})
go worker(done)
close(done)   // every goroutine selecting on <-done wakes up
```

You don't have to close a channel that's simply garbage collected. Close to signal "no more values are coming", not for cleanup.

**Done when** you can recite the four rules and say, for any channel in a program you've written, who closes it and why.

## Channels: direction types
<!-- bite: c33fb887-8623-4019-a634-6946c0fd1804 -->

```go
func produce(out chan<- int)  // send-only
func consume(in <-chan int)   // receive-only
```

Restricting direction in a parameter is a compile-time guarantee about what a function can do, and it documents intent better than a comment. Use it. A function handed a send-only channel cannot receive from it, close it by accident from the wrong side, or range over it — the compiler refuses all three. The menu program's report job below uses exactly these two restrictions: `sendPrices` may only send, `sumPrices` may only receive.

## `select`
<!-- bite: 89eb8bb4-ebd3-4f65-8593-2007265a32bc -->

```go
select {
case v := <-ch1:
	fmt.Println("from ch1:", v)
case ch2 <- 42:
	fmt.Println("sent to ch2")
case <-time.After(time.Second):
	fmt.Println("timeout")
default:
	fmt.Println("nothing ready")   // makes the whole select non-blocking
}
```

`select` blocks until one case can proceed. If several are ready, it picks **randomly** — deliberately, to prevent starvation. That randomness is a promise about fairness over time, not about any single run: worked example 3 below shows four picks landing on both channels, in an order this run happened to produce, and a re-run may produce a different order.

## `select`: the two idioms
<!-- bite: 77ab6568-5c2d-459a-8c69-2d6a06e20b16 -->

**Timeout:**

```go
select {
case res := <-resultCh:
	return res, nil
case <-time.After(2 * time.Second):
	return nil, errors.New("timed out")
}
```

**Cancellation** — the pattern that becomes `context` in the lesson after next:

```go
for {
	select {
	case <-done:
		return
	case job := <-jobs:
		process(job)
	}
}
```

A `select` with only a `default` and nothing ready is a busy loop. If you find yourself spinning, you want a blocking receive.

## Deadlocks
<!-- bite: 2a6611ba-67f6-4151-a932-b9ac90cd03fd -->

```go
func main() {
	ch := make(chan int)
	ch <- 1     // fatal error: all goroutines are asleep - deadlock!
}
```

An unbuffered send with no receiver blocks forever. The runtime detects the case where *every* goroutine is blocked and panics with a useful message — worked example 4 runs exactly this program and quotes its first line. But it cannot detect a partial deadlock where one goroutine hangs while others run. Those show up as a request that never returns.

```bash
kill -QUIT <pid>      # dump every goroutine's stack
```

`GOTRACEBACK=all` and the `/debug/pprof/goroutine?debug=2` endpoint do the same thing on a live server, and a goroutine count that only ever climbs is the signature of a leak. Those live-server tools are stated here, not run here: no server was started for this lesson.

## When _not_ to use a channel
<!-- bite: 0a64ab29-3126-48a5-a2a2-24c349734445 -->

Channels are the famous feature, so they get over-applied. For plain shared state, a mutex is simpler, faster, and easier to read:

```go
type Counter struct {
	mu sync.Mutex
	n  int
}
func (c *Counter) Inc() { c.mu.Lock(); c.n++; c.mu.Unlock() }
```

This is a **fragment**: the counter as a shape, exercised in full with the race detector in the patterns material that follows this lesson, where the same counter is raced, caught, and fixed. The Go team's own guidance: **use channels for passing ownership of data and for coordination; use mutexes for protecting state.** A channel-based counter is a party trick.

## The menu program now reports concurrently
<!-- bite: 59967c54-a790-4ef2-b7fc-88efcce1ec6d -->

Replace `menu/main.go` with this lesson's version. The [[languages/02-go/05-errors|lesson 05]] failure lines stay; `Find` still returns the wrapped sentinel. The new part is the report: `sendPrices` runs as a goroutine, send-only, closing the channel when the dishes run out, and `sumPrices` ranges over the receive-only end until the close. Run it and `go vet ./...` from inside `menu/`:

```go
package main

import (
	"errors"
	"fmt"
	"net/http"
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

func sendPrices(items []Item, out chan<- int) {
	defer close(out)
	for _, it := range items {
		out <- it.PriceCents
	}
}

func sumPrices(in <-chan int) (total int, count int) {
	for price := range in {
		total += price
		count++
	}
	return total, count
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
	prices := make(chan int)
	go sendPrices(menu.Items, prices)
	total, count := sumPrices(prices)
	fmt.Println("report total cents:", total, "dishes:", count)
}
```

**Done when** it prints the wrapped lookup failure with status $404$, then `report total cents: 7300 dishes: 3` — $3000 + 2500 + 1800 = 7300$, summed by `main` from values a goroutine sent one rendezvous at a time, because the channel is unbuffered and `close` is what ends the range.

## Worked example 1: a goroutine hands a message over
<!-- bite: ea2d5d59-8b64-4c74-9188-e36f7d56c6c0 -->

Save as `menu-experiments/goroutine_check.go` and run it. The goroutine may be scheduled first or `main` may reach the receive first — either way the send blocks until both sides are at the channel, so the print is guaranteed:

```go
package main

import "fmt"

func main() {
	results := make(chan string)
	go func() {
		results <- "garri is ready"
	}()
	message := <-results
	fmt.Println("main received:", message)
}
```

It printed `main received: garri is ready`. Nothing else can be printed first, because `main` has only the receive and the print, and the receive cannot complete until the goroutine's send arrives. Contrast the fragment earlier in this lesson: without the receive, `main` returns and the process exits, goroutine or no goroutine.

## Seeing the rendezvous
<!-- bite: 3ef61622-78a8-42bf-8259-02e1034949e7 -->

The trace from worked example 1 as one picture: the send waits because capacity is $0$, the receive arrives, the value hands over exactly once, and both sides unblock.

![The unbuffered channel rendezvous pictured: a goroutine reaches its send and blocks because nobody is receiving yet, main arrives at the receive, the value garri is ready hands over exactly once through a channel of capacity zero, and main prints it](images/go-rendezvous.svg)

## Worked example 2: buffered, closed, and ranged
<!-- bite: e4b5c081-2c57-45a0-b650-fc7925a593ec -->

Save as `menu-experiments/channel_check.go` and run it. A buffered channel of capacity $2$ takes one send with nobody receiving; then a producer with a send-only parameter feeds an unbuffered channel, and a consumer with a receive-only parameter ranges over it until the producer's deferred `close`, then receives once more from the drained channel to show the zero value and `ok` as `false`:

```go
package main

import "fmt"

func produce(out chan<- int) {
	defer close(out)
	for _, price := range []int{3000, 2500, 1800} {
		out <- price
	}
}

func consume(in <-chan int) {
	for price := range in {
		fmt.Println("price:", price)
	}
	for {
		value, ok := <-in
		fmt.Println("drained receive:", value, ok)
		if !ok {
			break
		}
	}
}

func main() {
	buffered := make(chan int, 2)
	buffered <- 42
	fmt.Println("buffered first receive:", <-buffered)

	unbuffered := make(chan int)
	go produce(unbuffered)
	consume(unbuffered)
}
```

It printed the buffered $42$ back first, then the three prices in send order, then `drained receive: 0 false`. The order of the three prices is fixed here because there is one producer sending sequentially: each send rendezvouses with the consumer's receive before the next value is sent. The drained receive is the closing rule made visible — after the close, a direct receive never blocks, it immediately returns the zero value with `ok` false, forever.

## Worked example 3: `select` waits, times out, chooses
<!-- bite: 84cce969-c816-4f9f-bee8-5c378df46de9 -->

Save as `menu-experiments/select_check.go` and run it. Three acts: a fast sender beats a $200$ millisecond timeout; a slow sender loses to a $50$ millisecond timeout; then two buffered channels, both already holding a value, are selected from four times. Run the third act several times and compare:

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	fast := make(chan string)
	go func() {
		time.Sleep(10 * time.Millisecond)
		fast <- "jollof is ready"
	}()
	select {
	case msg := <-fast:
		fmt.Println("got:", msg)
	case <-time.After(200 * time.Millisecond):
		fmt.Println("timed out waiting for fast")
	}

	slow := make(chan string)
	go func() {
		time.Sleep(2 * time.Second)
		slow <- "too late"
	}()
	select {
	case msg := <-slow:
		fmt.Println("got:", msg)
	case <-time.After(50 * time.Millisecond):
		fmt.Println("timed out waiting for slow")
	}

	ready1 := make(chan int, 1)
	ready1 <- 1
	ready2 := make(chan int, 1)
	ready2 <- 2
	for i := 0; i < 4; i++ {
		select {
		case v := <-ready1:
			fmt.Println("picked:", v)
			ready1 <- v
		case v := <-ready2:
			fmt.Println("picked:", v)
			ready2 <- v
		default:
			fmt.Println("nothing ready")
		}
	}
}
```

The recorded run printed `got: jollof is ready`, then `timed out waiting for slow`, then four picks. The first two lines are the timeout idiom working with wide margins — $10$ milliseconds against $200$, and $50$ against a $2$ second sleep — so they are stable. The picks are not: the recorded run picked $2, 2, 1, 2$, both channels appeared, and `default` never fired because at least one case was always ready. A re-run may pick in a different order and may, rarely, pick one channel all four times. That is the random choice doing its anti-starvation work, not a bug in the program.

## Worked example 4: the deadlock, run on purpose
<!-- bite: 5955f688-692c-4571-9969-7a466e54003c -->

Save as `menu-experiments/deadlock_check.go` and run it under a timeout — it stops itself, so the timeout is a seatbelt, not a rescue. This is the Deadlocks bite's program verbatim:

```go
package main

func main() {
	ch := make(chan int)
	ch <- 1
}
```

It printed one line and exited with status $2$:

```text
fatal error: all goroutines are asleep - deadlock!
```

That first line is quoted exactly; the goroutine stack dump that follows it is trimmed here. The dump names the one goroutine, `goroutine 1 [chan send]`, stopped at the send line. Every goroutine in the process is blocked — there is only one, blocked on a send nobody will receive — so the runtime's all-asleep check fires. A partial deadlock, where one goroutine waits forever while another keeps working, gets no such rescue: nothing is asleep-everywhere, and the hang presents as a request that never returns.

## Worked example 5: a panic in a goroutine
<!-- bite: 49f7bdfd-88f0-47af-bad9-d6b56ab09aa1 -->

Save as `menu-experiments/panic_goroutine_check.go` and run it. `main` installs a `recover`, spawns a worker that panics, and sleeps so there is time for the panic to happen:

```go
package main

import (
	"fmt"
	"time"
)

func main() {
	defer func() {
		if r := recover(); r != nil {
			fmt.Println("main recovered:", r)
		}
	}()
	go func() {
		panic("counter exploded in worker")
	}()
	time.Sleep(100 * time.Millisecond)
	fmt.Println("main still running")
}
```

It crashed. The first line was `panic: counter exploded in worker`, followed by the worker goroutine's stack, trimmed here, and the process exited with status $2$. Neither `main recovered:` nor `main still running` printed: the deferred `recover` in `main` never saw the panic, because recovery is scoped to the goroutine that panics. A spawned worker that must not take the process down needs its own `defer` and `recover` inside itself.

## The Go in this lesson
<!-- bite: 8842687a-e698-4e6d-b254-5bac5c28b7bc -->

1. **`go` and the goroutine**: A call launched concurrently on a small, growable stack, scheduled onto few operating system threads — blocking code that scales because the scheduler parks blocked goroutines.
2. **Unbuffered channels**: Capacity $0$, a rendezvous. Send waits for receive, receive waits for send, and the meeting is a synchronisation point.
3. **Buffered channels**: Capacity as a backpressure decision. Sends proceed until the buffer fills, then block.
4. **Closing rules**: Only the sender closes; send on closed panics; receive on closed returns zero values; close twice panics; closing broadcasts to every receiver.
5. **Direction types**: `chan<-` and `<-chan` parameters, turning "please only send" from a comment into a compile error.
6. **`select`**: Wait on several channels at once, random among the ready cases, with `default` making it non-blocking and `time.After` giving timeouts.
7. **Deadlock and leak**: All-asleep gets a fatal error from the runtime; one goroutine waiting forever while others run gets nothing but a hang and a climbing goroutine count.

## Common pitfalls and traps
<!-- bite: 7e04b888-1597-4b13-a54e-4b910bf0ce54 -->

1. **Letting `main` return while work is still running.** The process exits, goroutines or no goroutines. If a result matters, receive it, wait for it, or range until the channel you need is closed.
2. **Spawning without an exit path.** One goroutine per request, file, or loop iteration with nobody able to stop it is a leak being assembled. Every goroutine needs a known way to stop.
3. **Expecting the parent's `recover` to catch a worker's panic.** It cannot. Recovery lives in the goroutine that panics, and anywhere else it is decoration.
4. **Closing from the receiver, or closing twice.** Both panic. The sender closes, once, and the idiomatic multi-sender case needs a coordinator — that pattern arrives with the worker pools next.
## Common pitfalls and traps: continued
<!-- bite: 535bf659-b8c6-45e1-ac2a-a3725b5ec093 -->

5. **Sending on a closed channel.** It panics where it stands. Receiving from a closed channel is the safe direction: zero value, `ok` false, forever.
6. **Treating a buffered channel as a queue that fixes timing.** Capacity is backpressure design. A large buffer hides a slow consumer until memory or a full buffer exposes it.
7. **Busy-looping on `select` with `default`.** Spinning through an empty `select` burns a core to ask "yet?" repeatedly. Block on the receive instead.
8. **Reaching for a channel to guard plain state.** A counter behind a channel is more machinery than a mutex and harder to read. Channels pass ownership and coordinate; mutexes protect state.

## Check your understanding
<!-- bite: 1aeefb2a-b4ee-498b-bf38-87d1d1b304c8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0ef8090e" -->
   A goroutine sends on an unbuffered channel and no receiver ever arrives. What happens to that goroutine?

   - [ ] It drops the value and carries on
   - [x] It blocks at the send until a receiver arrives
   - [ ] It panics immediately

   <details><summary>Answer</summary>

   It blocks. An unbuffered send is a rendezvous: the send completes only when a receive meets it. If every goroutine ends up blocked that way, the runtime stops the program with the all-asleep fatal error.

   </details>

2. <!-- q: exact id="f7beaa45" answer="panic" -->
   A channel is closed, then closed again. Type what the second `close` does: `panic` or `nothing`.

   <details><summary>Answer</summary>

   `panic`. Closing is a one-time broadcast by the sender. A second close, like a send on a closed channel, crashes the goroutine that performs it.

   </details>

3. <!-- q: gap id="58f52f50" answers="sender" -->
   Only the ___ may close a channel, because a receiver closing it leaves senders facing a send on a closed channel.

   <details><summary>Answer</summary>

   The sender. Ownership of the close sits with whoever is responsible for "no more values", which is also the side free to decide the sequence has ended.

   </details>

4. <!-- q: mcq id="aab0bb1c" -->
   Two cases of a `select` are ready at the same moment. How does Go choose?

   - [ ] The first case written wins
   - [ ] The last case written wins
   - [x] One is chosen pseudo-randomly, to prevent starvation

   <details><summary>Answer</summary>

   Pseudo-randomly. Deterministic first-case-wins would let a busy first channel starve the rest, so the choice is deliberately not yours to predict on any single run.

   </details>

5. <!-- q: open id="9967dc78" -->
   A loop starts one goroutine per incoming job, each blocking on a channel nobody closes. Name the failure, its signature on a live server, and the rule that prevents it.

   <details><summary>Answer</summary>

   Model answer: a goroutine leak. The signature is a goroutine count that only ever climbs, visible in a stack dump from `kill -QUIT <pid>`, `GOTRACEBACK=all`, or `/debug/pprof/goroutine?debug=2`. The rule: every goroutine you start needs a known way to stop — a close, a stop signal, or a bounded lifetime someone can name.

   </details>

6. <!-- q: mcq id="c1e61e98" -->
   `func consume(in <-chan int)` receives a channel. What can `consume` legally do with it?

   - [ ] Send values and close it
   - [x] Receive values and range over it, nothing more
   - [ ] Convert it back to a two-way channel and send

   <details><summary>Answer</summary>

   Receive only. The direction type is a compile-time restriction: no sends, no close, no conversion back. That is the value of declaring the side the function needs.

   </details>

## Check your understanding: worked problems
<!-- bite: b3bbb3e2-87f5-4ae6-b044-a2d56f91e888 -->

1. <!-- q: exact id="05f3e8a6" answer="2" -->
   `ch := make(chan int, 2)`. Two sends of $10$ and $20$ run with no receiver yet. Type how many values the buffer holds after the second send.

   <details><summary>Answer</summary>

   $2$. Capacity $2$ means the first two sends complete without meeting a receiver. A third send would block until a receive frees a slot — capacity is backpressure, not a promise of room.

   </details>

2. <!-- q: exact id="a39cb0a1" answer="60" -->
   A producer sends $10$, $20$ and $30$ on an unbuffered channel, then closes it. A consumer ranges over the channel adding each value. Type the final total.

   <details><summary>Answer</summary>

   $60$. Trace it one rendezvous at a time: $10$ arrives, total $10$; $20$ arrives, total $30$; $30$ arrives, total $60$; the close then ends the range. The close is what lets `range` finish — without it the consumer would block waiting for a fourth value forever.

   </details>

3. <!-- q: exact id="f670fe0b" answer="nothing ready" accept="nothing ready" -->
   A `select` has one receive case on an empty unbuffered channel and a `default` that prints the words `nothing ready`. A receiver is not waiting on any sender. Type exactly what prints.

   <details><summary>Answer</summary>

   `nothing ready`. No case can proceed, so `default` runs immediately instead of blocking: that is what makes the whole `select` non-blocking, and also what turns it into a busy loop if you repeat it in a `for` without waiting.

   </details>

4. <!-- q: open id="f01c08f8" -->
   Classify each standstill — runtime-detected deadlock or partial deadlock — and say what an observer sees: (a) the only goroutine sends on an unbuffered channel with no receiver; (b) a worker blocks receiving on a channel whose sender is itself blocked sending to a full buffered channel, while `main` keeps serving other requests.

   <details><summary>Answer</summary>

   Model answer: (a) is detected: every goroutine is asleep, so the runtime stops the program with `fatal error: all goroutines are asleep - deadlock!` and a stack dump. (b) is partial: the process lives and other work proceeds, so the observer sees the affected request never return, and only a goroutine dump (`kill -QUIT`, `GOTRACEBACK=all`, or the pprof endpoint) shows the two goroutines waiting on each other.

   </details>

## Practice — independent task
<!-- bite: 5ba0d27a-fa49-4bf6-ae0b-c1e087d23e95 -->

In `menu/` and `menu-experiments/`:

1. In the menu program, change the report channel to buffered with capacity $1$, and predict — in a comment beside the change — whether `sendPrices` can now run ahead of `sumPrices`, and by how much. Run it, compare, then restore the unbuffered version.
2. Write `menu-experiments/leak_check.go`: print `runtime.NumGoroutine()`, start one goroutine that blocks receiving on a channel nobody closes, print the count again, and predict both numbers before you run it. The program then exits by `main` returning, which is the only way out a leaked goroutine ever gets.
3. Write `menu-experiments/counter_done_check.go`: a `Counter` with a `sync.Mutex`, ten goroutines each incrementing it $1000$ times, each signalling a `done` channel when finished, and `main` receiving ten signals before printing the total.

**Done when** your capacity prediction matches the run and the unbuffered version is restored, `leak_check.go` prints a count one higher after the blocked goroutine starts, and the counter program prints $10000$ from ten goroutines that each had a known way to finish.

## Your project so far
<!-- bite: 06a5302c-dacc-4819-9d1e-a42d04d674ab -->

```text
menu/
├── go.mod                  ← lesson 01: module menu, written by go mod init
└── main.go                 ← lesson 06: Find returns (Item, error); a goroutine sends prices, main ranges and sums the report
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
<!-- bite: 3978b1eb-548e-4e53-8cd5-02371fd911c0 -->

```text
menu-experiments/
├── goroutine_check.go      ← worked example 1: a goroutine hands a message over an unbuffered channel
├── channel_check.go        ← worked example 2: buffered send, close, range, drained receive
├── select_check.go         ← worked example 3: select timeouts and the random ready pick
├── deadlock_check.go       ← worked example 4: the all-asleep deadlock, crashes on purpose
└── panic_goroutine_check.go ← worked example 5: a worker panic the parent cannot recover
```

## Tradeoffs, limits and extensions
<!-- bite: 275e64c9-de83-4405-8850-bb64cbe04d7f -->

The bargain of this lesson is blocking code that scales: no async split, no colouring of every library into two versions, because the scheduler parks a blocked goroutine and runs another on its thread. The price is discipline the compiler only partly enforces. Directions and types are checked; lifetimes are not. Nothing stops you spawning a goroutine with no exit, closing from the wrong side, or meeting yourself in a rendezvous nobody else attends — the runtime catches only the all-asleep case, and even that as a crash, not a diagnosis. The `select` random choice and the randomised scheduler are the same philosophy: fairness bought by refusing to promise an order. And the channel itself is deliberately narrow: it passes ownership and coordinates meetings, while plain shared state still belongs to a mutex, which the patterns material takes up next with pools, pipelines, and the race detector that watches the sharing.

## Before moving on
<!-- bite: 124274ce-5db3-44f8-82ee-03bed4f32eb8 -->

Two things are running at once now, meeting at channels whose closing rules you can recite: who closes, what a drained receive returns, why a `select` sometimes picking at random is fairness rather than chaos. The menu program reports concurrently and prints the same honest total every run, because summing does not care about arrival order. What it cannot yet do is bound the work — stop a pool of workers from growing without limit, share one counter safely under a detector's eye, or cancel the lot when the first job fails. Those are arrangements of these same primitives at working scale.

**Next:** [[languages/02-go/07-concurrency-patterns|07 — Concurrency Patterns]]. `sync` put to work: worker pools, fan-in and fan-out, pipelines, `errgroup`, and `go run -race` catching the counter this lesson only drew.

## Related
<!-- bite: 3661efcc-5168-4514-81dc-3c8854a93c3f -->

- [[languages/02-go/07-concurrency-patterns|Concurrency Patterns]] — `sync`, worker pools, and the race detector
- [[languages/02-go/08-context|Context]] — cancellation done properly
- [[languages/02-go/13-performance-and-runtime|Performance and the Runtime]] — `GOTRACEBACK` dumps, pprof goroutine stacks, and a climbing count read as a leak
- [[languages/01-java/02-jvm-and-concurrency/index|Java: JVM & Concurrency]] — threads, and virtual threads arriving at the same place
- [[os/index|Operating Systems]] — what the runtime is scheduling onto
- [[languages/02-go/index|Go course map]]

## About this lesson
<!-- bite: 177de922-114d-4f7d-b922-6f43fed0e354 -->

- **Run-verified:** the complete programmes printed here were compiled and run on the authoring machine with `go version go1.26.10-X:nodwarf5 linux/amd64`, standard library only, each with `go run <file>.go` and `go vet <file>` clean — `goroutine_check.go` (the rendezvous print exactly as traced), `channel_check.go` (buffered $42$ first, the three prices in send order, then the drained `0 false`), `select_check.go` (the fast case received, the slow case timed out at $50$ milliseconds against a $2$ second sleep, and four ready-picks landing on both channels in the order `2, 2, 1, 2` — that order is one run's outcome and the lesson says re-runs differ), `deadlock_check.go` (run under a timeout; it stopped itself with `fatal error: all goroutines are asleep - deadlock!`, exit status $2$, stack dump trimmed), and `panic_goroutine_check.go` (run under a timeout; it crashed with `panic: counter exploded in worker`, exit status $2$, neither recovery line printed). The menu program above was run as a module and printed its three lines, `report total cents: 7300 dishes: 3` included. One wording correction from the earlier text: a bare `go fmt.Println(...)` followed by `main` returning is not guaranteed to print nothing — it is guaranteed to be a race — so the lesson states it that way and demonstrates the certain version with a receive.
- Stated, not exercised: the `2KB` goroutine stack against roughly `1MB` per operating system thread (no goroutine-count or memory measurement was run), the Java virtual-thread and Node contrasts, the `kill -QUIT`, `GOTRACEBACK=all`, and pprof dumping tools on a live server (no server was started), and the scheduler parking behaviour beyond the blocking this lesson's own programmes observed.
- **Level:** Intermediate. **Covers:** goroutines and the M:N model, unbuffered rendezvous and buffered backpressure, closing and direction rules, `select` with its timeout and cancellation idioms, deadlock and leaks, and when a mutex beats a channel. `[reference]` material, run-verified as above; no production Go project stands behind these notes yet.
