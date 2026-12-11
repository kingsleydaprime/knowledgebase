---
id: bd69f3be-3b1a-4852-a854-92a53ac59423
---

# Calling Other Services Safely 2: Circuit Breakers and Fallbacks

**This lesson carries on from [[backend/frameworks/net-http/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]].**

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
6. **`OnStateChange`** logs every change. "Breaker `customers` went from closed to open" is one of the most useful lines your logs will ever hold; lesson 27 turns it into a metric and an alert.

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

The `mu` mutex is there because the cache is shared by every message the service handles, and lesson 2 taught us that shared data needs a lock. Run the tests with `-race` and the race detector will check you didn't miss one.

The **customers client** is the same, without the fallback and without the cache: on failure it returns the error, and the message waits in the stream.

**Bulkheads.** lesson 25's `Consume` callback runs **one message at a time** for each copy of the service: the library calls our function and waits for it before handing over the next. So each copy has at most one handler, and so at most one or two calls to the API, in flight. That's a bulkhead already, and a tight one. If a service ever calls another in parallel (a handler that loads ten dishes at once), give it a limit of its own: a buffered channel used as a semaphore, like lesson 18's photo slot.

**Next:** [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3: Who's Calling?]].

## About this lesson
<!-- bite: 1588f2e9-b47a-4a34-8ff5-5f259ebd962f -->

Part 2 of 3 of the old lesson *Calling Other Services Safely*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3: Who's Calling?]] until it is brought to the standard.
