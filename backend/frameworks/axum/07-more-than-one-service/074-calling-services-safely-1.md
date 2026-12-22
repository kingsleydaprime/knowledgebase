---
id: 197a94f3-44b8-4e84-8a84-489d166b1999
---

# Calling Other Services Safely 1: Deadlines and Retries

**Calling another service safely means never waiting long, trying again only when it can help, and stopping calling a service that's unwell, so one slow service can't drag every service that calls it down with it.**

## Before you start
<!-- bite: f81880a3-bfac-4596-96d0-bcf5913b776e -->

You should have finished [[backend/frameworks/axum/07-more-than-one-service/071-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]: the notifications service reads events and asks the API for contact details over gRPC. This topic leans on [[backend/frameworks/axum/05-what-real-products-need/043-payments-and-webhooks-3|Payments and Webhooks 3]] (backoff with jitter for webhooks), [[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching 1]] (a lock that's cancel-safe because of `Drop`) and [[backend/frameworks/axum/06-other-ways-to-talk/060-grpc-2|gRPC 2]] (deadlines sent with a gRPC call).

This topic comes in three parts:

1. **Deadlines and retries** (this part): every call gets one deadline, carried through every try, and retries only blips.
2. **Circuit breakers and fallbacks**: stop calling a service that's unwell, and say something plainer instead of nothing.
3. **Who's calling?**: how the API knows the caller really is notifications, and what it may ask for.

After this part you will be able to:

1. Explain why a slow service is often worse than one that's down.
2. Give every call a deadline, and carry the time left through retries.
3. Retry only what's worth it: the right errors, few times, with growing waits and jitter.
4. Build a circuit breaker, and make it safe when a call is abandoned half-way.
5. Choose a fallback, or decide there isn't one.

## What calling safely is
<!-- bite: ad9ca28d-443f-4778-af78-78818c296d79 -->

Notifications asks the API for every receipt, with a 500 ms deadline — and when the API has a bad minute, every event waits, fails, comes back and waits again, piling load onto a service that's already struggling. How do we call without making it worse?

This is part 1 of 3. [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|Part 2]] builds the breaker and the fallbacks on top of this part's deadlines and retries. [[backend/frameworks/axum/07-more-than-one-service/076-calling-services-safely-3|Part 3]] proves who's calling.

## Where we stopped
<!-- bite: 105c8144-308e-4bc6-93bc-1da5da062c60 -->

`GrpcApi::contact` asks the API for Ada's contact details with a 500 ms deadline, and anything but `NotFound` makes the event come back later. That's a start. But think about the bad days. The API restarts during a deploy: one call fails that would have worked 50 ms later. The API is overloaded for a minute: every event waits its full deadline, fails, comes back, waits again, and every one of those calls adds load to a service that's already struggling. Notifications is making the API's bad minute worse.

## Think of it like this
<!-- bite: 2fe9b774-a7f4-406c-ba5b-26af6274ad53 -->

Bayo's brother runs to Mama's stall to ask Ada's phone number. The stall is shut: Mama's gone to the market.

A sensible boy doesn't stand at the shut stall all afternoon. He waits a moment (maybe she's just behind the counter), knocks once more, and if it's still shut, he stops running there every five minutes. He checks again in a quarter of an hour. Meanwhile he does what he can without the number.

Standing at the stall is a call with no deadline. Knocking once more is a retry. Not running back every five minutes is the circuit breaker. Doing what he can without the number is the fallback.

**Where the picture stops working.** The boy can see the stall is shut. Our service can't: a busy API and a dead one look the same from outside, a call that doesn't answer. All we can do is count how often calls fail, and decide from that.

## Terms used in this part
<!-- bite: 05e9a3c7-dba0-4314-acdc-b31184bc7c91 -->

1. **Deadline**: This is the moment after which nobody's waiting for the answer any more, so the work should stop.
2. **Retry**: This is trying a failed call again, in case the failure was brief.
3. **Jitter**: This is a random extra wait added to each retry, so callers that failed together don't all try again at the same instant.
4. **Retry storm**: This is retries piling onto a service that's already struggling, until it can't recover.
5. **Circuit breaker**: This is a switch in front of calls to one service. After enough failures it **opens**, and calls fail at once without being made; later it lets a trial call through to see if the service is back.
6. **Fallback**: This is what to do instead when a call can't succeed: a plainer answer, a kept copy, or failing clearly.

## Step 1: why waiting is the enemy
<!-- bite: 17b92d79-c8b7-4905-aaec-0c590a0b93a3 -->

Every call that's waiting holds something: a task, memory, a reader's place in the stream, a database connection, a person waiting for an answer. Waiting calls pile up faster than you'd think.

