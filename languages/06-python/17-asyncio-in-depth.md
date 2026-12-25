---
id: b6f77358-cb20-4067-8424-a349c5751b1a
---

# asyncio in Depth

**`asyncio` is Python's built-in library for cooperative concurrency on one event loop — coroutines that suspend at `await` while the loop runs other tasks, structured with task groups, timeouts and bounded fan-out.**

## Before you start
<!-- bite: cae64ee7-861e-4e40-850d-769c41f848ab -->

You should be able to say why threads do not speed up arithmetic and when `asyncio` is the right model from [[languages/06-python/12-concurrency-and-the-gil|12 — Concurrency and the GIL]], catch and chain exceptions from [[languages/06-python/09-errors-and-exceptions|09 — Errors and Exceptions]], iterate over a generator from [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Comprehensions]], and use a `with` block from [[languages/06-python/07-decorators-and-context-managers|07 — Decorators and Context Managers]]. [[languages/06-python/12-concurrency-and-the-gil|Lesson 12]] chose the model and measured its one great failure, the blocking call; this lesson is how to use the model without producing the three bugs everyone produces: unawaited coroutines, unbounded concurrency, and swallowed exceptions.

After this lesson you will be able to:

1. Explain why a bare coroutine call does nothing, and why sequential `await`s perform synchronously while tasks overlap — with timings from your own run.
2. Use `TaskGroup` so failures cancel siblings and surface as one `ExceptionGroup`, and say what `gather` does instead, both ways.
3. Apply a timeout to every wait, cancel and re-raise `CancelledError` correctly, and read `cancelling()` / `uncancel()` counts after handling one.
4. Bound a fan-out with a semaphore to a peak concurrency you can state, and move a blocking call off the loop with `asyncio.to_thread`.

## What asyncio is
<!-- bite: d960c15b-9b96-4cfc-8a14-64a465fbe83f -->

[[languages/06-python/12-concurrency-and-the-gil|Lesson 12]] covered *why* `asyncio` exists and when to choose it: thousands of concurrent waits on one thread, switching cooperatively at every `await`. What does using it well actually consist of? Mostly discipline around four mechanisms — turning coroutines into tasks so they overlap, grouping tasks so their lifetimes are scoped, interrupting tasks with timeouts and cancellation, and refusing to start more of them than a semaphore allows. The syntax is a small fraction of the lesson. The failures it prevents are the rest.

## Think of it like this
<!-- bite: 9bb3f26c-bff0-4bf3-8d52-927705e9d984 -->

Think of one phone operator handling many calls. Nobody talks all the time: while one caller is on hold waiting for a reply, the operator switches to whoever is ready to speak, and switches back the moment the reply lands. The operator never has to finish one call before starting the next — but the operator *is* the work, so anything that ties the operator's hands, a long conversation held in person instead of over the phone, stops every call at once.

**Where the analogy stops working.** The switches here are not the operator's judgement; they happen at exactly the `await` points written in the code, nowhere else. Code between two `await`s runs to completion however long it takes, which is why one blocking call freezes the loop: the operator picked up a handset and would not put it down. And calls on hold here cost kilobytes of task state, not a person's attention — which is why thousands of them are practical.

## Where we stopped
<!-- bite: b832f5c2-3018-4668-a6d4-eeddc43cb593 -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/16-regular-expressions|lesson 16]], ending with `regex_functions.py`, `log_parsing.py`, `backtracking_guard.py` and `without_regex.py`. [[languages/06-python/12-concurrency-and-the-gil|Lesson 12]] already timed the overlap shape once, with `asyncio.gather` over simulated waits. This lesson adds five scripts that use the model in earnest: fetchers timed three ways, structured failure and bounded fan-out, cancellation and timeouts handled deliberately, the blocking call measured with timestamps, and the async protocols run on labelled fakes. Every wait in them is a simulated `asyncio.sleep`, labelled as such where it stands — no network is touched, and the timings that follow are therefore about the scheduling shapes, exactly as in [[languages/06-python/12-concurrency-and-the-gil|lesson 12]] and [[languages/06-python/14-performance-and-the-runtime|lesson 14]].

## Terms used in this lesson
<!-- bite: 64bddfc4-359d-45f3-8bc0-c7b6d4ba5ed5 -->

1. **Coroutine**: The object an `async def` function call creates. It is a recipe, not a running task: nothing executes until something awaits it, and a coroutine created and dropped unawaited warns and vanishes.
2. **`await`**: The pause-and-resume point inside a coroutine. Awaiting something that is not ready suspends this coroutine and lets the event loop run other tasks until the awaited thing completes.
3. **Task**: A coroutine wrapped and scheduled by the event loop so it can run concurrently with the others. `asyncio.create_task` schedules one; a `TaskGroup` schedules and owns its tasks.
4. **Event loop**: The scheduler inside the process that runs ready tasks, waits for I/O and timers, and switches between tasks at their `await` points. One loop, one thread — which is where both its cheapness and its blocking-call fragility come from.
5. **`asyncio.gather`**: Awaits several coroutines concurrently and collects their results in argument order. Its failure behaviour — first exception propagates, siblings keep running — is spelled out below and measured in worked example 2.
## Terms used in this lesson: groups, interruption, limits
<!-- bite: 0ffc2c35-11b2-4f21-ab4f-9b31c3ba9c28 -->

6. **TaskGroup and `ExceptionGroup`**: `asyncio.TaskGroup` (3.11+) scopes a set of tasks like a `with` block: if any task fails, the others are cancelled, and the failures surface together as an `ExceptionGroup`.
7. **Cancellation and `CancelledError`**: Interrupting a task at its next `await` by throwing `CancelledError` into it. The exception inherits from `BaseException`, not `Exception`, deliberately — so a broad `except Exception` cannot swallow it by accident.
8. **Timeout**: A deadline on a wait, imposed with `asyncio.timeout` or `asyncio.wait_for`. Expiry cancels the inner operation and raises `TimeoutError`.
9. **Semaphore**: A counter that admits at most $N$ holders at once. In async code it is the standard bound on fan-out: tasks queue on it instead of opening $N$ connections at once.

## Coroutines don't run until awaited
<!-- bite: 0ed88672-a087-4010-8438-aa8fad796672 -->

```python
async def fetch(url): ...

fetch(url)              # ✗ creates a coroutine object. Nothing happens.
await fetch(url)        # ✓ runs it, waits for it
```

Fragment — `url` stands for yours. **A bare call does nothing** and emits `RuntimeWarning: coroutine was never awaited` when the object is collected — measured in worked example 1, which catches and prints the warning. It is the single most common asyncio mistake, and its danger is that the warning appears at collection time, possibly long after the line that forgot the `await`, in a log full of other noise.

