---
id: 98dac4f2-8c88-4e2c-a6b7-497aca90186a
---

# Calling Other Services Safely 1: Deadlines and Retries

GetContact normally takes 5 ms. One Friday it takes 4 seconds, because the API's database is slow for a minute — and notifications, having no deadline, waits the whole 4 seconds, retries at once, and triples the load on the already-slow API until customers placing orders time out too. Nothing was broken. How did one slow minute become everyone's outage, and what stops the chain reaction?

## Before you start
<!-- bite: bd4d06be-766b-4baa-b83e-b4b202cec228 -->

You should have:

1. [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], with the API and the notifications service both running, and `GRPCCustomers.Contact` giving `GetContact` 500 ms.
2. [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-2|gRPC 2]]' deadlines, contexts and status codes — `UNAVAILABLE`, `RESOURCE_EXHAUSTED`, `DEADLINE_EXCEEDED` all come from there.
3. [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]]' `WithoutCancel` exception — the one deliberate way to break a deadline you meant to keep.

After this lesson you will be able to:

1. Explain cascading failures, and why slow is often worse than down (with the arithmetic).
2. Put a deadline on every call with `context.WithTimeout`, and let Go pass the remaining time on by itself.
3. Retry only temporary errors, a couple of times, with backoff and jitter, and never past the deadline.

## What calling a service safely means
<!-- bite: 8027bb38-7e41-44a3-9038-ada752fdbfd6 -->

**Calling another service safely means never waiting longer than the answer is worth, and retrying only what's safe to repeat and only when it might help.** Each call between services is a small bet that the other side is healthy. The habits in this lesson — a deadline on every call, deadlines that shrink as they travel, careful few retries — stop one lost bet from spreading through the whole system. [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] adds the circuit breaker and fallbacks, and [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]] proves who is calling.

This is part 1 of 3.

## What to install
<!-- bite: 63291733-3dba-4fe1-9f70-f21b276b9310 -->

Nothing to install for this part — retries are twenty lines of standard library. [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] installs the circuit breaker (`github.com/sony/gobreaker/v2`), and part 3 uses `openssl` for service keys.

Retries themselves need nothing beyond the standard library (`math/rand/v2` for jitter).

## Where we stopped
<!-- bite: 5655770d-f01f-4a9b-b846-87e287f01707 -->

Picture lunchtime next Friday:

1. The API is busy, and its database is slow for a minute. `GetContact` normally takes 5 ms; now it takes 4 seconds.
2. Suppose notifications had no deadline on its calls. Each one waits the whole 4 seconds.
3. Events pile up in the stream. Notifications' code, seeing errors when calls finally fail, retries straight away. Then again.
4. The API, already slow, now gets three times as many `GetContact` calls as usual, from the retries. It slows down more. Customers' order requests on the API, which share the same database and CPU, start timing out too.

Nothing was broken. One database was slow for a minute. But the way notifications *called* the API turned a slow minute into an outage for customers placing orders. That chain reaction is called a **cascading failure**, and it's the classic way systems of many services fall over.

And separately, there's the hole [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]] left open: anything on the internal network can call `GetContact` and read any customer's email and phone number.

## Think of it like this
<!-- bite: 1db308a2-1ee7-46ae-9963-becb48877fe2 -->

Mama sends her boy to the market for tomatoes. She says: "Be back in 30 minutes, whatever happens."

If the tomato seller's queue is long, the boy waits... until 25 minutes, then comes home with whatever he has. He doesn't stand there all day while Mama's stew burns.

If the seller was out of tomatoes this morning, and again at noon, Mama doesn't send him a third time at 12:30. She says "the tomato seller is closed today; use tinned tomatoes", and tries again later.

And the seller only gives the boy Mama's usual order if he shows Mama's card. A stranger saying "Mama sent me" gets nothing.

The 30 minutes is a deadline. Not sending him a third time is a circuit breaker. Tinned tomatoes are a fallback. The card is a service token.

**Where the picture stops working.** The boy can see the queue and judge it. A service can't see inside the one it calls; it only sees how long answers take and how often they fail. So everything here is decided from those two numbers.

