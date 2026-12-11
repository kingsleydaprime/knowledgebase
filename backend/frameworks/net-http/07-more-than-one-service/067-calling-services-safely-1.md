---
id: 98dac4f2-8c88-4e2c-a6b7-497aca90186a
---

# Calling Other Services Safely 1: Deadlines and Retries

**Calling another service safely means never waiting longer than the answer is worth, retrying only what's safe to repeat and only when it might help, stopping calls to a service that's clearly unwell so you don't make it worse, and proving who you are when you call.** Each call between services is a small bet that the other side is healthy. These are the habits that stop one lost bet from spreading through the whole system.

## Before you start
<!-- bite: bd4d06be-766b-4baa-b83e-b4b202cec228 -->

You should have finished [[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-1|lesson 25]], with the API and the notifications service both running. This lesson builds on lesson 22's deadlines and status codes, lesson 12's careful token checks, and lesson 13's default-deny policy, now for programs instead of people.

After this lesson you will be able to:

1. Explain cascading failures, and why slow is often worse than down.
2. Use Go contexts so every call has a deadline, and the remaining time is passed on by itself.
3. Retry only temporary errors, a couple of times, with backoff and jitter, and never past the deadline.
4. Wrap calls in a circuit breaker with gobreaker, counting only failures that mean "unwell".
5. Choose fallbacks, and keep the number of calls in flight small.
6. Prove which service is calling with short-lived signed tokens on every gRPC call, check them with a default-deny table, and know when to add TLS.

## What to install
<!-- bite: 63291733-3dba-4fe1-9f70-f21b276b9310 -->

One Go module, for the circuit breaker:

```bash
go get github.com/sony/gobreaker/v2@latest
```

**gobreaker** is a small, widely used circuit breaker. Version 2 is generic: a breaker for calls that return a `*menuv1.GetDishResponse` is a `*gobreaker.CircuitBreaker[*menuv1.GetDishResponse]`, so results come back typed.

You'll also make a key pair for the notifications service with `openssl`, which comes with Linux and macOS (on Windows it comes with Git for Windows, in Git Bash). Check with `openssl version`.

## Where we stopped
<!-- bite: 5655770d-f01f-4a9b-b846-87e287f01707 -->

Picture lunchtime next Friday:

1. The API is busy, and its database is slow for a minute. `GetContact` normally takes 5 ms; now it takes 4 seconds.
2. Suppose notifications had no deadline on its calls. Each one waits the whole 4 seconds.
3. Events pile up in the stream. Notifications' code, seeing errors when calls finally fail, retries straight away. Then again.
4. The API, already slow, now gets three times as many `GetContact` calls as usual, from the retries. It slows down more. Customers' order requests on the API, which share the same database and CPU, start timing out too.

Nothing was broken. One database was slow for a minute. But the way notifications *called* the API turned a slow minute into an outage for customers placing orders. That chain reaction is called a **cascading failure**, and it's the classic way systems of many services fall over.

And separately, there's the hole lesson 25 left open: anything on the internal network can call `GetContact` and read any customer's email and phone number.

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

## Step 2: deadlines everywhere, and passed on
<!-- bite: e2e4e2aa-c05c-4411-a6ee-9df42f78b8cc -->

Lesson 22 put a deadline on every gRPC call with `context.WithTimeout`, and lesson 25's `GRPCCustomers` already gives `GetContact` 500 ms. How long should it be? Look at how long the call takes when things are healthy (lesson 27's metrics will tell you exactly), and set the deadline at a few times the slow end of normal. `GetContact` normally takes 5 ms, and on a bad day 50 ms; 300 ms gives plenty of room, and turns a 4-second disaster into a quick, clear failure:

```go
ctx, cancel := context.WithTimeout(ctx, 300*time.Millisecond)
defer cancel()
```

**Passing the remaining time on is where Go shines.** In most languages you have to do it by hand: work out how much time is left and give the next call no more. In Go, it happens by itself, for three reasons that fit together:

1. **`context.WithTimeout` can only shorten a deadline, never lengthen it.** If the parent context has 50 ms left, `WithTimeout(ctx, 300*time.Millisecond)` gives a context with 50 ms, not 300.
2. **gRPC sends the deadline with the call.** The server's handler gets a `ctx` whose deadline is the caller's (lesson 22 tested this: a 100 ms deadline stopped a 1-second handler in 0.10 s).
3. **Every call we make inside a handler uses that `ctx`.** Postgres queries, Redis calls, the next gRPC call: each inherits whatever time is left.

So if notifications gives the API 300 ms, and the API's `GetContact` handler had to call a third service after 250 ms of work, that call gets 50 ms, automatically. Nobody does work nobody's waiting for. **The only way to break it is to start a fresh context**, with `context.Background()` inside a handler, which throws the caller's deadline away. Don't, except on purpose, the way lesson 15 used `context.WithoutCancel` for a save that must finish.

The consumer adds one more layer: lesson 25 gave each event's handler 20 seconds in all, so even a handler making several calls can't hold a message past its ack wait.

## Step 3: retry carefully, or not at all
<!-- bite: 33d3d588-3c6d-46e5-9952-8acc281346b0 -->

Retries fix brief blips: a restart, a dropped connection. They also cause retry storms. So every retry needs four answers:

1. **Is the call safe to repeat?** `GetContact` and `GetDish` only read, so yes. A call that *does* something (charge a card, send a text) is only safe to retry if it's idempotent, with a key, like lesson 15.
2. **Is the error worth retrying?** Only temporary ones: `UNAVAILABLE` (lesson 22 kept that code for exactly this) and `RESOURCE_EXHAUSTED` ("I'm overloaded, back off"). Never `NOT_FOUND`, `INVALID_ARGUMENT` or `PERMISSION_DENIED`: they'll fail the same way every time. And not `DEADLINE_EXCEEDED`: the deadline has passed, so there's no time left to try again.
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

**Remember the retries we already have.** The notifications consumer NAKs a message whose handler failed, and JetStream gives it back later, with growing delays (lesson 25). That's a slow outer retry, seconds to minutes apart. So the inner retry only needs to cover a blip of a few hundred milliseconds; anything longer is the stream's job. Two layers, each doing the job it's good at.

(gRPC can also retry by itself, set per method in a "service config" given to the client with `grpc.WithDefaultServiceConfig`. It's a fine alternative. Writing it out shows what it does, and lets the breaker in step 4 see each whole attempt.)

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]].

## About this lesson
<!-- bite: d8cfcc7e-2901-46b0-99e4-ea796f4d83ae -->

Part 1 of 3 of the old lesson *Calling Other Services Safely*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3: Who's Calling?]] until it is brought to the standard.