## Concurrency needs tasks
<!-- bite: f5fc15f3-10b0-4c08-b8c6-280a18269a6e -->

```python
# ✗ SEQUENTIAL — each await completes before the next starts. 3 seconds.
a = await fetch(u1)
b = await fetch(u2)
c = await fetch(u3)

# ✓ CONCURRENT — all three in flight. ~1 second.
a, b, c = await asyncio.gather(fetch(u1), fetch(u2), fetch(u3))
```

Fragments — `fetch`, `u1`, `u2` and `u3` stand for yours, and the second counts are the shape at one-second waits, measured at quarter-second waits in worked example 1.

**`await` means "wait here".** Writing `await` in sequence gives you async syntax with synchronous behaviour — the code looks modern and performs identically to blocking calls. `gather`, `create_task` and `TaskGroup` are what actually overlap the waits.

## Concurrency needs tasks: scheduling, and keeping the handle
<!-- bite: 63b8234c-8df0-400b-aa3c-a863e8d420c1 -->

Scheduling a task is one line; keeping it alive and collecting it are the other half of the job.

```python
task = asyncio.create_task(background_work())    # scheduled now; runs at the next switch
result = await do_other_things()
await task                                        # collect it later
```

Fragment. Two precise points about that middle line, both measured or qualified here. The task is *scheduled* immediately but does not run until the loop next gets control — at your next suspension point — so "starts now" in older texts means scheduled now, not executing this instant. And **keep a reference to every task you create**: the documentation warns the loop holds only a weak reference, so an unreferenced task may be garbage-collected mid-flight. In this lesson's experiments, dropped tasks awaiting sleeps and events happened to survive — the pending callbacks were holding them incidentally — which is exactly why the hazard is treacherous: survival looked reliable right up until it wasn't. Store tasks in a set, or use a `TaskGroup`, which owns them for you.

**Done when** you can predict the total time of the sequential fragment at one-second waits, and say which line in the second fragment actually creates the overlap.

## Structured concurrency — `TaskGroup`
<!-- bite: 0ec21535-14aa-4717-9aad-0ecfa2ecdb8a -->

The modern way (3.11+), and it fixes `gather`'s failure modes:

```python
async with asyncio.TaskGroup() as tg:
    t1 = tg.create_task(fetch(u1))
    t2 = tg.create_task(fetch(u2))
# on exit: all tasks are done
results = t1.result(), t2.result()
```

Fragment. **If any task raises, the others are cancelled and the errors surface as an `ExceptionGroup`.** Nothing leaks, nothing is silently dropped. Worked example 2 measures it: two one-second siblings are cancelled at about $0.05$s when the third task raises, and the group arrives as one `ValueError` inside the group.

## Structured concurrency — `TaskGroup`: what `gather` does instead
<!-- bite: 29201750-f26d-47ef-bb04-b166a9bb7680 -->

```python
await asyncio.gather(*coros)                          # first exception propagates,
                                                      # the REST KEEP RUNNING, unawaited
await asyncio.gather(*coros, return_exceptions=True)  # exceptions returned as results —
                                                      # you MUST inspect them or they vanish
```

Fragments. Worked example 2 runs both. With defaults, the first failure propagates immediately and the slow sibling finishes anyway, unobserved, during whatever the caller does next. With `return_exceptions=True`, the failure is handed back as a value in the results list —

**`return_exceptions=True` is where errors go to die.** If you don't check each result's type, a failed call looks like a successful one returning an odd value.

**Use `TaskGroup` for new code.** It's the same idea as a `with` block for concurrency: nothing outlives the scope.

**Done when** you can state, for each of the three forms — `TaskGroup`, default `gather`, `return_exceptions=True` — what happens to the siblings and where the exception surfaces.

## Timeouts
<!-- bite: 915fac0a-5921-40a1-9f1d-c250bdfb75f9 -->

**Every network call needs one.** Without it, one unresponsive server holds a task forever — and, once tasks are grouped, holds the whole group, since a `TaskGroup` block does not exit until its tasks finish.

```python
async with asyncio.timeout(5):        # 3.11+
    data = await fetch(url)

# older equivalent
data = await asyncio.wait_for(fetch(url), timeout=5)
```

Fragments. Both forms were run in worked example 3 against a five-second simulated wait with a $0.1$-second deadline: each raised `TimeoutError` — the built-in, `asyncio.TimeoutError` being the same class on 3.14 here — at about $0.101$s, and each cancelled the inner operation rather than leaving it running behind the caller's back. Prefer the context-manager form in new code: it composes with surrounding `try` blocks instead of wrapping the awaitable.

## Cancellation
<!-- bite: ed3293bd-9674-4dff-8c8a-f08ed5f742c3 -->

Cancelling injects `CancelledError` at the task's next `await`:

```python
task.cancel()
try:
    await task
except asyncio.CancelledError:
    pass
```

Fragment. **`CancelledError` inherits from `BaseException`, not `Exception`** (since 3.8) — deliberately, so `except Exception:` doesn't swallow it. Verified here by asking the class: its method resolution order is `CancelledError`, `BaseException`, `object`, and `issubclass(asyncio.CancelledError, Exception)` is `False`.

## Cancellation: cleanup, and shielding what must finish
<!-- bite: 62b08aac-61fc-44b2-8585-7d9a99c0ca56 -->

Catching a cancellation to clean up is legitimate; catching it and carrying on as if nothing happened is the bug. If you catch it to clean up, **re-raise**:

```python
try:
    await work()
except asyncio.CancelledError:
    await cleanup()
    raise                     # ← or the task refuses to die as cancelled
```

Fragment. Shield something that must complete despite cancellation of its waiter:

```python
await asyncio.shield(critical_write())
```

Fragment. Worked example 3 runs the shield: the outer task is cancelled, and the shielded write finishes anyway, its result simply nobody's to collect unless the caller arranges otherwise — shielding protects the work, not the outcome.

## Cancellation: counting and `uncancel()`
<!-- bite: b244a8bf-cda6-4ee2-832d-691ed88517a0 -->

A task knows how many cancellations are outstanding against it, and 3.14 here exposes two methods for reading and settling that count — `task.cancelling()` and `task.uncancel()`, present since 3.11 and verified by running on this version. Worked example 3 measures the whole story:

- Inside a handler, `cancelling()` read $1$: one cancellation is being delivered.
- Catching `CancelledError` and returning a value without re-raising or uncancelling lets the task finish *normally* with that value — `cancelled()` is `False` — but the count stays at $1$, lingering. That lingering count is exactly what later machinery, notably `asyncio.timeout`, reads to tell its own deadline-cancellation apart from an external one.

