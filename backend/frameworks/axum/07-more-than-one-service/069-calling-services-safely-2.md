---
id: 4a931ea5-cc8a-4de3-a64a-79aed612a46d
---

# Calling Other Services Safely 2: Circuit Breakers and Fallbacks

**This lesson carries on from [[backend/frameworks/axum/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]].**

## Step 4: the circuit breaker
<!-- bite: 93e38aec-48e1-4ccd-a7c7-6860a5a1151d -->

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

The Go version of this lesson used a library, gobreaker. Rust has breaker crates too, but the logic is small enough to own, and writing it shows the one subtle part. The rest of `resilience.rs`:

```rust
/// A circuit breaker: after `trip_after` unwell failures in a row it opens, and every call fails at once,
/// without touching the network. After `open_for`, one trial call goes through; if it works, it closes.
pub struct Breaker {
    name: &'static str,
    trip_after: u32,
    open_for: Duration,
    state: Mutex<State>,
}

#[derive(Clone, Copy, Debug, PartialEq)]
enum State {
    Closed { failures: u32 },
    Open { until: Instant },
    /// One trial call is out; everyone else waits for its answer.
    HalfOpen,
}

#[derive(Debug, PartialEq, thiserror::Error)]
pub enum Refused<E> {
    #[error("the breaker is open: not calling")]
    Open,
    #[error(transparent)]
    Failed(E),
}

impl Breaker {
    pub fn new(name: &'static str, trip_after: u32, open_for: Duration) -> Self {
        Breaker { name, trip_after, open_for, state: Mutex::new(State::Closed { failures: 0 }) }
    }

    /// Runs `call`, unless the breaker is open. `unwell` says which errors count against the other
    /// service: "no such customer" is a healthy answer, "unavailable" isn't.
    pub async fn call<T, E>(&self, unwell: impl Fn(&E) -> bool, call: impl Future<Output = Result<T, E>>) -> Result<T, Refused<E>> {
        self.before()?;
        // If this future is dropped half-way (our caller gave up), the guard still reports, so a
        // trial call can't leave the breaker half-open for ever.
        let mut guard = Report { breaker: self, outcome: None };
        let result = call.await;
        guard.outcome = Some(match &result {
            Err(e) if unwell(e) => Outcome::Unwell,
            _ => Outcome::Healthy,
        });
        drop(guard);
        result.map_err(Refused::Failed)
    }

    fn before<E>(&self) -> Result<(), Refused<E>> {
        let mut state = self.state.lock().unwrap();
        match *state {
            State::Closed { .. } => Ok(()),
            State::Open { until } if Instant::now() >= until => {
                self.change(&mut state, State::HalfOpen); // this call is the trial
                Ok(())
            }
            State::Open { .. } | State::HalfOpen => Err(Refused::Open),
        }
    }

    fn after(&self, outcome: Option<Outcome>) {
        let mut state = self.state.lock().unwrap();
        let next = match (*state, outcome) {
            (_, Some(Outcome::Healthy)) => State::Closed { failures: 0 },
            (State::Closed { failures }, Some(Outcome::Unwell)) if failures + 1 < self.trip_after => State::Closed { failures: failures + 1 },
            (_, Some(Outcome::Unwell)) => State::Open { until: Instant::now() + self.open_for },
            // Cancelled: it says nothing about the other service. A trial is simply allowed again.
            (State::HalfOpen, None) => State::Open { until: Instant::now() },
            (current, None) => current,
        };
        self.change(&mut state, next);
    }

    fn change(&self, state: &mut State, to: State) {
        let (from, to_name) = (name(*state), name(to));
        if from != to_name {
            tracing::warn!(breaker = self.name, from, to = to_name, "circuit breaker changed");
        }
        *state = to;
    }

    pub fn is_open(&self) -> bool {
        matches!(*self.state.lock().unwrap(), State::Open { .. })
    }
}

fn name(state: State) -> &'static str {
    match state {
        State::Closed { .. } => "closed",
        State::Open { .. } => "open",
        State::HalfOpen => "half-open",
    }
}

#[derive(Clone, Copy)]
enum Outcome {
    Healthy,
    Unwell,
}

/// Tells the breaker how a call went, when it's dropped: finished, or abandoned half-way.
struct Report<'a> {
    breaker: &'a Breaker,
    outcome: Option<Outcome>,
}

impl Drop for Report<'_> {
    fn drop(&mut self) {
        self.breaker.after(self.outcome);
    }
}
```

