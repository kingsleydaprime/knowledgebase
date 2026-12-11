---
id: bd69f3be-3b1a-4852-a854-92a53ac59423
---

# Calling Other Services Safely 2: Circuit Breakers and Fallbacks

Retries fix blips. But when the API is properly down for minutes, every event still waits out its 300 ms deadline, fails twice more, and adds its load to the wreckage. What if the caller simply stopped calling for a while — and what should it do instead?

## Before you start
<!-- bite: 8c575021-e3ff-44a0-bf9a-1612ee8a4738 -->

You should have:

1. [[backend/frameworks/net-http/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]]' deadlines and `resilience.Retry`, with `GetContact` at 300 ms.
2. [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-2|gRPC 2]]' status codes — the breaker has to tell "unwell" from a healthy "no".

After this lesson you will be able to:

1. Wrap calls in a gobreaker circuit breaker that counts only failures that mean "unwell", opens after 5 in a row, and lets one trial call through after 15 seconds.
2. Order the layers correctly: deadline outside everything, breaker outside the retries.
3. Choose fallbacks per kind of data — a plainer message for the dish name, a hard error for contact details — and say why one message at a time is a bulkhead.

## What a circuit breaker is
<!-- bite: 25e33405-d626-4761-9838-217ca436dcbb -->

**A circuit breaker is a switch in the caller that stops calling a service for a while after too many failures, fails at once instead, and then tries again carefully with one trial call.** Closed, calls go through. Five unwell failures in a row and it opens: every call fails immediately with `ErrOpen`, without touching the network. After a cool-down it goes half-open and lets exactly one trial call through; if that works, closed again; if not, open for another spell. Mama's version: after the tomato seller fails twice, don't send the boy a third time at 12:30 — use tinned tomatoes, and try the seller again later.

This is part 2 of 3. Install the breaker:

```bash
go get github.com/sony/gobreaker/v2@latest
```

**gobreaker** is a small, widely used circuit breaker. Version 2 is generic: a breaker for calls that return a `*menuv1.GetDishResponse` is a `*gobreaker.CircuitBreaker[*menuv1.GetDishResponse]`, so results come back typed.

## Step 4: the circuit breaker
<!-- bite: 4fe87d3d-139c-4927-bcf4-bba035afbd93 -->

Retries help with blips. When the API is properly down or struggling for minutes, every call still waits for its deadline and fails, and every one of them adds load. Better to notice, and **stop calling for a while**.

A circuit breaker has three states:

```text
            5 unwell failures in a row
  CLOSED ─────────────────────────────────► OPEN
 (normal:                                  (every call fails at once,
  calls go through)                         without touching the network)
     ▲                                           │
     │ the trial call worked                     │ after 15 seconds
     │                                           ▼
     └──────────────────────────────────── HALF-OPEN
                  the trial call failed:   (one trial call goes through)
                  back to OPEN
```

`internal/resilience/breaker.go`:

```go
package resilience

import (
	"context"
	"errors"
	"log/slog"
	"time"

	"github.com/sony/gobreaker/v2"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
)

// ErrOpen is returned at once, without calling, while a breaker is open.
var ErrOpen = gobreaker.ErrOpenState

// NewBreaker opens after 5 failures in a row that say the other service is unwell,
// stays open 15 s, then lets one trial call through.
func NewBreaker[T any](name string, log *slog.Logger) *gobreaker.CircuitBreaker[T] {
	return gobreaker.NewCircuitBreaker[T](gobreaker.Settings{
		Name:        name,
		MaxRequests: 1,                // one trial call when half-open
		Interval:    10 * time.Second, // while closed, forget old failures every 10 s
		Timeout:     15 * time.Second, // how long to stay open
		ReadyToTrip: func(c gobreaker.Counts) bool { return c.ConsecutiveFailures >= 5 },
		IsSuccessful: func(err error) bool {
			return err == nil || !Unwell(err) // "no such customer" is a healthy answer
		},
		IsExcluded: func(err error) bool {
			return errors.Is(err, context.Canceled) // our own caller gave up: says nothing about them
		},
		OnStateChange: func(name string, from, to gobreaker.State) {
			log.Warn("circuit breaker changed", "breaker", name, "from", from.String(), "to", to.String())
		},
	})
}

// Unwell says whether an error means the other service is struggling, not that it answered "no".
func Unwell(err error) bool {
	switch status.Code(err) {
	case codes.Unavailable, codes.DeadlineExceeded, codes.Internal, codes.ResourceExhausted, codes.Unknown:
		return true
	}
	return false
}
```

The settings that matter:

1. **`ReadyToTrip`**: open after 5 failures **in a row**. One success in between resets the count, so a service that's merely a bit flaky stays usable.
2. **`Timeout: 15s`**: how long to stay open. For 15 seconds the API gets a rest, and notifications stops wasting its own time on calls that will fail.
3. **`MaxRequests: 1`**: when half-open, exactly one trial call goes through; others fail at once until it answers.
4. **`IsSuccessful`**: which errors count against the API. A `NOT_FOUND` means the API is working fine and answered "no such customer". Counting it as a failure would let five deleted customers in a row shut off all notifications. So only errors that mean "unwell" count.
5. **`IsExcluded`**: a call *we* cancelled (notifications shutting down) says nothing about the API's health, so it isn't counted at all.
6. **`OnStateChange`** logs every change. "Breaker `customers` went from closed to open" is one of the most useful lines your logs will ever hold; [[backend/frameworks/net-http/08-production/076-observability-2|Observability 2]] turns it into a metric and an alert.

From the test, a server answering `UNAVAILABLE` every time:

```text
breaker call 1: Unavailable (server calls 1) open=false
breaker call 2: Unavailable (server calls 2) open=false
breaker call 3: Unavailable (server calls 3) open=false
breaker call 4: Unavailable (server calls 4) open=false
breaker call 5: Unavailable (server calls 5) open=false
breaker call 6: Unknown (server calls 5) open=true
breaker call 7: Unknown (server calls 5) open=true
```

Calls 6 and 7 never reached the server: the server's counter stayed at 5. And seven `NOT_FOUND` answers in a row left a second breaker closed, with every call going through.

## Seeing the breaker over time
<!-- bite: d209320d-8f9f-4213-8e7e-309ee44464a8 -->

![gobreaker over a minute: 5 unwell failures in a row open it at 5 s; calls at 8 s and 19 s fail at once with ErrOpen, never reaching the API; after 15 s one trial call goes through at 21 s, fails, and it opens again; the trial at 36 s works and it closes; a NOT_FOUND (a healthy "no") never counts](../../../images/nh-breaker-timeline.svg)

**One breaker per service you call, shared by every call to it.** Make it once in `run`, beside the gRPC connection, and pass it to the client. A breaker made per call remembers nothing.

## Step 5: fallbacks, and putting it together
<!-- bite: 0ec174b3-4357-4363-8dbd-126a1dddc08d -->

When a call fails after its deadline, retries and the breaker, what then? It depends on what the data is for:

1. **The dish name** in "Thank you, Ada! 2 × Jollof rice, ₦3,000." Nice to have. If `GetDish` fails, say "2 plates, ₦3,000". A slightly plainer receipt now is better than a perfect one in ten minutes.
2. **The customer's email or phone number.** Essential: we can't send without it. No fallback: return the error, the consumer NAKs, and the stream retries in a few seconds.
3. **Cache what changes rarely.** Dish names change a few times a year. Keep them in notifications' memory for 10 minutes, and most messages won't call `GetDish` at all. Contact details change more and are personal, so don't keep them longer than one message needs.

The menu client in notifications, with all of it:

```go
type GRPCMenu struct {
	Client  menuv1.MenuServiceClient
	Breaker *gobreaker.CircuitBreaker[*menuv1.GetDishResponse]

	mu    sync.Mutex
	names map[int64]cachedName
}

type cachedName struct {
	name    string
	expires time.Time
}

// DishName gives the dish's name, or "" if it can't be had quickly. Callers word the message without it.
func (m *GRPCMenu) DishName(ctx context.Context, id int64) string {
	m.mu.Lock()
	if c, ok := m.names[id]; ok && time.Now().Before(c.expires) {
		m.mu.Unlock()
		return c.name
	}
	m.mu.Unlock()

	ctx, cancel := context.WithTimeout(ctx, 300*time.Millisecond)
	defer cancel()
	res, err := m.Breaker.Execute(func() (*menuv1.GetDishResponse, error) {
		return resilience.Retry(ctx, 2, 50*time.Millisecond, resilience.Temporary,
			func(ctx context.Context) (*menuv1.GetDishResponse, error) {
				return m.Client.GetDish(ctx, &menuv1.GetDishRequest{Id: id})
			})
	})
	if err != nil {
		return "" // the fallback: a plainer message, sent now
	}

	m.mu.Lock()
	if m.names == nil {
		m.names = map[int64]cachedName{}
	}
	m.names[id] = cachedName{name: res.GetDish().GetName(), expires: time.Now().Add(10 * time.Minute)}
	m.mu.Unlock()
	return res.GetDish().GetName()
}
```