## Cancellation: counting and `uncancel()`: settling the count
<!-- bite: 3109c4d3-e0a9-439d-a77d-d1b417c77059 -->

Settling the count deliberately is the alternative to re-raising, and it works like this:

- Calling `uncancel()` settles one outstanding cancellation and returns the remaining count: $0$ in the measured run, after which the recovered task completes normally with `cancelling()` at $0$.
- When `asyncio.timeout` fires, it uncancels internally before converting to `TimeoutError`, so code outside reads $0$; an external `cancel()` arriving inside a timeout block instead propagates as `CancelledError` with the count at $1$.

The rule that falls out: if you deliberately swallow a cancellation — a timeout you intended, a shutdown path you own — either re-raise, or `uncancel()` and know the count you settled. Swallowing silently leaves the task's books unbalanced in a way the next timeout boundary will misread.

**Done when** you can predict `cancelling()`, `uncancel()`'s return, and `task.cancelled()` for the swallower and the uncanceller in worked example 3.

## Bounding concurrency
<!-- bite: dde40d48-09b5-4c44-b533-027536489fcc -->

`gather` over 10,000 URLs opens 10,000 connections, exhausts file descriptors, and gets you rate-limited or blocked.

```python
sem = asyncio.Semaphore(20)

async def fetch_limited(url):
    async with sem:
        return await client.get(url)

await asyncio.gather(*(fetch_limited(u) for u in urls))
```

Fragment — `client` stands for your async HTTP client. **A semaphore is the standard answer**, and 20–100 is a sane starting range. This is the async version of a worker pool → [[architecture/02-building-blocks/index|building blocks]]. Worked example 2 measures the bound rather than asserting it: twelve simulated fetches behind a semaphore of $3$ peaked at exactly $3$ concurrent, in about $0.203$s — four sequential batches of $0.05$s, as the arithmetic in the quiz works through.

## Mixing with blocking code
<!-- bite: b8f9fb93-330d-4cbb-bbcd-3ca429825a3c -->

```python
result = await asyncio.to_thread(blocking_call, arg)     # 3.9+
```

Fragment — `blocking_call` stands for yours. Runs it in a threadpool so the loop stays free. **This is the correct escape hatch** when a library has no async version → [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]] does it automatically for `def` handlers. Worked example 4 reproduces [[languages/06-python/12-concurrency-and-the-gil|lesson 12]]'s freeze with $0.05$s and $0.30$s timestamps so the size of the delay is visible, not just its order.

Going the other way — calling async from sync — is `asyncio.run(main())`, and **only once, at the top of your program.** Calling it inside a running loop raises `RuntimeError` ("`asyncio.run()` cannot be called from a running event loop", measured here), and the coroutine handed to it in that attempt is then never awaited, compounding the warning from the first section.

## Async iterators and context managers
<!-- bite: 473c5bd4-17d2-491f-92cd-c725921a2eb9 -->

```python
async for row in cursor:              # __aiter__ / __anext__
    ...

async with session.get(url) as resp:  # __aenter__ / __aexit__
    ...

async def stream():
    for chunk in source:
        yield chunk                   # an async generator
```

Fragments — `cursor`, `session` and `source` stand for the real async objects. Same protocols as [[languages/06-python/06-iterators-generators-and-comprehensions|note 06]] and [[languages/06-python/07-decorators-and-context-managers|note 07]], with `a` prefixes. Worked example 5 runs all three against labelled fakes and a debug-mode `asyncio.run`.

## Debugging
<!-- bite: 36f1b140-9a1e-4fdc-9f81-61b35cad4e5f -->

```python
asyncio.run(main(), debug=True)       # warns on slow callbacks and un-awaited coroutines
```

Fragment — `main` stands for yours; the `debug=` keyword itself was verified against `asyncio.run`'s signature on 3.14 here and exercised in worked example 5.

**The symptom of a blocking call is that everything gets slow at once**, with no error. Debug mode logs any callback taking over 100 ms, which usually points straight at it — measured here in the lesson's experiments, where a $0.15$-second callback scheduled on the loop produced the loop's own warning naming the callback and its $0.150$ seconds. Turning debug mode on slows the loop down and is a diagnostic, not a deployment setting.

## Seeing the timeline
<!-- bite: a594d629-2009-417c-9d6d-08f39c429fb0 -->

The overlap in one picture, drawn from timestamps recorded during a fresh run by the diagram script — four simulated fetches of $0.25$s, each row's segments at that run's rounded offsets:

![Async timeline measured on this machine: four simulated quarter second fetches awaited one at a time tile the timeline end to end for about one second, while the same four under asyncio.gather and under a TaskGroup each get their own row and overlap inside a single quarter second span, timestamps rounded from the run that drew the picture](images/py-async-timeline.svg)

One row is the bug; the other two rows are the fix. The picture asserts only the robust inequality — sequential takes over three times the overlapped span — and labels its segments with the seconds of the run that drew it.

## What has no async version
<!-- bite: b42ea3d4-a978-4133-ba1e-49d0ed09b5d7 -->

**Async file I/O barely exists.** The OS has no good non-blocking interface for regular files, so `aiofiles` uses a threadpool underneath — it isn't faster, it just stops blocking the loop. Disk I/O is usually fast enough that `to_thread` is fine → [[os/10-io-models|I/O models]]. That `aiofiles` claim about its internals is reported, not run here.

**Async is for network I/O.** For files, for CPU work, and for anything else, it's the wrong tool — the loop is one thread, and CPU work on it blocks exactly like [[languages/06-python/12-concurrency-and-the-gil|lesson 12]]'s blocking call.

## The rules
<!-- bite: a6414714-b3a6-4e94-ab49-cab6633bf72b -->

1. **`TaskGroup` over `gather`** for new code
2. **A timeout on every network call**
3. **A semaphore on every fan-out**
4. **Keep a reference to every task**
5. **Re-raise `CancelledError`** — or `uncancel()` deliberately, knowing the count
6. **One blocking call ruins everything** — `to_thread` or use an async library
7. **`asyncio.run` once**, at the top

## Worked example 1: fetchers three ways, and the unawaited warning
<!-- bite: a3958388-f2de-477d-8d99-49843c87f30a -->

Save as `async_fetchers.py` in `python-course/` and run it. The sleeps are labelled simulations standing in for network replies — no socket is opened — and four of them at $0.25$s are the workload. Predict the three totals before you run:

```python
import asyncio
import gc
import time
import warnings


async def fetch(name, delay=0.25):
    await asyncio.sleep(delay)   # simulated wait: stands in for a network reply
    return f"done:{name}"


async def sequential(urls):
    out = []
    for url in urls:             # each await finishes before the next starts
        out.append(await fetch(url))
    return out


async def gathered(urls):
    return await asyncio.gather(*(fetch(u) for u in urls))


async def grouped(urls):
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(fetch(u)) for u in urls]
    return [t.result() for t in tasks]


def timed(label, coro):
    start = time.perf_counter()
    result = asyncio.run(coro)
    print(f"{label}: {time.perf_counter() - start:.3f}s -> {result}")
    return result


def main():
    # A coroutine that is created and dropped never runs, and says so.
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        dropped = fetch("never-awaited")
        del dropped
        gc.collect()
    for warning in caught:
        print("unawaited:", warning.category.__name__, "-", str(warning.message))

    urls = ["u1", "u2", "u3", "u4"]
    first = timed("sequential awaits", sequential(urls))
    second = timed("asyncio.gather   ", gathered(urls))
    third = timed("asyncio.TaskGroup", grouped(urls))
    print("all three agree:", first == second == third)


if __name__ == "__main__":
    main()
```

One run here, Python 3.14.10: the warning is a `RuntimeWarning` naming the dropped `fetch` coroutine; sequential awaits take $1.004$s — four waits end to end — against $0.252$s under `gather` and $0.251$s under a `TaskGroup`, one wait's length, answers identical. Your last digits will move; the inequalities — sequential about $4\times 0.25$s, the overlapped pair about $0.25$s — are the claim, and the timeline picture below asserts exactly those before drawing.

**Done when** your sequential time is about four times a single wait, both overlapped times are about one wait, and the warning line prints the category and the coroutine's name.

## Worked example 2: structured failure, and a bounded fan-out
<!-- bite: dfa894d2-6ba9-4cd9-96b3-7ec518bf80a6 -->

Save as `structured_tasks.py` in `python-course/` and run it:

```python
import asyncio
import time


async def failing_group():
    events = []

    async def slow(name):
        try:
            await asyncio.sleep(1.0)      # simulated wait, long enough to be cancelled
            events.append(f"{name} finished")
            return name
        except asyncio.CancelledError:
            events.append(f"{name} cancelled")
            raise

    async def bad():
        await asyncio.sleep(0.05)
        raise ValueError("boom")

    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(slow("slow1"))
            tg.create_task(bad())
            tg.create_task(slow("slow2"))
    except* ValueError as group:
        events.append(f"one group, errors: {group.exceptions}")
    return events


async def gathered_failure():
    events = []

    async def bad():
        await asyncio.sleep(0.02)
        raise ValueError("boom")

    async def slow():
        await asyncio.sleep(0.20)         # simulated wait
        events.append("slow finished anyway")
        return "slow-ok"

    try:
        await asyncio.gather(bad(), slow())
    except ValueError:
        events.append("gather raised at the first await")
    await asyncio.sleep(0.25)             # the unawaited sibling was still running
    events.append("checked later")
    results = await asyncio.gather(bad(), slow(), return_exceptions=True)
    events.append(f"return_exceptions: {[type(r).__name__ if isinstance(r, BaseException) else r for r in results]}")
    return events


async def bounded_fanout():
    running = peak = 0
    semaphore = asyncio.Semaphore(3)

    async def fetch_limited(index):
        nonlocal running, peak
        async with semaphore:             # at most 3 inside at any moment
            running += 1
            peak = max(peak, running)
            await asyncio.sleep(0.05)     # simulated wait
            running -= 1
            return index * 2

    start = time.perf_counter()
    results = await asyncio.gather(*(fetch_limited(i) for i in range(12)))
    elapsed = time.perf_counter() - start
    return results, peak, elapsed


async def main():
    start = time.perf_counter()
    print("TaskGroup failure:", await failing_group(), f"in {time.perf_counter() - start:.3f}s")
    print("gather failure:   ", await gathered_failure())
    results, peak, elapsed = await bounded_fanout()
    print(f"semaphore fan-out: peak concurrent = {peak}, elapsed = {elapsed:.3f}s")
    print("bounded results:", results)


if __name__ == "__main__":
    asyncio.run(main())
```

One run here: the `TaskGroup` failure resolves in $0.051$s — both one-second siblings cancelled, the `ValueError` arriving as one group — the default `gather` raises at once and its sibling finishes anyway during the following sleep, `return_exceptions` hands back `['ValueError', 'slow-ok']` as values to inspect, and the semaphore fan-out peaks at exactly $3$ concurrent in $0.203$s. The order of the two cancelled siblings in the events list swapped between runs of this script during verification — cancellation delivery order is a snapshot, not a contract, and nothing above depends on it.

**Done when** the group failure lands in tens of milliseconds with both siblings cancelled, the gather failure shows a sibling finishing unobserved, and the fan-out peak reads $3$.

## Worked example 3: timeouts, cancellation, `uncancel()`, and `shield`
<!-- bite: e3092097-eee7-4163-b3d1-7393749c5f41 -->

Save as `cancellation_timeouts.py` in `python-course/` and run it:

```python
import asyncio
import time


async def slow():
    await asyncio.sleep(5)                # simulated wait, far past every timeout below
    return "never"


async def timeouts():
    events = []
    start = time.perf_counter()
    try:
        async with asyncio.timeout(0.1):  # 3.11+ context manager form
            await slow()
    except TimeoutError:
        events.append(f"asyncio.timeout -> TimeoutError after {time.perf_counter() - start:.3f}s")

    start = time.perf_counter()
    try:
        await asyncio.wait_for(slow(), timeout=0.1)
    except TimeoutError:
        events.append(f"wait_for        -> TimeoutError after {time.perf_counter() - start:.3f}s")
    return events


async def cancel_reraise():
    events = []

    async def worker():
        try:
            await asyncio.sleep(10)
        except asyncio.CancelledError:
            events.append(f"worker saw CancelledError, cancelling() = {asyncio.current_task().cancelling()}")
            raise                         # re-raise, or the task refuses to die as cancelled

    task = asyncio.create_task(worker())
    await asyncio.sleep(0.05)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        events.append("awaiting the task raised CancelledError")
    events.append(f"task.cancelled() = {task.cancelled()}")
    events.append(f"CancelledError subclasses Exception: {issubclass(asyncio.CancelledError, Exception)}")
    return events


async def swallow_vs_uncancel():
    events = []

    async def swallower():
        try:
            await asyncio.sleep(10)
        except asyncio.CancelledError:
            return "swallowed-result"     # no re-raise, no uncancel: completes normally

    async def uncanceller():
        try:
            await asyncio.sleep(10)
        except asyncio.CancelledError:
            remaining = asyncio.current_task().uncancel()
            events.append(f"uncancel() returned {remaining}, cancelling() now {asyncio.current_task().cancelling()}")
            return "recovered"

    first = asyncio.create_task(swallower())
    await asyncio.sleep(0.02)
    first.cancel()
    result = await first
    events.append(f"swallower: result={result!r} cancelled={first.cancelled()} cancelling()={first.cancelling()}")

    second = asyncio.create_task(uncanceller())
    await asyncio.sleep(0.02)
    second.cancel()
    result = await second
    events.append(f"uncanceller: result={result!r} cancelled={second.cancelled()}")
    return events


async def shielded():
    events = []

    async def critical():
        await asyncio.sleep(0.15)         # simulated write that must finish
        events.append("critical finished")
        return "written"

    async def outer():
        try:
            await asyncio.shield(critical())
        except asyncio.CancelledError:
            events.append("outer cancelled; the shielded write keeps running")
            raise

    task = asyncio.create_task(outer())
    await asyncio.sleep(0.03)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        events.append("outer task cancelled")
    await asyncio.sleep(0.25)
    events.append("waited past the critical write")
    return events


async def main():
    for line in await timeouts():
        print(line)
    for line in await cancel_reraise():
        print(line)
    for line in await swallow_vs_uncancel():
        print(line)
    for line in await shielded():
        print(line)


if __name__ == "__main__":
    asyncio.run(main())
```