## Terms used in this lesson
<!-- bite: 2ed4fcff-a7e3-4a5d-bbbb-42603f386a60 -->

1. **Cascading failure**: This is when a problem in one service spreads to the services that call it, and then to the services that call *them*.
2. **Deadline**: This is the latest time a caller will wait for an answer. A **timeout** is the same idea written as a length of time ("500 ms").
3. **Deadline propagation**: This is passing the remaining time on to the next call, so a service doesn't start work its caller has already stopped waiting for.
4. **Retry storm**: This is when many callers retry at once, multiplying the load on a service that's already struggling.
5. **Jitter**: This is randomness added to retry waits, so callers don't all retry at the same instant.
6. **Circuit breaker**: This is a switch in the caller that stops calling a service for a while after too many failures, fails at once instead, and then tries again carefully.
7. **Fallback**: This is what you do instead when a call fails: a default, a cached answer, or "try later".
8. **Bulkhead**: This is a limit on how many calls to one service can be in progress at once, so one slow service can't take up everything you have. (Named after the walls in a ship that stop one leak from sinking the whole ship.)
9. **Service identity**: This is proof of *which service* is calling, as opposed to which user.

## Step 1: why waiting is the enemy
<!-- bite: 168f2187-27e7-44f1-bb52-3c0825e5694d -->

Every call that's waiting holds something: a goroutine, memory, a slot in the consumer, a database connection, a person waiting for an answer. Waiting calls pile up faster than you'd think.

If a service gets 100 calls a second and each takes 5 ms, about **half a call** is in progress at any moment. If each takes 4 seconds, **400 calls** are in progress at once, each holding its resources. Same traffic, 800 times the resources, just from slowness.

That's why **slow is often worse than down**. A service that's down fails in a millisecond, and callers move on. A service that's slow holds every caller for as long as it's allowed to.

So the rules come down to: **don't wait long, don't wait for things that won't come, and don't make it worse.**

## Seeing what slowness costs
<!-- bite: bde13a69-fa84-4653-b165-3ebee05ef47e -->

![Why slow is worse than down: at 100 calls a second, a 5 ms call means about half a call in flight; the same traffic at 4 seconds means 400 calls in flight, each holding a goroutine, a connection and a consumer slot: 800 times the resources from slowness alone; a down service fails in a millisecond and callers move on](../../../images/nh-slow-inflight.svg)

## Step 2: deadlines everywhere, and passed on
<!-- bite: e2e4e2aa-c05c-4411-a6ee-9df42f78b8cc -->

[[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-2|gRPC 2]] put a deadline on every gRPC call with `context.WithTimeout`, and [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]' `GRPCCustomers` already gives `GetContact` 500 ms. How long should it be? Look at how long the call takes when things are healthy ([[backend/frameworks/net-http/08-production/076-observability-2|Observability 2]]' metrics will tell you exactly), and set the deadline at a few times the slow end of normal. `GetContact` normally takes 5 ms, and on a bad day 50 ms; 300 ms gives plenty of room, and turns a 4-second disaster into a quick, clear failure:

```go
ctx, cancel := context.WithTimeout(ctx, 300*time.Millisecond)
defer cancel()
```

**Passing the remaining time on is where Go shines.** In most languages you have to do it by hand: work out how much time is left and give the next call no more. In Go, it happens by itself, for three reasons that fit together:

1. **`context.WithTimeout` can only shorten a deadline, never lengthen it.** If the parent context has 50 ms left, `WithTimeout(ctx, 300*time.Millisecond)` gives a context with 50 ms, not 300.
2. **gRPC sends the deadline with the call.** The server's handler gets a `ctx` whose deadline is the caller's ([[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-2|gRPC 2]] tested this: a 100 ms deadline stopped a 1-second handler in 0.10 s).
3. **Every call we make inside a handler uses that `ctx`.** Postgres queries, Redis calls, the next gRPC call: each inherits whatever time is left.

So if notifications gives the API 300 ms, and the API's `GetContact` handler had to call a third service after 250 ms of work, that call gets 50 ms, automatically. Nobody does work nobody's waiting for. **The only way to break it is to start a fresh context**, with `context.Background()` inside a handler, which throws the caller's deadline away. Don't, except on purpose, the way [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]] used `context.WithoutCancel` for a save that must finish.