The order matters: **the deadline outside everything, the breaker outside the retries.** One "call" to the breaker is a whole attempt, retries and all. If the retries were outside the breaker, a single message could count as three failures and trip it three times as fast. And the deadline covers the whole thing, retries included: 300 ms in total, not 300 ms each.

## Seeing the layers of one call
<!-- bite: 72cf6ef5-7d19-43d8-ae95-52810e16b499 -->

![One GetDish call from the outside in: a 10 minute name cache, then the breaker, then up to 3 attempts inside it, each under one 300 ms deadline for the whole call; retries inside the breaker count as one failure, outside they would count as three; all failed: the receipt is worded without the dish name](../../../images/nh-call-layers.svg)

The `mu` mutex is there because the cache is shared by every message the service handles, and [[backend/frameworks/net-http/02-the-core-backend/003-routing|Routing]] taught us that shared data needs a lock. Run the tests with `-race` and the race detector will check you didn't miss one.

The **customers client** is the same, without the fallback and without the cache: on failure it returns the error, and the message waits in the stream.

**Bulkheads.** [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' `Consume` callback runs **one message at a time** for each copy of the service: the library calls our function and waits for it before handing over the next. So each copy has at most one handler, and so at most one or two calls to the API, in flight. That's a bulkhead already, and a tight one. If a service ever calls another in parallel (a handler that loads ten dishes at once), give it a limit of its own: a buffered channel used as a semaphore, like [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]]' photo slot.

## The Go in this lesson
<!-- bite: 6edd3223-d2a0-47e0-a0f9-2ce0f72dcff1 -->

1. **`gobreaker.NewCircuitBreaker[T](settings)`** and **`cb.Execute(func() (T, error))`**: a generic breaker; `Execute` runs the call or fails at once with `ErrOpenState`.
2. **Functions in a settings struct**: `ReadyToTrip`, `IsSuccessful`, `IsExcluded` and `OnStateChange` let you decide the breaker's rules with plain functions — ours count only "unwell" errors and ignore our own cancellations.
3. **`sync.Mutex` around a shared cache**: the dish-name cache is touched by every message the service handles, and step 5's code locks it. Run the tests with `-race` and the race detector checks you didn't miss one.
4. **`sync` + a buffered channel as a semaphore**: if a handler ever calls another service in parallel, this is the bulkhead limiter — the same shape as the photo slot in [[backend/frameworks/net-http/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]].

## Your project so far
<!-- bite: 87e9252c-e286-4e17-b1fc-f9b8b9ea2e5e -->

```text
mama-put/
├── go.mod                         ← github.com/sony/gobreaker/v2
└── internal/
    ├── resilience/
    │   ├── retry.go               ← (part 1)
    │   └── breaker.go             ← NEW: NewBreaker[T] — 5 unwell failures, 15 s open,
    │                                one trial; Unwell; ErrOpen
    └── notifications/
        ├── menu.go                ← NEW: DishName — cache, deadline, breaker, retries, "" fallback
        └── customers.go           ← deadline, breaker, retries; no fallback, errors return
```

## Common mistakes
<!-- bite: 9893f1c4-ead3-4bb6-b041-fcf7015558b2 -->

1. **A breaker that counts "no" as "unwell".** A run of deleted customers switches off all notifications.
2. **Retries outside the breaker.** One message counts as three failures, and the breaker trips three times as fast.
3. **A breaker per call.** It never remembers anything. One per service called, shared, made once in `run`.
4. **A fallback for essential data.** The dish name can be dropped; the email address cannot. Fallbacks are per kind of data, not per call.
5. **No trial discipline.** Half-open with `MaxRequests: 1`: one trial, not a flood through a barely-open door.

## Check your understanding
<!-- bite: 7a72e89e-0956-47f1-8c77-84c7c2e99763 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4abd0624-26cd-4150-99a3-4fb59889f0c3" -->
   Five customers in a row were deleted, and `GetContact` answered `NOT_FOUND` five times. Is the breaker open?

   - [ ] Yes: five failures in a row always opens it
   - [x] No: `NOT_FOUND` is a healthy answer, and `IsSuccessful` doesn't count it
   - [ ] Yes, but only for the next call
   - [ ] Half-open

   <details><summary>Answer</summary>

   No. `IsSuccessful` treats `NOT_FOUND` as a healthy answer, because the API answered correctly ("no such customer"). If "no" counted as a failure, a few deleted customers in a row would open the breaker and stop every notification for 15 seconds while the API was perfectly well.

   </details>