One run here: both timeout forms raise `TimeoutError` at $0.101$s against a five-second wait; the cancelled worker reads `cancelling() = 1` inside its handler, re-raising makes `task.cancelled()` read `True`, and `CancelledError` subclasses `Exception` reads `False`. The swallower completes with its return value and `cancelled=False` while its count lingers at $1$; the uncanceller's `uncancel()` returns $0$ and it completes with the count settled. The shielded write finishes after its outer task is cancelled. Every count here is exact, not a timing snapshot.

**Done when** both timeout lines print about $0.1$s, the three handler outcomes read $1$, lingering $1$, and settled $0$ in that order, and the shielded write's line appears after the cancellation lines.

## Worked example 4: one blocking call, timestamped
<!-- bite: 5712eeda-9372-44ee-af54-0499308eea4d -->

Save as `loop_freeze.py` in `python-course/` and run it. Predict both event lists before you run:

```python
import asyncio
import time


async def run(blocking):
    events = []
    start = time.perf_counter()

    async def tick():
        await asyncio.sleep(0.05)
        events.append(f"tick at {time.perf_counter() - start:.2f}s")

    async def blocker():
        if blocking:
            time.sleep(0.30)                       # blocks the whole loop thread
        else:
            await asyncio.to_thread(time.sleep, 0.30)
        events.append(f"blocker at {time.perf_counter() - start:.2f}s")

    await asyncio.gather(tick(), blocker())
    return events


if __name__ == "__main__":
    print("blocking call:  ", asyncio.run(run(blocking=True)))
    print("via to_thread:  ", asyncio.run(run(blocking=False)))
```

Verified on Python 3.14.10 here: the blocking version records `['blocker at 0.30s', 'tick at 0.30s']` — the tick asked for $0.05$s and recorded at $0.30$s, because the loop itself was inside `time.sleep` — while `to_thread` records `['tick at 0.05s', 'blocker at 0.31s']`. The sleeps stand in for a synchronous HTTP call or a blocking driver; the timestamps are the measurement [[languages/06-python/12-concurrency-and-the-gil|lesson 12]] made qualitatively, sized.

**Done when** you can predict both lists, and say which single line you would change in a real handler that called a synchronous library by accident.

## Worked example 5: the async protocols, on labelled fakes
<!-- bite: cea4d4b7-06bf-44e9-a224-9e5f1082519d -->

Save as `async_protocols.py` in `python-course/` and run it. The cursor and session are fakes standing in for a database cursor and an HTTP session — no database or network is touched:

```python
import asyncio


class FakeCursor:
    """Stands in for a database cursor: async iteration, no database."""

    def __init__(self, rows):
        self.rows = rows
        self.index = 0

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self.index >= len(self.rows):
            raise StopAsyncIteration
        row = self.rows[self.index]
        self.index += 1
        return row


class FakeSession:
    """Stands in for an HTTP session's async context manager."""

    async def __aenter__(self):
        return "session open"

    async def __aexit__(self, exc_type, exc, tb):
        print("session closed, exception:", exc_type)
        return False


async def stream():
    for chunk in ["a", "b", "c"]:
        yield chunk                     # an async generator


async def main():
    rows = [row async for row in FakeCursor([1, 2, 3])]
    print("async for rows:", rows)

    async with FakeSession() as session:
        print("async with:   ", session)

    chunks = [chunk async for chunk in stream()]
    print("async generator:", chunks)

    # debug mode: slow callbacks over about 100 ms are logged by the loop.
    loop = asyncio.get_running_loop()
    loop.call_later(0.01, lambda: None)
    await asyncio.sleep(0.02)


if __name__ == "__main__":
    asyncio.run(main(), debug=True)
```

Verified on Python 3.14.10 here: `async for` collects $[1, 2, 3]$, the `async with` prints its enter and exit lines, and the async generator yields its three chunks — with `debug=True` accepted by `asyncio.run` as printed.

**Done when** all four lines print in order and you can point at `__aiter__`, `__anext__`, `__aenter__` and `__aexit__` in the fakes and say which line of `main` called each one.

## The Python in this lesson
<!-- bite: 01143d90-eb02-4347-aad9-9103120d3b2e -->

1. **Unawaited coroutines**: calling `fetch(url)` creates an object and runs nothing; collection raises `RuntimeWarning: coroutine 'fetch' was never awaited` — measured by catching it in worked example 1.
2. **Sequential against overlapped**: four $0.25$s simulated waits measured $1.004$s awaited in sequence against $0.252$s (`gather`) and $0.251$s (`TaskGroup`) — one wait's length, answers identical.
3. **`asyncio.create_task(coro)`**: schedules the coroutine to run at the loop's next switch; the loop holds only a weak reference per the documentation, so the caller keeps the handle — or hands ownership to a `TaskGroup`.
## The Python in this lesson: groups, timeouts, cancellation
<!-- bite: dea6d45d-3d19-430c-9ff1-8a02f4ffd5ef -->

4. **`TaskGroup` and `except*`**: a failing task cancels its siblings and the failures arrive as one `ExceptionGroup` — measured resolving in $0.051$s against one-second siblings. Default `gather` propagates the first failure and abandons siblings running; `return_exceptions=True` returns failures as values.
5. **`asyncio.timeout(0.1)` and `asyncio.wait_for(..., timeout=0.1)`**: both measured raising the built-in `TimeoutError` at $0.101$s against a five-second simulated wait, cancelling the inner operation.
6. **`CancelledError`, `cancelling()`, `uncancel()`**: the exception sits under `BaseException`, not `Exception`; a handler reads `cancelling() = 1`, re-raising makes `task.cancelled()` true, `uncancel()` returned $0$ with the count settled, and a swallower without either completed normally with the count still at $1$.
7. **`asyncio.Semaphore(3)`, `asyncio.shield`, `asyncio.to_thread`**: the semaphore peaked at exactly $3$ concurrent over twelve fetches; shield let a write finish past its waiter's cancellation; `to_thread` moved a $0.30$s block off the loop so a $0.05$s tick recorded on time.