The consumer adds one more layer: [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] gave each event's handler 20 seconds in all, so even a handler making several calls can't hold a message past its ack wait.

## Step 3: retry carefully, or not at all
<!-- bite: 33d3d588-3c6d-46e5-9952-8acc281346b0 -->

Retries fix brief blips: a restart, a dropped connection. They also cause retry storms. So every retry needs four answers:

1. **Is the call safe to repeat?** `GetContact` and `GetDish` only read, so yes. A call that *does* something (charge a card, send a text) is only safe to retry if it's idempotent, with a key, like [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1]].
2. **Is the error worth retrying?** Only temporary ones: `UNAVAILABLE` ([[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-2|gRPC 2]] kept that code for exactly this) and `RESOURCE_EXHAUSTED` ("I'm overloaded, back off"). Never `NOT_FOUND`, `INVALID_ARGUMENT` or `PERMISSION_DENIED`: they'll fail the same way every time. And not `DEADLINE_EXCEEDED`: the deadline has passed, so there's no time left to try again.
3. **How many times?** Few: two retries at most. Three layers each retrying three times means one failure becomes 27 calls at the bottom.
4. **How long to wait?** A little, growing, with jitter: about 50 ms, then about 100 ms, each plus a random amount.

`internal/resilience/retry.go`:

```go
// Package resilience holds the habits every call to another service needs. It knows nothing about Mama Put.
package resilience

import (
	"context"
	"math/rand/v2"
	"time"

	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
)

// Temporary says whether a gRPC error is worth trying again: the service may answer next time.
func Temporary(err error) bool {
	switch status.Code(err) {
	case codes.Unavailable, codes.ResourceExhausted:
		return true
	}
	return false
}

// Retry calls fn up to 1+retries times, while it fails with an error retryable says is temporary.
// It waits base, then 2×base, ..., each plus up to the same again at random, and never past ctx's deadline.
func Retry[T any](ctx context.Context, retries int, base time.Duration, retryable func(error) bool,
	fn func(context.Context) (T, error)) (T, error) {
	var (
		res T
		err error
	)
	for attempt := 0; ; attempt++ {
		res, err = fn(ctx)
		if err == nil || attempt == retries || !retryable(err) {
			return res, err
		}
		wait := base << attempt
		wait += rand.N(wait) // jitter: callers that failed together don't retry together
		if dl, ok := ctx.Deadline(); ok && time.Until(dl) < wait {
			return res, err // no time left for another try; give up now with the real error
		}
		select {
		case <-ctx.Done():
			return res, err
		case <-time.After(wait):
		}
	}
}
```

1. **`Retry[T any]` is generic**, so it works for any call: `Retry(ctx, 2, 50*time.Millisecond, resilience.Temporary, func(ctx context.Context) (*menuv1.GetDishResponse, error) {...})` returns a `*menuv1.GetDishResponse`.
2. **`rand.N(wait)`** (from `math/rand/v2`) is a random duration between zero and `wait`, so the actual waits are 50–100 ms, then 100–200 ms. Two hundred notifications copies that all failed at 12:40:00.000 retry spread across 50 milliseconds instead of at once.
3. **It won't sleep past the deadline.** If there's 30 ms left and the next wait is 60 ms, there's no point waiting; it returns the real error now. That's the deadline from step 2, respected by the retry as well.
4. **The `select` on `ctx.Done()`** means a caller that gives up stops the waiting too, instead of sleeping on regardless.

The tests ran these against a real gRPC server over `bufconn`: a server that answered `UNAVAILABLE` twice and then succeeded was called **3** times and the call succeeded; a server that answered `NOT_FOUND` was called exactly **once**; and with only 60 ms left on the context, a failing call was tried once and gave up in 3 ms instead of waiting for a retry it had no time for.

## Seeing retries multiply
<!-- bite: ff63928c-5e32-4961-9b9c-642453c722b7 -->