If a service gets 100 calls a second and each takes 5 ms, about **half a call** is in progress at any moment. If each takes 4 seconds, **400 calls** are in progress at once, each holding its resources. Same traffic, 800 times the resources, just from slowness.

That's why **slow is often worse than down**. A service that's down fails in a millisecond, and callers move on. A service that's slow holds every caller for as long as it's allowed to.

So the rules come down to: **don't wait long, don't wait for things that won't come, and don't make it worse.**

![The same traffic at two speeds: 100 calls a second taking 5 ms each means about half a call in progress at any moment, while the same 100 calls a second taking 4 s each means 400 calls in progress holding tasks and memory — 800 times the resources from slowness alone](../../../images/ax-inflight.svg)

## Step 2: deadlines, and carrying the time left
<!-- bite: 20fea78f-2b1c-4389-b9f3-fcf90cbadc28 -->

How long should a deadline be? Look at how long the call takes when things are healthy (Observability 3's metrics will tell you exactly), and set it at a few times the slow end of normal. `GetContact` normally takes 5 ms, and on a bad day 50 ms; **300 ms** gives plenty of room, and turns a 4-second disaster into a quick, clear failure.

[[backend/frameworks/axum/06-other-ways-to-talk/060-grpc-2|gRPC 2]] showed that tonic sends the deadline **with** the call, as a `grpc-timeout` header, so the API stops working on an answer nobody's waiting for. But here Rust differs from Go. In Go, a deadline travels in a `context.Context` through every call a handler makes, by itself. **In Rust, nothing carries it for you.** If notifications retries, each try needs the time *left*, not a fresh 300 ms; if the API's handler called a third service, it would have to read the `grpc-timeout` it was given and pass on what remained.

So we carry it by hand: one `Instant` for the whole call, and each try's own timeout worked out from it. From `notifications/src/api.rs`:

```rust
/// Each call, retries included, gets this long in all. `GetContact` takes about 5 ms; 300 ms is plenty.
const DEADLINE: Duration = Duration::from_millis(300);
```

```rust
/// The time left until `deadline`, for the next try's own `grpc-timeout`.
fn left(deadline: Instant) -> Duration {
    deadline.saturating_duration_since(Instant::now())
}
```

`saturating_duration_since` gives zero instead of panicking when the deadline has already passed. A call sent with a zero timeout fails at once, which is right: there's no time left.

The reader adds one more layer: part 3 of the microservice topic gave each event's handler 20 seconds in all, so even a handler making several calls can't hold a message past its ack wait.

## Step 3: retry carefully, or not at all
<!-- bite: e1f042e3-6677-43e5-983f-1153bb33ce53 -->

Retries fix brief blips: a restart, a dropped connection. They also cause retry storms. So every retry needs four answers:

1. **Is the call safe to repeat?** `GetContact` and `GetDish` only read, so yes. A call that *does* something (charge a card, send a text) is only safe to retry if it's idempotent, with a key, like [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-1|Idempotency 1]].
2. **Is the error worth retrying?** Only temporary ones: `UNAVAILABLE` ([[backend/frameworks/axum/06-other-ways-to-talk/060-grpc-2|gRPC 2]] kept that code for exactly this) and `RESOURCE_EXHAUSTED` ("I'm overloaded, back off"). Never `NOT_FOUND`, `INVALID_ARGUMENT` or `PERMISSION_DENIED`: they'll fail the same way every time. And not a timeout: the deadline has passed, so there's no time left to try again.
3. **How many times?** Few: two retries at most. Three layers each retrying three times means one failure becomes 27 calls at the bottom.
4. **How long to wait?** A little, growing, with jitter: about 50 ms, then about 100 ms, each plus a random amount.

`notifications/src/resilience.rs` starts:

```rust
/// Calls `call` up to 1 + `retries` times, while it fails with an error `worth_retrying` accepts.
/// Waits `base`, then 2 × `base`, …, each plus up to the same again at random, and never past `deadline`.
pub async fn retry<T, E, F, Fut>(
    deadline: Instant,
    retries: u32,
    base: Duration,
    worth_retrying: impl Fn(&E) -> bool,
    mut call: F,
) -> Result<T, E>
where
    F: FnMut() -> Fut,
    Fut: Future<Output = Result<T, E>>,
{
    let mut attempt = 0;
    loop {
        let result = call().await;
        let Err(error) = &result else { return result };
        if attempt == retries || !worth_retrying(error) {
            return result;
        }
        let wait = base * 2u32.pow(attempt);
        let wait = wait + wait.mul_f64(rand::random::<f64>()); // jitter: callers that failed together don't retry together
        if Instant::now() + wait >= deadline {
            return result; // no time left for another try: give up now, with the real error
        }
        tokio::time::sleep(wait).await;
        attempt += 1;
    }
}
```

1. **Generic over the call**: `call` is any closure that makes a future of `Result<T, E>`, so it works for any gRPC method, or anything else.
2. **`FnMut() -> Fut`**: each try calls the closure again, to make a *new* future. A future can only be awaited once, so "try again" means "make another".
3. **`worth_retrying` decides**, so the same function serves gRPC (by status code) and anything else.
4. **Jitter**: `wait.mul_f64(rand::random::<f64>())` adds between nothing and the same again. Two hundred copies that all failed at 12:40:00.000 retry spread across 50 milliseconds instead of at once.
5. **It won't sleep past the deadline.** If there's 30 ms left and the next wait is 60 ms, there's no point waiting; it returns the real error now.

And what's worth retrying, for gRPC, in `api.rs`:

```rust
/// Worth another try: the API may answer next time.
pub fn temporary(status: &Status) -> bool {
    matches!(status.code(), Code::Unavailable | Code::ResourceExhausted)
}
```

**Remember the retries we already have.** The reader naks a message whose handler failed, and JetStream gives it back later, with growing delays (microservice part 3). That's a slow outer retry, seconds to minutes apart. So the inner retry only needs to cover a blip of a few hundred milliseconds; anything longer is the stream's job. Two layers, each doing the job it's good at.

## The Rust in this part
<!-- bite: befff4c9-4dbb-4bca-976c-e03f9d2cb600 -->

1. **`Instant` and `saturating_duration_since`**: a moment on the computer's own clock, and the time until it — or zero once it's passed, instead of a panic. One `Instant` per call is how a deadline travels in Rust, where nothing carries it for you.
2. **A generic async function taking a closure that makes futures**, `F: FnMut() -> Fut, Fut: Future<Output = Result<T, E>>`: call it again for each try, because a future can only be awaited once, so "try again" means "make another".
3. **`impl Fn(&E) -> bool` as a parameter**: any function or closure that answers a question about an error — `temporary` for gRPC codes, a closure for the tests.
4. **`Duration::mul_f64`** and `rand::random::<f64>()`: a duration times a random number between 0 and 1, for jitter. Two hundred copies that failed together retry spread across the wait instead of at one instant.

## Your project so far
<!-- bite: fc15f27e-2928-4a3b-8156-754ae6eb434d -->

```text
mama-put/notifications/
├── Cargo.toml              ← rand
└── src/
    ├── resilience.rs       ← NEW (this part): retry (one deadline, growing waits, jitter, never past the deadline)
    └── api.rs              ← DEADLINE is now 300 ms in all; left(deadline) per try; temporary() picks the retryable codes
```

The breaker, fallbacks and the wiring of all three into `GrpcApi` are [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|part 2]].