## Common pitfalls and traps
<!-- bite: 0292060a-d219-450c-8f5f-3f04e3e60a93 -->

1. **The bare coroutine call.** `fetch(url)` without `await` runs nothing, and the warning surfaces at collection time, detached from the guilty line. Await it, task it, or group it — never just call it.
2. **Sequential `await`s that look concurrent.** Async syntax, synchronous timing: worked example 1's $1.004$s against $0.252$s is the whole pitfall in two numbers.
3. **`return_exceptions=True` without inspecting results.** Failures become values in the list, indistinguishable by position from successes until somebody checks types. One unchecked list is where errors go to die.
4. **No timeout on a network call.** One unresponsive server holds its task forever — and inside a `TaskGroup`, holds the block's exit with it. Deadline every wait.
## Common pitfalls and traps: the loop-breaking ones
<!-- bite: 2c729872-0be7-402c-9f06-f89a6f412246 -->

5. **Unbounded fan-out.** `gather` over ten thousand URLs is ten thousand simultaneous connections until something exhausts. Semaphore first, gather second.
6. **Swallowing `CancelledError` silently.** Returning a value from the handler completes the task normally but leaves `cancelling()` at $1$, which the next timeout boundary misreads. Re-raise, or `uncancel()` deliberately.
7. **One blocking call on the loop.** `time.sleep`, a synchronous HTTP client, a sync database driver — the tick that asked for $0.05$s recorded at $0.30$s in worked example 4. `to_thread` or an async library, every time.
8. **`asyncio.run` inside a running loop.** Measured `RuntimeError` here, plus a never-awaited coroutine left behind by the attempt. `asyncio.run` once, at the top; inside async code, `await`.

## Check your understanding
<!-- bite: 20365956-a3a1-47e7-8a42-1e8baed41e24 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9a7fe553" -->
   `fetch(url)` is called on its own line, its return value ignored, and nothing prints from inside `fetch` afterwards — apart from a warning much later. Why?

   - [ ] `fetch` is defined in the wrong module
   - [x] Calling an `async def` only creates a coroutine object; nothing runs until it is awaited or tasked
   - [ ] The event loop had not started yet

   <details><summary>Answer</summary>

   The call creates the coroutine and stops there. Without an `await` or a task wrapping it, the body never executes, and when the object is collected the loop warns `coroutine was never awaited` — measured in worked example 1.

   </details>

2. <!-- q: exact id="fe1932bc" answer="0.251" sigfigs="3" -->
   Worked example 1's snapshot: four fetches of $0.25$s awaited one at a time took $1.004$s; under `asyncio.TaskGroup` they took $0.251$s. What did the TaskGroup run take, in seconds, to three significant figures?

   <details><summary>Answer</summary>

   $0.251$s — the overlapped runs finish in about one wait's length, against about four waits end to end sequentially. Your digits will differ; the shapes will not.

   </details>

3. <!-- q: gap id="790658c9" answers="TaskGroup" -->
   Structured concurrency in modern code is `async with asyncio.___() as tg:`, which cancels siblings on failure and surfaces an `ExceptionGroup`.

   <details><summary>Answer</summary>

   `TaskGroup`. The `async with` scope owns the tasks: exit waits for all of them, a failure cancels the rest, and the errors arrive together in one group for `except*` to match.

   </details>

4. <!-- q: mcq id="07b0af97" -->
   `asyncio.gather(bad(), slow())` is awaited with defaults, `bad` raises after $0.02$s and `slow` sleeps $0.20$s. What happens to `slow`?

   - [ ] It is cancelled at once, like a `TaskGroup` sibling
   - [x] It keeps running unawaited and finishes whenever it finishes
   - [ ] It is returned as a `ValueError` result

   <details><summary>Answer</summary>

   It keeps running. Default `gather` propagates the first exception and abandons the rest to finish unobserved — worked example 2's "slow finished anyway" during a later sleep. `TaskGroup` is the form that cancels siblings.

   </details>

5. <!-- q: open id="aa607cb6" -->
   A handler catches `CancelledError` to run cleanup, then returns a fallback value instead of re-raising. The task then completes normally, yet `cancelling()` still reads $1$. Explain both halves of that outcome.

   <details><summary>Answer</summary>

   Returning from the handler suppresses the cancellation, so the task is not marked cancelled and its result is the fallback. But suppressing is not settling: nothing decremented the outstanding-cancellation count, so `cancelling()` stays at $1$ — worked example 3's swallower, measured. The settled version calls `uncancel()` deliberately; the standard version re-raises after cleanup.

   </details>

6. <!-- q: mcq id="e45c27a9" -->
   `asyncio.run(main())` is called from inside a coroutine that is already running on a loop. What happens (Python 3.14 here)?

   - [ ] It starts a second loop in a new thread and returns normally
   - [x] It raises `RuntimeError`, and the inner coroutine is left never awaited
   - [ ] It blocks until the outer loop finishes, then runs

   <details><summary>Answer</summary>

   `RuntimeError: asyncio.run() cannot be called from a running event loop` — measured here, with the secondary never-awaited warning for the coroutine the attempt created. `asyncio.run` belongs once, at the top of the program.

   </details>

## Check your understanding: worked problems
<!-- bite: bb3f088a-3455-43da-9fb8-492709217c2e -->

1. <!-- q: exact id="fae9ae50" answer="1" -->
   Four simulated fetches of $0.25$s each are awaited one at a time, ignoring overhead. How many seconds does the sequential version take?

   <details><summary>Answer</summary>

   $\text{sequential} = 4 \times 0.25$ (four waits, one after another, put the values in)

   $\text{sequential} = 1.00$ (multiply)

   $1.00$s — which is what worked example 1 measured at $1.004$s, and what the overlapped forms then beat by running the waits together.

   </details>

2. <!-- q: exact id="c616f7cb" answer="3.98" sigfigs="3" -->
   Worked example 1's snapshot measured $1.004$s sequentially and $0.252$s under `gather`, identical answers. The sequential version took how many times the overlapped time, to three significant figures?

   <details><summary>Answer</summary>

   $\text{ratio} = \dfrac{1.004}{0.252}$ (put the values in)

   $\text{ratio} \approx 3.98$ (divide)

   About $3.98\times$ — just under the $4\times$ the four equal waits predict, overhead included in both numbers.

   </details>