2. <!-- q: open id="6b0031bc-fcb6-4b51-99bc-36f5a94cd49d" -->
   Why is the breaker wrapped around `Retry`, and not the other way round?

   <details><summary>Answer</summary>

   So one attempt, retries included, counts once. Retries inside the breaker try to rescue a blip; if the whole attempt still fails, that's one failure. With retries outside, each retry would be a separate failure, and one bad message would push the breaker three steps toward opening (3 attempts × …).

   </details>

3. <!-- q: exact id="84860c44-7bfa-4dd0-8a72-d88a24b08113" answer="15" accept="fifteen" -->
   The breaker opens. How long does it stay open before one trial call is allowed through, in seconds (the `Timeout` setting)?

   <details><summary>Answer</summary>

   15 seconds. During them the API gets a rest and notifications stops wasting its own time on calls that will fail; then half-open lets exactly one trial through (`MaxRequests: 1`).

   </details>

4. <!-- q: open id="e0404009-d56f-4926-af8c-34a9fc7d2c7b" -->
   [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' consumer handles one message at a time per copy. What does that have to do with bulkheads?

   <details><summary>Answer</summary>

   A bulkhead limits how many calls to a service can be in flight at once. Because the `Consume` callback handles one message at a time, each copy of notifications makes at most one or two calls to the API at any moment, so a slow API can never tie up more than that per copy. If a handler ever calls in parallel, it needs its own semaphore.

   </details>

5. <!-- q: mcq id="712aa815-bbfe-45c3-9345-b92d68c7386c" -->
   `GetDish` is failing unwell, the breaker eventually opens, and a receipt event arrives. What should happen to the receipt?

   - [ ] Wait for the breaker to close, however long that takes
   - [x] Send it now, worded without the dish's name ("2 plates, ₦3,000")
   - [ ] Fail the event so the stream retries it in a minute
   - [ ] Ask the customer for the dish's name

   <details><summary>Answer</summary>

   Send it plainer. The dish name is a nice-to-have: `DishName` returns `""` on any failure (deadline, retries, open breaker) and the caller words the message without it. A slightly plainer receipt now beats a perfect one in ten minutes. Contact details are the opposite case — essential, no fallback, the event waits.

   </details>

## Practice
<!-- bite: 3fd70971-4de4-4e63-9a40-91a31eb1751b -->

1. Write `breaker.go` and its tests: five `UNAVAILABLE`s open it and the sixth never reaches the fake (count stays at 5); seven `NOT_FOUND`s leave it closed. For half-open, build a test breaker with `Timeout: 50 * time.Millisecond`, wait 60 ms, and check one call goes through.
2. Build `GRPCMenu.DishName` (cache, deadline, breaker, retries, `""` fallback) and the customers client (same, no fallback), and test the receipt's plainer wording while the menu is unreachable.
3. Read the `OnStateChange` log line. Pause the API (`kill -STOP <pid>`) while events flow, and copy the breaker's closed → open → half-open → closed lines into your notes.

**Done when** five unwell failures open the breaker and the next call never reaches the server; seven `NOT_FOUND`s leave it closed; receipts still go out (plainer) while the menu is down; contact lookups still fail the event for a retry; and `make test` passes with `-race`.

## Before moving on
<!-- bite: bb88b0f6-e769-4df5-9f03-5c51b876cc43 -->

Calls to an unwell API now fail fast, the receipts that can go out do, and the ones that can't wait in the stream. One hole from part 1 of the split is still open, though — and it isn't about slowness: right now *anything* that can reach the API's gRPC port can ask for a customer's email and phone number. [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]] makes each service prove who it is.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3: Who's Calling?]].

## Related
<!-- bite: f044f2e7-d482-4eb6-84ad-4c5b624c15ee -->

- [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-3|Next: Calling Other Services Safely 3: Who's Calling?]]
- [[backend/frameworks/net-http/07-more-than-one-service/067-calling-services-safely-1|Previous: Calling Other Services Safely 1: Deadlines and Retries]]
- [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-2|gRPC 2]] — the status codes `Unwell` classifies

## About this lesson
<!-- bite: 1588f2e9-b47a-4a34-8ff5-5f259ebd962f -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, pictures, tagged quiz) without running the code again. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 68, part 2 of 3 on calling other services safely, in [[backend/frameworks/net-http/index|net/http]]. Covers a generic circuit breaker with gobreaker that counts only "unwell" errors and ignores cancellations, the order of deadline, breaker and retries, fallbacks and a small cache, and bulkheads.
- **History:** part 2 of the old lesson *Calling Other Services Safely*, split on 2026-12-10 without re-checking the content; brought to the standard on 2026-12-12.