1. **`State` is an enum**, so the breaker is always exactly one of the three, and `Open` carries the moment it may try again. The whole state sits behind one `Mutex`, held only for a moment at the start and end of a call, never across the `.await`.
2. **`before` decides**: closed lets the call through; open refuses it, unless its time is up, in which case *this* call becomes the trial (half-open); half-open refuses everyone but the trial.
3. **`unwell` decides what counts.** A `NOT_FOUND` means the API is working fine and answered "no such customer". Counting it as a failure would let five deleted customers in a row shut off all notifications. So only errors that mean "unwell" count; anything else resets the count, like a success.
4. **Five unwell failures in a row** open it. One success in between resets the count, so a service that's merely a bit flaky stays usable.
5. **Every change is logged.** "Breaker `api-customers` went from closed to open" is one of the most useful lines your logs will ever hold; lesson 37 turns it into a metric and an alert.

**The subtle part: a call that never finishes.** A Rust future can be dropped half-way: the reader's 20-second timeout, or the service shutting down, simply stops polling it. If that happens to the *trial* call, nobody ever reports back, and a breaker that waits for the trial's answer is half-open for ever, refusing every call. That's why the report is a **`Drop` guard**, the trick lesson 19's cache lines used. `Report` is made before the call and dropped after it, or when the whole future is dropped, whichever comes first. If it's dropped with no outcome, the call was abandoned: it says nothing about the API's health, so the breaker just allows another trial.

### What counts as unwell, and a surprise

```rust
/// Says the API is struggling, not that it answered "no".
pub fn unwell(status: &Status) -> bool {
    matches!(status.code(), Code::Unavailable | Code::DeadlineExceeded | Code::Internal | Code::ResourceExhausted | Code::Unknown | Code::Cancelled)
}
```

Look at `Code::Cancelled` in that list. You'd expect a timed-out call to fail with `DEADLINE_EXCEEDED`. tonic, the client, ends a call whose own timeout ran out with **`CANCELLED`, "Timeout expired"** (lesson 22 noticed the same thing). Without `Cancelled` in the list, a paused API would make every call time out, none of them would count, and the breaker would never open. The live run in step 6 shows exactly those messages.

### Putting it together

```rust
#[async_trait]
impl Customers for GrpcApi {
    async fn contact(&self, customer_id: i64) -> Result<Contact, Failure> {
        let deadline = Instant::now() + DEADLINE;
        // The breaker outside, the retries inside: one call to the breaker is one whole attempt.
        let answer = self
            .customers_breaker
            .call(
                unwell,
                retry(deadline, 2, Duration::from_millis(50), temporary, || {
                    let mut client = self.customers.clone();
                    async move {
                        let mut request = Request::new(GetContactRequest { customer_id });
                        request.set_timeout(left(deadline));
                        client.get_contact(request).await
                    }
                }),
            )
            .await;
        match answer {
            Ok(answer) => {
                let c = answer.into_inner();
                Ok(Contact { first_name: c.first_name, email: c.email, phone: c.phone })
            }
            // They deleted their account: they'll never come back, so don't try again.
            Err(Refused::Failed(status)) if status.code() == Code::NotFound => Err(Failure::Skip(format!("customer {customer_id} is gone"))),
            // No fallback for an address: the event waits in the stream, and comes back in a few seconds.
            Err(refused) => Err(retry_later(refused)),
        }
    }
}
```

The order matters: **the deadline outside everything, the breaker outside the retries.** One call through the breaker is a whole attempt, retries and all. If the retries were outside the breaker, one message could count as three failures and trip it three times as fast. And the deadline covers the whole thing: 300 ms in total, not 300 ms per try.

**One breaker per service you call, shared by every call to it.** `GrpcApi::new` makes `api-customers` and `api-menu` once, in `Arc`s, and every clone shares them. A breaker made per call would remember nothing.

## Step 5: fallbacks
<!-- bite: c5e03655-68e5-48f6-ab98-04516016cef2 -->

When a call fails after its deadline, retries and the breaker, what then? It depends on what the data is for:

1. **The dish name** in "Thank you, Ada! 2 × Jollof rice, ₦3,000." Nice to have. If `GetDish` fails, say "2 plates, ₦3,000.00". A slightly plainer receipt now is better than a perfect one in ten minutes.
2. **The customer's email or phone number.** Essential: we can't send without it. No fallback: return the error, the reader naks, and the stream tries again in a few seconds.
3. **Keep what changes rarely.** Dish names change a few times a year. Keep them in notifications' memory for 10 minutes, and most messages won't call `GetDish` at all. Contact details change more and are personal, so don't keep them longer than one message needs.

The menu side, with all of it:

```rust
#[async_trait]
impl Menu for GrpcApi {
    async fn dish_name(&self, dish_id: i64) -> String {
        if let Some((name, until)) = self.names.lock().unwrap().get(&dish_id)
            && Instant::now() < *until
        {
            return name.clone();
        }
        let deadline = Instant::now() + DEADLINE;
        let answer = self
            .menu_breaker
            .call(
                unwell,
                retry(deadline, 2, Duration::from_millis(50), temporary, || {
                    let mut client = self.menu.clone();
                    async move {
                        let mut request = Request::new(GetDishRequest { id: dish_id });
                        request.set_timeout(left(deadline));
                        client.get_dish(request).await
                    }
                }),
            )
            .await;
        match answer {
            Ok(answer) => {
                let name = answer.into_inner().dish.map(|d| d.name).unwrap_or_default();
                self.names.lock().unwrap().insert(dish_id, (name.clone(), Instant::now() + NAMES_FOR));
                name
            }
            // The fallback: a plainer message, sent now, beats a perfect one in ten minutes.
            Err(refused) => {
                tracing::warn!(dish_id, cause = %refused, "no dish name; the message goes without it");
                String::new()
            }
        }
    }
}
```

`dish_name` now returns a plain `String`, never an error: an empty name *is* the fallback, and the handler words the receipt without it ("2 plates"). Its trait says so in its comment, so nobody "fixes" it later by making it fail.

**Bulkheads.** The reader handles **one event at a time** for each copy of the service, so each copy has at most one or two calls to the API in flight. That's a bulkhead already, and a tight one: however slow the API gets, notifications can't pile hundreds of calls onto it. If a service ever calls another in parallel (a handler that loads ten dishes at once), give it a limit of its own: a `tokio::sync::Semaphore`, like lesson 18's photo jobs' concurrency of one.

## Step 6: testing, and trying it
<!-- bite: 6301deeb-5423-4c2f-8054-c68a8221cd0d -->

The breaker and the retries have unit tests in `resilience.rs`, with pretend calls that count how often they ran:

```rust
    #[tokio::test]
    async fn opens_after_five_unwell_failures_and_tries_again_later() {
        let breaker = Breaker::new("test", 5, Duration::from_millis(50));
        let calls = AtomicU32::new(0);
        let unwell = |e: &Answer| *e == Answer::Down;
        let down = || async {
            calls.fetch_add(1, Ordering::SeqCst);
            Err::<(), _>(Answer::Down)
        };
        for _ in 0..5 {
            assert_eq!(breaker.call(unwell, down()).await, Err(Refused::Failed(Answer::Down)));
        }
        assert_eq!(breaker.call(unwell, down()).await, Err(Refused::Open));
        assert_eq!(calls.load(Ordering::SeqCst), 5, "the sixth call never reached the service");

        tokio::time::sleep(Duration::from_millis(60)).await;
        assert_eq!(breaker.call(unwell, async { Ok::<_, Answer>("back") }).await, Ok("back"), "the trial call");
        assert!(!breaker.is_open());
    }
```

The others check: two `Down`s then success makes 3 calls and succeeds; a `NoSuchThing` makes exactly 1; with 60 ms left and a 50–100 ms wait coming, it gives up at once; seven "no such thing" answers leave a breaker closed; and an abandoned trial (its caller gives up after 5 ms) leaves the breaker ready for the next call, not stuck.

And by hand, the way it matters. Notifications is stopped while six orders are paid; then the API's process is **paused** (`kill -STOP`, so it's there but answers nothing, like a server that's stuck) and notifications starts. Its log:

```text
06:11:05.890 WARN contracts::stream: event failed; will try again … why=code: 'The operation was cancelled', message: "Timeout expired"
06:11:06.197 WARN contracts::stream: event failed; will try again … why=code: 'The operation was cancelled', message: "Timeout expired"
06:11:06.502 WARN contracts::stream: event failed; will try again … why=code: 'The operation was cancelled', message: "Timeout expired"
06:11:06.805 WARN contracts::stream: event failed; will try again … why=code: 'The operation was cancelled', message: "Timeout expired"
06:11:07.111 WARN notifications::resilience: circuit breaker changed breaker="api-customers" from="closed" to="open"
06:11:07.113 WARN contracts::stream: event failed; will try again … why=the breaker is open: not calling attempt=1
06:11:07.114 WARN contracts::stream: event failed; will try again … why=the breaker is open: not calling attempt=2
```

Five calls, 300 ms apart, each giving up at its deadline (tonic's `Cancelled`, "Timeout expired"). Then the breaker opens, and the next calls fail in a millisecond without touching the API. Each event goes back to the stream with its growing delay. Then the API carries on (`kill -CONT`):

```text
06:11:22.129 WARN notifications::resilience: circuit breaker changed breaker="api-customers" from="open" to="half-open"
06:11:22.201 WARN notifications::resilience: circuit breaker changed breaker="api-customers" from="half-open" to="closed"
06:11:22.211 INFO notifications::providers: email (not really sent) to="tola@example.com" subject="Mama Put receipt for order 25" …
06:11:22.228 INFO notifications::providers: email (not really sent) to="tola@example.com" subject="Mama Put receipt for order 26" …
```

Fifteen seconds after opening, one trial call; it worked, so the breaker closed, and the receipts went out. Counting them in the log afterwards: orders 21 to 26, **one receipt each**.

## The Rust in this part
<!-- bite: 2da3fde4-070f-4125-b00b-1779981c19cd -->

1. **`Instant` and `saturating_duration_since`**: a moment on the computer's own clock, and the time until it, or zero once it's passed.
2. **A generic async function taking a closure that makes futures**, `F: FnMut() -> Fut, Fut: Future<Output = Result<T, E>>`: call it again for each try, because a future can only be awaited once.
3. **`impl Fn(&E) -> bool` as a parameter**: any function or closure that answers a question about an error.
4. **`Duration::mul_f64`** and `rand::random::<f64>()`: a duration times a random number between 0 and 1, for jitter.
5. **An enum with data for a state machine**, `State::Open { until }`, and `match` on a tuple, `(*state, outcome)`, to decide the next state in one place.
6. **A `Drop` guard**: `Report` runs its `drop` when the call finishes *or* when the future is dropped half-way, so the breaker always hears back.
7. **`std::sync::Mutex` in async code**: fine when it's held for a moment and never across an `.await`.
8. **`Arc<Breaker>` in a `Clone` struct**: every clone of `GrpcApi` shares the same two breakers and the same name cache.
9. **`#[derive(thiserror::Error)]` on a generic enum**, `Refused<E>`, with `#[error(transparent)]` for the inner error.

## Your project so far
<!-- bite: d3af4b24-2021-4e05-b84b-4ee7855a353a -->

```text
mama-put/notifications/
├── Cargo.toml              ← rand
└── src/
    ├── resilience.rs       ← NEW: retry (deadline, jitter), Breaker (closed, open, half-open; a Drop guard), tests
    ├── api.rs              ← 300 ms per call in all, retries, a breaker per service, dish names kept 10 minutes
    └── handlers.rs         ← dish_name can't fail: an empty name is the fallback
```

## Common mistakes
<!-- bite: b9f8a2ad-0f3c-48c4-9bbe-75696fbce89d -->

1. **No deadline.** One slow service holds every caller for as long as it likes.
2. **A fresh deadline for every retry.** Three tries of 300 ms is 900 ms. Carry one deadline through.
3. **Retrying everything.** `NOT_FOUND` fails the same way every time; a timeout has no time left. Retry only what's temporary.
4. **Retries without jitter**, or without a limit. Every caller hammers the service at the same moments.
5. **Retries outside the breaker.** One message counts as several failures.
6. **A breaker that counts "no" as a failure.** A run of deleted customers shuts off every message.
7. **A breaker whose trial can be abandoned with no report.** It stays half-open for ever. Report from a `Drop` guard.
8. **Assuming a timeout is `DEADLINE_EXCEEDED`.** tonic's client says `CANCELLED`. Check what your library really sends.
9. **A new breaker per call.** It remembers nothing. One per service you call, shared.

## Check your understanding
<!-- bite: 516474dc-e8d0-4189-b356-0cb78f89e358 -->

1. Why is a slow service often worse than one that's down?
2. In Go, a deadline travels by itself. What do we do instead in Rust, and why one `Instant` for the whole call?
3. Which gRPC errors does `temporary` retry, and why not `NOT_FOUND`, or a timeout?
4. Why is the breaker outside the retries, and the deadline outside both?
5. A trial call is under way when the reader's 20-second timeout drops the whole handler. What happens to the breaker, and why?
6. Why does `unwell` include `Code::Cancelled`?

<details>
<summary>Answers, after your attempt</summary>

1. A service that's down fails at once and callers move on. A slow one holds every caller for as long as it's allowed, so waiting calls, and everything they hold, pile up.
2. Nothing carries the deadline for us, so we make one `Instant` when the call starts and give each try the time left (`left(deadline)`) as its own timeout. A fresh 300 ms per try would let three tries take 900 ms.
3. `UNAVAILABLE` and `RESOURCE_EXHAUSTED`: the service may answer next time. `NOT_FOUND` will be the same answer next time; a timeout means the deadline has passed, so there's no time left to retry.
4. So one call through the breaker is one whole attempt, retries included, and one failing message counts once. The deadline outside both means the whole thing, retries included, has 300 ms in all.
5. The future is dropped, so `Report` is dropped with no outcome. `after` sees a half-open breaker with no outcome and sets it open with "try again now", so the next call becomes a new trial instead of the breaker being stuck half-open.
6. Because tonic ends a call whose own timeout ran out with `CANCELLED`, "Timeout expired", not `DEADLINE_EXCEEDED`. Without it, timeouts wouldn't count, and a stuck API would never open the breaker.

</details>

## Practice
<!-- bite: e7d51d94-064f-42aa-b17b-a5a3095302f0 -->

1. Pause the API with `kill -STOP` while notifications is running, and watch the breaker's log lines. Then try it with `unwell` not counting `Cancelled`, and see the difference.
2. Make the breaker's settings (5 failures, 15 seconds) come from notifications' `.env`, with those as defaults.
3. Add a breaker to lesson 17's Paystack client, counting 5xx answers and timeouts but not 4xx. When it's open, `start_checkout` should answer 502 at once. Is there a fallback for taking money? (No: fail fast and say so.)

**Done when** the five `resilience` tests pass, a paused API opens the breaker within a few seconds and it closes again once the API carries on, and every paid order still gets exactly one receipt.

## Before moving on
<!-- bite: 102ddde4-4bea-40a9-9f7c-69cf288ae7de -->

Notifications now calls the API like a good neighbour: it never waits long, retries only blips, backs off when the API is unwell, and sends a plainer message rather than none. But the API still answers anyone who can reach port 50051, and `GetContact` hands out customers' phone numbers. Part 2 makes every call prove which service it comes from, and what it's allowed to ask.

## Related
<!-- bite: 7e42e5f9-0f41-4f8e-94cd-d668aef223b4 -->

- [[backend/frameworks/axum/07-more-than-one-service/070-calling-services-safely-3|Next: Calling Services Safely 2: Who's Calling?]]
- [[backend/frameworks/net-http/07-more-than-one-service/066-calling-services-safely-1|The same topic in net/http]] — gobreaker, and a deadline that travels in `context.Context`
- [[backend/frameworks/axum/06-other-ways-to-talk/053-grpc-1|gRPC]] — deadlines sent with the call, and tonic's `Cancelled`
- [[backend/frameworks/axum/05-what-real-products-need/043-caching-1|Caching]] — the `Drop` guard trick, first time round

## About this lesson
<!-- bite: 14a9af15-06c5-42b7-ae0d-664617ca138b -->

**Level:** Advanced. Part 1 of 2 on calling services safely, in the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.88 or later (built and checked with 1.96) and tonic 0.14. Covers why slow is worse than down, deadlines carried by hand as one `Instant` through every try, retries only for temporary errors with a small limit, growing waits and jitter, never sleeping past the deadline, a circuit breaker written as an enum state machine with a `Drop` guard for abandoned trials, which errors count as unwell (including tonic's `Cancelled` for client timeouts), the order of deadline, breaker and retries, fallbacks and kept copies, bulkheads, and testing it all, including a paused API, by hand.

Split from the old lesson *Calling Services Safely 1: Deadlines, Retries and the Breaker* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/axum/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]].