3. <!-- q: exact id="9f0cfc21" answer="0.2" -->
   Twelve fetches of $0.05$s each run behind a semaphore admitting $3$ at a time, ignoring overhead and assuming all twelve are queued at the start. How long do they take in total?

   <details><summary>Answer</summary>

   $\text{batches} = \dfrac{12}{3}$ (tasks divided by admitted at once, put the values in)

   $\text{batches} = 4$ (divide)

   $\text{total} = 4 \times 0.05$ (batches times one wait each)

   $\text{total} = 0.20$ (multiply)

   $0.20$s — against worked example 2's measured $0.203$s at a peak of exactly $3$.

   </details>

4. <!-- q: exact id="bc5ba7df" answer="4.9" -->
   A wait would take $5$s. It is wrapped in `asyncio.timeout(0.1)`, so it is cancelled at $0.1$s. How many seconds does the timeout save?

   <details><summary>Answer</summary>

   $\text{saved} = 5 - 0.1$ (put the values in)

   $\text{saved} = 4.9$ (subtract)

   $4.9$s — the size of the stall one unresponsive server would otherwise have bought, which is why every network call carries a deadline.

   </details>

## Practice — independent task
<!-- bite: 0ee5b275-dbff-4827-bb05-195a55dff953 -->

In your own `python-course/` folder, write `fetcher.py`, an async fetcher with the discipline of this lesson and simulated waits standing in for the network:

1. Write `fetch(name)` as an `async def` that sleeps a simulated $0.05$s and returns `name.upper()`, and time it three ways over eight names — sequential awaits, `asyncio.gather`, and a `TaskGroup` — printing the three totals labelled simulated.
2. Wrap the fetches in a semaphore of $2$ with a concurrency counter, run them through a `TaskGroup`, and print the peak concurrency reached and the results collected from the task handles after the block exits.
## Practice — independent task: fail it on purpose
<!-- bite: 6371a954-fd59-4b77-8fd4-7a7aea4c65b5 -->

3. Add one fetcher that raises after $0.01$s. Run the group once with it included and print, from inside the script, the events list showing its siblings cancelled and the `ExceptionGroup` caught with `except*`.
4. Wrap one slow fetcher in `asyncio.timeout(0.03)` and one in `asyncio.wait_for(..., timeout=0.03)`, catching `TimeoutError` from each and printing both.

**Done when** the three totals show sequential at about eight waits and both overlapped forms at about one wait (before the semaphore), the semaphore peak reads exactly its limit, the failing group resolves in milliseconds with siblings cancelled, and both timeout lines print — all from one run of your script, with every wait labelled simulated.