## Common mistakes
<!-- bite: afeac0f5-1403-45f0-a741-fd2fa8612a52 -->

1. **No deadline.** One slow service holds every caller for as long as it likes.
2. **A fresh deadline for every retry.** Three tries of 300 ms is 900 ms. Carry one `Instant` through and give each try the time left.
3. **Retrying everything.** `NOT_FOUND` fails the same way every time; a timeout has no time left. Retry only what's temporary.
4. **Retries without jitter, or without a limit.** Every caller hammers the service at the same moments; three layers of three tries is 27 calls at the bottom.

## Check your understanding
<!-- bite: fe87a73d-785d-4602-afd8-6355e931742d -->

Try each one before you open the answer.

1. <!-- q: mcq id="6d252d03" -->
   A service gets 100 calls a second. Normally each takes 5 ms; today each takes 4 s. Why is today so much more dangerous than the service being down outright?

   - [x] At 4 s each, 400 calls are in progress at once holding tasks, memory and reader slots; a down service fails in a millisecond and callers move on
   - [ ] 4-second calls are billed double
   - [ ] The calls queue in the outbox and corrupt it
   - [ ] Postgres refuses connections from slow services

   <details><summary>Answer</summary>

   A service that's down fails at once and callers move on. A slow one holds every caller for as long as it's allowed, so waiting calls — 100 × 4 = 400 in progress, against 100 × 0.005 = 0.5 when healthy — and everything they hold, pile up.

   </details>

2. <!-- q: exact id="6c719f0e" answer="400" -->
   At 100 calls a second, how many calls are in progress at any moment if each call takes 4 seconds?

   <details><summary>Answer</summary>

   400: 100 calls a second × 4 seconds each. Healthy at 5 ms it is 100 × 0.005 = 0.5 — half a call.

   </details>