![Three layers that each try three times turn one failure into 27 calls at the bottom service; notifications retries at most 3 quick attempts, about 50 ms then 100 ms plus jitter (rand.N), never past the deadline, and leaves longer failures to the stream's delayed NAK minutes later](../../../images/nh-retry-layers.svg)

**Remember the retries we already have.** The notifications consumer NAKs a message whose handler failed, and JetStream gives it back later, with growing delays ([[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]). That's a slow outer retry, seconds to minutes apart. So the inner retry only needs to cover a blip of a few hundred milliseconds; anything longer is the stream's job. Two layers, each doing the job it's good at.

(gRPC can also retry by itself, set per method in a "service config" given to the client with `grpc.WithDefaultServiceConfig`. It's a fine alternative. Writing it out shows what it does, and lets the breaker in step 4 see each whole attempt.)

## The Go in this lesson
<!-- bite: 7c745446-c3ab-4fde-ad12-13346cbbc9b3 -->

1. **`context.WithTimeout` only ever shortens**: a child context's deadline is the earlier of its own and its parent's — which is what makes deadline propagation automatic, with no sums to work out.
2. **`ctx.Deadline()`**: the deadline and whether there is one, so code can decide there is no time for another try.
3. **A generic helper, `Retry[T any](..., fn func(context.Context) (T, error)) (T, error)`**: one retry loop for every kind of call, with typed results.
4. **`math/rand/v2`'s `rand.N(d)`**: a random duration from 0 up to `d`, for any integer type including `time.Duration` — the jitter.
5. **`select` on `ctx.Done()` beside `time.After(wait)`**: the caller giving up stops the wait too, instead of sleeping on regardless.

## Your project so far
<!-- bite: c2a2dbb2-059d-4d7c-8f9b-4a5fcde28aef -->

```text
mama-put/
└── internal/
    └── resilience/          ← NEW: shared, knows nothing about Mama Put
        └── retry.go         ← Temporary (UNAVAILABLE, RESOURCE_EXHAUSTED), Retry[T]:
                               backoff 50 ms, 100 ms + jitter, never past the deadline
```

## Common mistakes
<!-- bite: 1f5762b6-0cdb-4536-9e03-d62206f4fb79 -->

1. **No deadline.** One slow service holds every caller. Every call gets one.
2. **`context.Background()` inside a handler.** It throws away the caller's deadline, and work carries on that nobody's waiting for.
3. **Retrying everything.** `NOT_FOUND` and `PERMISSION_DENIED` will fail the same way forever.
4. **Retrying without jitter.** Everyone retries at the same instant, and the struggling service gets a wave instead of a trickle.
5. **Retries at every layer.** They multiply (3 × 3 × 3 = 27). Retry at one layer, briefly, and let the stream do the slow retries.

## Check your understanding
<!-- bite: 54b72fcb-566b-4972-a021-36d1b5df3892 -->

Try each one before you open the answer.

1. <!-- q: open id="d6466aba-4f6f-421c-876c-f2659f67a865" -->
   Why can a service that's slow do more damage than one that's down?

   <details><summary>Answer</summary>

   A service that's down fails in milliseconds, and its callers move on. A slow one holds every caller (goroutines, connections, consumer slots) for as long as they'll wait, so resources pile up: 4-second calls at 100 a second means 400 in flight instead of half of one — 800 times the resources, from slowness alone.

   </details>

2. <!-- q: open id="480b8c6e-b331-43a5-8e7e-85e8d0c1c45f" -->
   Notifications gives `GetContact` 300 ms. Inside, the API spends 250 ms and then calls a third service with `context.WithTimeout(ctx, time.Second)`. How long does the third call get, and why?

   <details><summary>Answer</summary>

   About 50 ms. `context.WithTimeout` can only shorten a deadline: the context it's given already ends 50 ms from now (the 300 ms notifications sent, minus the 250 ms spent), so asking for a second still gives 50 ms. Nobody does work nobody's waiting for — gRPC carries the deadline to the next service, and every call inside uses that `ctx`.

   </details>

3. <!-- q: mcq id="91736b76-4029-4ad1-8b31-78126f2023a7" -->
   Which gRPC codes does `resilience.Temporary` retry?

   - [x] `UNAVAILABLE`
   - [ ] `NOT_FOUND`
   - [x] `RESOURCE_EXHAUSTED`
   - [ ] `DEADLINE_EXCEEDED`
   - [ ] `PERMISSION_DENIED`

   <details><summary>Answer</summary>

   Only `UNAVAILABLE` and `RESOURCE_EXHAUSTED` — temporary by definition ("try me again in a moment"). `NOT_FOUND`, `INVALID_ARGUMENT` and `PERMISSION_DENIED` will fail the same way every time. `DEADLINE_EXCEEDED` means the time we had is gone, so there's nothing left to try in.

   </details>

4. <!-- q: exact id="51d36111-2aec-4726-b70b-f0e15258c7f3" answer="27" accept="twenty-seven" -->
   Three layers between Mama Put and a struggling service each retry three attempts. One failure at the top becomes how many calls at the bottom?

   <details><summary>Answer</summary>

   27 — 3 × 3 × 3. That's why the rule is: retry at one layer, briefly (here: 2 retries, about 50 ms then 100 ms plus jitter), and leave the slow retries to the stream's delayed NAK.

   </details>

5. <!-- q: mcq id="46a14f06-a39e-426b-90e7-062890c2f7b1" -->
   A context has 60 ms left. `Retry` is about to wait 100 ms before its next attempt. What does the lesson's `Retry` do?

   - [ ] Waits the 100 ms, then tries anyway
   - [x] Returns the real error now — there is no time for another try
   - [ ] Waits 60 ms and tries at the deadline
   - [ ] Starts a fresh context and waits

   <details><summary>Answer</summary>

   It returns now. `Retry` checks `ctx.Deadline()` before sleeping: if the wait wouldn't fit, waiting is just a slower failure. (The test proves it: with 60 ms left, a failing call was tried once and gave up in 3 ms.)

   </details>

## Practice
<!-- bite: 8215de51-2c7e-4071-b76a-85d81f477d6d -->

1. Write `internal/resilience` (from step 3) and its tests against a `bufconn` fake: `UNAVAILABLE` twice then success (3 calls), `NOT_FOUND` (exactly 1 call), and the 60 ms-left case (gives up at once).
2. Change `GRPCCustomers.Contact` to its 300 ms deadline from step 2, and wrap the call in `Retry` with 2 retries at 50 ms.
3. Find every `context.Background()` in your handlers and justify each one, or replace it with the request's `ctx`.

**Done when** a 1-second fake fails a 100 ms call in about 100 ms; `UNAVAILABLE` is retried and `NOT_FOUND` isn't; with too little time left there is no retry; and the retry tests pass with `-race`.

## Before moving on
<!-- bite: a03268a1-1459-4988-8c92-03b22c1ef89f -->

Deadlines and careful retries are in. But picture the API down for a full minute, not a blip: every message still waits for its deadline, fails, retries its two quick tries, and arrives at the stream — hundreds of doomed calls, each adding load to a service that is already on its knees. [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] teaches the caller to stop calling for a while, and what to do instead.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]].

## Related
<!-- bite: 3edd993a-659d-446b-a9bb-c78a701fd514 -->

- [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Next: Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-2|gRPC 2]] — the deadlines and status codes this lesson depends on
- [[backend/frameworks/express/07-more-than-one-service/066-calling-services-safely-1|The same lesson in Express]] — deadlines passed on by hand, in a language without contexts

## About this lesson
<!-- bite: d8cfcc7e-2901-46b0-99e4-ea796f4d83ae -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 67, part 1 of 3 on calling other services safely, in [[backend/frameworks/net-http/index|net/http]]. Covers cascading failures and why slow is worse than down, deadlines with contexts and why Go propagates them automatically, and a generic retry helper with temporary-only codes, exponential backoff, jitter and deadline awareness.
- **History:** part 1 of the old lesson *Calling Other Services Safely*, split on 2026-12-10 without re-checking the content; brought to the standard on 2026-12-12, its share of the old whole-topic quiz, Go list and mistakes split across parts 1–3.
