---
id: 197a94f3-44b8-4e84-8a84-489d166b1999
---

# Calling Other Services Safely 1: Deadlines and Retries

**Calling another service safely means never waiting long, trying again only when it can help, and stopping calling a service that's unwell, so one slow service can't drag every service that calls it down with it.**

## Before you start
<!-- bite: f81880a3-bfac-4596-96d0-bcf5913b776e -->

You should have finished [[backend/frameworks/axum/07-more-than-one-service/065-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]: the notifications service reads events and asks the API for contact details over gRPC. This topic leans on lesson 17 (backoff with jitter for webhooks), lesson 19 (a lock that's cancel-safe because of `Drop`) and lesson 22 (deadlines sent with a gRPC call).

This topic comes in two parts:

1. **Deadlines, retries and the breaker**: how notifications calls the API without being dragged down by it.
2. **Who's calling?**: how the API knows the caller really is notifications, and what it may ask for.

After this part you will be able to:

1. Explain why a slow service is often worse than one that's down.
2. Give every call a deadline, and carry the time left through retries.
3. Retry only what's worth it: the right errors, few times, with growing waits and jitter.
4. Build a circuit breaker, and make it safe when a call is abandoned half-way.
5. Choose a fallback, or decide there isn't one.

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

## Step 2: deadlines, and carrying the time left
<!-- bite: 20fea78f-2b1c-4389-b9f3-fcf90cbadc28 -->

How long should a deadline be? Look at how long the call takes when things are healthy (lesson 37's metrics will tell you exactly), and set it at a few times the slow end of normal. `GetContact` normally takes 5 ms, and on a bad day 50 ms; **300 ms** gives plenty of room, and turns a 4-second disaster into a quick, clear failure.

Lesson 22 showed that tonic sends the deadline **with** the call, as a `grpc-timeout` header, so the API stops working on an answer nobody's waiting for. But here Rust differs from Go. In Go, a deadline travels in a `context.Context` through every call a handler makes, by itself. **In Rust, nothing carries it for you.** If notifications retries, each try needs the time *left*, not a fresh 300 ms; if the API's handler called a third service, it would have to read the `grpc-timeout` it was given and pass on what remained.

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

1. **Is the call safe to repeat?** `GetContact` and `GetDish` only read, so yes. A call that *does* something (charge a card, send a text) is only safe to retry if it's idempotent, with a key, like lesson 15.
2. **Is the error worth retrying?** Only temporary ones: `UNAVAILABLE` (lesson 22 kept that code for exactly this) and `RESOURCE_EXHAUSTED` ("I'm overloaded, back off"). Never `NOT_FOUND`, `INVALID_ARGUMENT` or `PERMISSION_DENIED`: they'll fail the same way every time. And not a timeout: the deadline has passed, so there's no time left to try again.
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

**Next:** [[backend/frameworks/axum/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]].

## About this lesson
<!-- bite: ca7b6507-547a-4b98-a46c-f675cdcfa825 -->

Part 1 of 2 of the old lesson *Calling Services Safely 1: Deadlines, Retries and the Breaker*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]] until it is brought to the standard.