3. <!-- q: open id="25e4b309" -->
   In Go, a deadline travels by itself in the context. What do we do instead in Rust, and why one `Instant` for the whole call?

   <details><summary>Answer</summary>

   Nothing carries the deadline for us, so we make one `Instant` when the call starts and give each try the time left (`left(deadline)`) as its own timeout. A fresh 300 ms per try would let three tries take 900 ms.

   </details>

4. <!-- q: mcq id="98efa1e1" -->
   Which gRPC errors does `temporary` retry, and why not `NOT_FOUND`, or a timeout?

   - [x] `UNAVAILABLE` and `RESOURCE_EXHAUSTED` only: the service may answer next time; `NOT_FOUND` is the same answer every time, and a timeout means no time is left
   - [ ] All errors, twice each: persistence usually pays off
   - [ ] `NOT_FOUND` only: missing things often appear
   - [ ] Timeouts, with a fresh full deadline each time

   <details><summary>Answer</summary>

   `UNAVAILABLE` and `RESOURCE_EXHAUSTED`: the service may answer next time. `NOT_FOUND` will be the same answer next time; a timeout means the deadline has passed, so there's no time left to retry.

   </details>

5. <!-- q: open id="23e4fcc6" -->
   Three layers each retry three times. How many calls land at the bottom, and how does notifications avoid being one of those layers?

   <details><summary>Answer</summary>

   3 × 3 × 3 = 27 calls for one failure. Notifications retries at most twice, inside one 300 ms deadline, and leaves the rest to its outer retry: the reader naks the event and JetStream brings it back minutes later. Two layers, each doing the job it's good at.

   </details>

6. <!-- q: exact id="cdd5274c" answer="100" -->
   The retry waits start at about 50 ms and double. How many milliseconds is the wait before the third attempt (before jitter)?

   <details><summary>Answer</summary>

   100 ms: 50 ms before the second attempt, then 50 × 2 = 100 ms before the third, each plus up to as much again at random — and never past the 300 ms deadline for the call as a whole.

   </details>

## Practice
<!-- bite: 767de1fc-0fbf-4a5d-8828-dea190fa2c3c -->

1. Unit-test `retry` in `resilience.rs` with pretend calls: two failures then a success makes exactly 3 calls and succeeds; a `NOT_FOUND`-shaped error that `worth_retrying` refuses makes exactly 1; with 60 ms left on the deadline and a 50–100 ms wait coming, it gives up at once with the real error.
2. Look at your API's logs for how long `GetContact` really takes on a bad day, and write down whether 300 ms is a few times the slow end of normal — or change it, with your reason.
3. Pause the API process briefly (`kill -STOP`) while notifications runs, and check in the log that no single call to the API takes longer than the 300 ms deadline, however many tries it makes.

**Done when** the three `retry` tests pass, every API call in the log is bounded by the one deadline, and a paused API costs notifications 300 ms per event, not 900.

## Before moving on
<!-- bite: 6a685c7d-6964-4c8d-b1cc-4145008225d6 -->

Retries cover blips of a few hundred milliseconds. But when the API is properly down or struggling for minutes, every event still waits out its deadline, fails, comes back, and waits again — and every one of those calls adds load to a service that's already struggling. Part 2 notices, and stops calling for a while.

**Next:** [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]. A breaker with three states, fallbacks, and bulkheads.

## Related
<!-- bite: 7821345c-44a7-4918-b1ec-10c2e9c677ba -->

- [[backend/frameworks/axum/07-more-than-one-service/073-message-brokers-2|Previous: Message Brokers 2]]
- [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|Next: Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]
- [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|The same topic in net/http]] — a deadline that travels in `context.Context`

## About this lesson
<!-- bite: ca7b6507-547a-4b98-a46c-f675cdcfa825 -->

- **Not run yet:** brought to the standard on 2026-12-13 (question line, "What calling safely is" bite, picture, its own Rust list, project tree, mistakes, tagged quiz, practice and hand-offs split from part 2, stale "lesson N" mentions now named links, About corrected) without running the code again.
- **Level:** Advanced. Lesson 74, part 1 of 3 on calling other services safely, in the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.88 or later (built and checked with 1.96) and tonic 0.14. Covers why slow is worse than down (100 calls a second: 0.5 in flight healthy, 400 at 4 s), deadlines carried by hand as one `Instant` through every try in Rust, retries only for temporary errors (`UNAVAILABLE`, `RESOURCE_EXHAUSTED`) with a small limit, growing waits of about 50 ms then 100 ms with jitter, never sleeping past the deadline, and leaving long outages to the stream's slower retry.