## Your project so far
<!-- bite: e1039715-3c6a-48df-936f-5c53d8823365 -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges, plus pytest/ruff/mypy tool sections from lesson 13
├── hello.py               ← lesson 01: reports the interpreter it ran on
├── enumerate_check.py     ← lesson 01: range-with-index against enumerate
├── aliasing.py            ← lesson 02: one list, two names; rebinds on ints
├── identity_check.py      ← lesson 02: equal is not identical
├── basket_default.py      ← lesson 02: the default that remembers, and its fix
├── copying_check.py       ← lesson 02: shallow shares, deep separates
├── string_cost.py         ← lesson 03: modelled copy count, += against join
├── scan_cost.py           ← lesson 03: counted list scan against a set probe
├── grouping.py            ← lesson 03: defaultdict grouping, Counter top two
├── dedupe_order.py        ← lesson 03: dedupe that keeps first-seen order
├── args_packing.py        ← lesson 04: every parameter kind, direct and unpacked
├── passing_trace.py       ← lesson 04: mutation seen, rebinding unseen
├── legb_trace.py          ← lesson 04: enclosing found, global and nonlocal fixes
├── closure_binding.py     ← lesson 04: captured variables, the late-binding fix
├── account.py             ← lesson 05: Account, plus the basket trap and its fix
├── money.py               ← lesson 05: repr, str, eq, hash, lt, add on Money
├── circle_point.py        ← lesson 05: property validation, frozen slotted Point
├── mro_walk.py            ← lesson 05: computed MRO, cooperative super() chain
├── iterator_trace.py      ← lesson 06: cursor, suspension and exhaustion trace
├── log_pipeline.py        ← lesson 06: streamed log pipeline over a temp file
├── running_totals.py      ← lesson 06 practice: lazy running totals
├── decorator_wrap.py      ← lesson 07: log_calls, wraps, the missing return
├── retry_with_args.py     ← lesson 07: a decorator factory with times=3
├── fib_cache.py           ← lesson 07: 177 plain calls against 11 misses
├── context_transaction.py ← lesson 07: commit, rollback, teardown, suppress
├── tax_runtime.py         ← lesson 08: wrong types reach the body
├── narrowing_check.py     ← lesson 08: is None and isinstance narrowing
├── protocol_closeable.py  ← lesson 08: structural Closeable, no inheritance
├── generic_and_friends.py ← lesson 08: first[T], Literal, TypedDict, NewType
├── eafp_race.py           ← lesson 09: modelled steps, real file behaviour
├── hierarchy_catch.py     ← lesson 09: subclass tests and sibling else
├── chained_error.py       ← lesson 09: from e against implicit context
├── custom_app_error.py    ← lesson 09: AppError base, field attribute
├── import_cache_check.py  ← lesson 10: search order, cache, guard
├── shadow_check.py        ← lesson 10: a local json.py wins, then goes
├── circular_demo.py       ← lesson 10: half-executed, then module import
├── relative_and_package.py ← lesson 10: src/, -m, the public face
├── pathlib_check.py       ← lesson 11: joins, mkdir, read, glob
├── datetime_utc.py        ← lesson 11: offsets exact, naive refused
├── json_roundtrip.py      ← lesson 11: round trip, refusal, default=str
├── secrets_vs_random.py   ← lesson 11: seed 42 repeats, tokens differ
├── gil_cpu_timing.py      ← lesson 12: arithmetic three ways, small chunks flip
├── waiting_overlap.py     ← lesson 12: four waits, overlapped two ways
├── async_blocking.py      ← lesson 12: blocked loop, then to_thread frees it
├── sign_words.py          ← lesson 13: describe, require_positive, announce
├── inventory.py           ← lesson 13: Stock with save and load
├── email_sender.py        ← lesson 13: the real sender that records
├── signup.py              ← lesson 13: imports send_email by value
├── tests/test_sign_words.py ← lesson 13: plain, parametrised, raises
├── tests/test_inventory.py  ← lesson 13: fixture, isolation, tmp_path
├── tests/test_signup.py     ← lesson 13: patch where used, after failing
├── tests/test_kit.py        ← lesson 13: capsys and the slow marker
├── runtime_sizes.py       ← lesson 14: 3.14 bytecode, 56/28, slots 48 vs 139
├── algorithm_first.py     ← lesson 14: list scan against set probe
├── fetch_waiting.py       ← lesson 14: serial simulated fetches, threaded
├── builtin_speed.py       ← lesson 14: join, comprehension, genexp correction, cache
├── vectorise_scores.py    ← lesson 14: NumPy pre-made against convert-every-run
├── file_modes.py          ← lesson 15: w truncates at open, x/a/r+ behaviours
├── encoding_check.py      ← lesson 15: utf-8, errors, newlines, csv bytes
├── streaming_files.py     ← lesson 15: tracemalloc peaks, chunked hash
├── atomic_write.py        ← lesson 15: naive REPL against atomic ORIGINAL
├── safe_paths.py          ← lesson 15: glob, resolve, traversal refused
├── regex_functions.py     ← lesson 16: search/match/fullmatch, findall ladder
├── log_parsing.py         ← lesson 16: compiled log fields, greedy/lazy
├── backtracking_guard.py  ← lesson 16: guarded growth, flat and possessive
├── without_regex.py       ← lesson 16: plain strings, csv module, json
├── async_fetchers.py      ← worked example 1: unawaited warning, three timings
├── structured_tasks.py    ← worked example 2: TaskGroup failure, semaphore peak 3
├── cancellation_timeouts.py ← worked example 3: timeouts, uncancel counts, shield
├── loop_freeze.py         ← worked example 4: blocking tick timestamps, to_thread
└── async_protocols.py     ← worked example 5: async for/with/generator on fakes
```

## Tradeoffs, limits and extensions
<!-- bite: c6e48a0a-bb91-4631-ac1b-7a05963289f4 -->

The model trades plumbing for scale: the function-colour problem — async only calls async — across every call path, plus the discipline of this whole lesson, in exchange for thousands of concurrent waits on one thread. `TaskGroup` spends a little ceremony to buy scoped lifetimes and honest `ExceptionGroup` reporting; `gather` remains the right tool only where its abandon-the-siblings failure mode is genuinely acceptable, or where `return_exceptions=True` results are inspected by type, every time. The measurements here carry their limits openly: simulated `asyncio.sleep` waits on one machine, Python 3.14.10, so the timelines are scheduling shapes rather than network truths — real latency varies, servers rate-limit, and the sane semaphore range of $20$–$100$ in the bounding section is reported practice, not an optimum derived here. Debug mode's slowdown, `aiofiles`' threadpool internals, and every real-client fragment (`httpx`, `asyncpg` and their kin) are likewise reported, not run. What closes the gap is the practice task's shape against a real endpoint you own, with the same three timings printed.

## Before moving on
<!-- bite: 90aff20c-95a2-49a2-b179-8979355ab3e8 -->

Fetchers overlap on purpose now, failures cancel their siblings instead of abandoning them, every wait carries a deadline, fan-outs peak where the semaphore says, and cancellation is handled with its books balanced — measured, with the waits labelled simulated throughout. The course turns from learning each mechanism to reproducing every trap on demand.

**Next:** [[languages/06-python/18-practice-exercises|18 — Practice Exercises]]. Eighteen exercises that reproduce the gotchas of [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/17-asyncio-in-depth|lesson 17]] — the blocked loop, the nested quantifier, the swallowed cancellation — instead of describing them.

## Related
<!-- bite: 6604f6f5-a815-4297-8640-a38d38ac279e -->

- [[languages/06-python/12-concurrency-and-the-gil|concurrency and the GIL]] — the prerequisite
- [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]] — asyncio in production
- [[os/10-io-models|I/O models]] — epoll, and what the loop sits on
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime models]] — the cross-language comparison

## About this lesson
<!-- bite: ba197921-8cb9-4da1-af8b-80cc05440832 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10), with all waits simulated `asyncio.sleep` values labelled in the code and no network touched — `async_fetchers.py` (caught `RuntimeWarning` for the never-awaited `fetch`; $1.004$s sequential against $0.252$s `gather` and $0.251$s `TaskGroup`, answers identical), `structured_tasks.py` (group failure in $0.051$s with both siblings cancelled and one `ValueError` in the group; default `gather` sibling finishing anyway; `return_exceptions` values `['ValueError', 'slow-ok']`; semaphore peak exactly $3$ in $0.203$s), `cancellation_timeouts.py` (both timeout forms `TimeoutError` at $0.101$s; `cancelling() = 1` in the handler, `task.cancelled()` true after re-raise, `CancelledError` not an `Exception` subclass; swallower completing with the count lingering at $1$, `uncancel()` returning $0$; shielded write finishing past cancellation), `loop_freeze.py` (`['blocker at 0.30s', 'tick at 0.30s']` blocking against `['tick at 0.05s', 'blocker at 0.31s']` via `to_thread`) and `async_protocols.py` (`async for [1, 2, 3]`, async-with enter/exit, async generator chunks, `debug=True` accepted). Companion experiments behind the text measured the nested-`asyncio.run` `RuntimeError`, the debug-mode slow-callback warning at $0.150$s, external cancellation inside `asyncio.timeout` reading `cancelling() = 1`, and an unbounded twelve-fetch peak of $12$. Fragments are labelled where they stand: the sequential/gather and `create_task` shapes, the timeout and cancellation sketches, the semaphore client call, and the protocol lines use your own names, clients and cursors.
- **Failed claims corrected in-text:** (1) "`create_task` starts instantly" — a created task is scheduled and runs at the loop's next switch, not this instant, and the lesson now says scheduled; (2) "a task nobody references can be garbage-collected mid-flight and vanish" — the documented weak-reference hazard stands, but dropped tasks awaiting sleeps and events *survived* in this lesson's experiments, held incidentally by pending callbacks, so the lesson presents survival as incidental rather than reproducing a vanishing; (3) the order of the two cancelled siblings in worked example 2's events swapped between runs during verification, so no order is promised. The `uncancel()`/`cancelling()` material is new against the original text, which made no claim about it: both methods were verified present and their semantics measured on 3.14.10 here (available since 3.11) before being taught.
- **Level:** Advanced. **Covers:** Tasks, gather, cancellation, timeouts and structured concurrency — the parts you need past a single `await`.
- **Reported, not run:** real network behaviour and server limits, `aiofiles`' threadpool internals, debug mode's overhead, the $20$–$100$ semaphore starting range, and all third-party async client behaviour in the fragments.

*Source: [reference] — from the asyncio documentation; roadmap.sh-cross-referenced.*

