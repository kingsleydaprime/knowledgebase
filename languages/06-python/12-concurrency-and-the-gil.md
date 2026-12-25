---
id: a42ea750-dbd8-45a8-b44c-d87ba1814ddc
---

# Concurrency and the GIL

**Concurrency is a program doing several things at once, and the GIL — the global interpreter lock — is the lock that, in standard CPython, lets only one thread run Python code at a time in a process.**

## Before you start
<!-- bite: a77d3747-621f-415a-a125-6f9146806b0a -->

You should be able to use a `with` block confidently from [[languages/06-python/07-decorators-and-context-managers|07 — Decorators and Context Managers]], catch the exceptions an executor hands back from [[languages/06-python/09-errors-and-exceptions|09 — Errors and Exceptions]], and find `threading`, `asyncio`, `multiprocessing` and `concurrent.futures` in the standard library tour in [[languages/06-python/11-the-standard-library|11 — The Standard Library]].

After this lesson you will be able to:

1. Say, from a measurement you ran, whether a workload is CPU-bound or waiting-bound, and which of the three models fits it.
2. Time the same chunks of arithmetic sequentially, in threads and in processes, and explain the ordering without guessing.
3. Predict what one blocking call does inside an event loop, and move that call to a thread with `asyncio.to_thread`.
4. State what PEP 703 changes, what it does not, and why no free-threaded timing from this machine is claimed.

## What concurrency and the GIL are
<!-- bite: aaaca41b-6e63-4c5f-ac72-090b50432e5f -->

[[languages/06-python/11-the-standard-library|Lesson 11]] ended its tour with a row pointing here: `threading`, `asyncio`, `multiprocessing`, `concurrent.futures`. What is that row really promising? A program that downloads many pages, or crunches a big dataset, spends its life in two different ways — some of it computing, some of it waiting for disks and networks. Concurrency is doing several pieces of that work at once. The GIL is the reason the obvious move — "just add threads" — speeds up only one of those two kinds of work, and the reason the other two models exist at all.

## Think of it like this
<!-- bite: 6751e098-06cb-4c76-aa29-e05334527f8c -->

Think of one coffee machine with several baristas. Only one person can pull a shot at a time, so the queue at the machine never moves faster than the machine. But while a shot is brewing, or beans are in the grinder, or milk is steaming, the barista waiting on it has let go of the machine — someone else can step up. And a second café across the road has its own machine entirely, working in parallel, at the cost of walking orders over to it.

**Where the analogy stops working.** The machine is handed over automatically every few thousandths of a second, with no queue and no asking, and "letting go" happens at precise points inside the interpreter — a thread waiting on a socket releases the lock, a thread doing arithmetic does not. The second café is not a metaphor problem either: walking orders is really pickling arguments and results, and it costs real time on every trip.

## Where we stopped
<!-- bite: 66aed5df-0297-4b11-ae06-b4cdb3cb9c70 -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/11-the-standard-library|lesson 11]], ending with `pathlib_check.py`, `datetime_utc.py`, `json_roundtrip.py` and `secrets_vs_random.py`. Everything in the folder so far has run one thing at a time, in one interpreter. This lesson adds three scripts that time the three models against each other: arithmetic chunks, waiting tasks, and one event loop with a blocking call in it.

## Terms used in this lesson
<!-- bite: ca75b059-709a-4b62-b85a-252431c44316 -->

1. **Thread**: A line of execution inside a process. Threads in one process share the same memory, so they can see each other's objects directly — and corrupt each other's work.
2. **Process**: A program with its own memory and its own interpreter. Processes share nothing by default; data moves between them by pickling.
3. **GIL (global interpreter lock)**: The single lock in standard CPython that must be held to execute Python bytecode. One thread per process holds it at a time.
4. **CPU-bound work**: Work limited by how fast the processor can compute — arithmetic, loops over data already in memory. Adding cores only helps if the work can actually run on them in parallel.
5. **Waiting-bound work**: Work limited by waiting for something outside the processor — a network reply, a disk read, a `time.sleep`. This is also called I/O-bound work, where I/O means input/output: reading, writing and moving data.
## Terms used in this lesson: switching and the pool
<!-- bite: 9be04e70-31c4-43a6-8bf7-de29595ab465 -->

6. **Event loop and `await`**: The scheduler inside `asyncio`. `await` marks a point where a coroutine may suspend and the loop runs something else instead — switching by cooperation, not by pre-emption.
7. **Executor**: A pool object from `concurrent.futures` that owns worker threads or processes and hands out futures for their results. `ThreadPoolExecutor` and `ProcessPoolExecutor` are the two you will use.
8. **Pickling and IPC**: Pickling turns an object into bytes so it can cross a process boundary. IPC (inter-process communication) is the machinery — pipes, sockets, shared memory — that carries those bytes between processes.
9. **Free-threaded build**: A CPython built without the GIL, from PEP 703 (Python Enhancement Proposal: a numbered design document that changes the language). It is a separate build, not a switch in the standard one.

## The lock, and why it is there
<!-- bite: 5108e56d-65f6-4f72-bcd3-134a502ccaba -->

CPython has a **Global Interpreter Lock**: a single mutex that must be held to execute Python bytecode. **Only one thread runs Python code at a time, per process**, no matter how many cores you have.

**Why it exists:** CPython manages memory by reference counting, and every object's refcount changes constantly. Making each update atomic or individually locked would be slow and error-prone. One global lock made the interpreter simple, fast for single-threaded code, and C extensions easy to write safely. It was the right call in 1992 and an increasingly awkward one since. The lock is handed between runnable threads on a timer — `sys.getswitchinterval()` reports this machine's default:

```python
import sys

print(sys.getswitchinterval())
```

## The lock: the handover timer
<!-- bite: 3f4eee27-2d4c-4f0c-83e3-9293a101d43f -->

It prints $0.005$: five thousandths of a second between forced handovers, when threads are runnable. It is not the whole story — a thread that waits also lets go early, which is the next section's whole trick.

**Done when** you can finish the sentence "only one thread runs Python code at a time, per ___" and name the timer that hands the lock over.

## The lock: what going away during a wait buys you
<!-- bite: 035fca37-6229-4f5b-8b54-2469b48eb2c0 -->

The distinction to carry is this one:

- **CPU-bound work gets no speedup from threads.** Threads doing arithmetic on four cores run at roughly one core's throughput, plus contention — worked example 1 measures exactly that.
- **Waiting-bound work is barely affected.** **The GIL is released during I/O** — file reads, network calls, `time.sleep`. A thread waiting on a socket is not holding the lock, so another thread runs instead.

So the shape is: threads are useless for computation and excellent for waiting.

**It is also released by well-behaved C extensions.** NumPy releases the GIL around its heavy array operations, which is why NumPy-based code *does* scale across threads. "Python can't do parallel computation" is false; "*pure* Python can't" is true. That release is reported behaviour of those libraries, not something measured in this lesson — [[languages/06-python/14-performance-and-the-runtime|lesson 14]] measures the NumPy side of it single-threaded.

**Done when** you can classify a loop of arithmetic and a `time.sleep` call into the two kinds above, and say which one threads help.

## Seeing the handover
<!-- bite: cfdf1066-f1fc-4594-96e7-ca6a9bb6de09 -->

The handover in one picture: A runs, the interval passes, B runs, and B releases early when it waits.

![The GIL handed between two threads: thread A holds the lock and runs alone, the switch interval passes and the lock hands to thread B, B waiting on IO releases the lock early, and only one thread runs Python code at a time however many cores the machine has](images/py-gil-handoff.svg)

That timeline is a labelled model — the slice order is drawn, not observed — but the two facts it rests on were checked on this machine before drawing: the switch interval is $0.005$ seconds and this default build reports the GIL enabled. What the picture cannot show is *where* inside a thread the lock is let go; that is exactly what the waiting measurements below expose.

## The three models
<!-- bite: 1e264cb4-a179-446e-b1fa-9d89a54c17e1 -->

Three ways of doing several things at once, each paying a different price:

| | **`threading`** | **`asyncio`** | **`multiprocessing`** |
|---|---|---|---|
| Parallel Python? | **No** (GIL) | No — one thread | **Yes** — separate interpreters |
| Good for | Blocking I/O | **Many** concurrent I/O ops | CPU-bound work |
| Switching | Pre-emptive, by the OS | **Cooperative**, at `await` | OS processes |
| Cost each | ~MBs of stack | ~KBs per task, labelled approximate | ~10s of MB + startup |
| Practical scale | hundreds | **tens of thousands** | one per core |
| Sharing data | Shared memory + locks | Shared, single-threaded | **IPC / pickling** |
| Hard part | Race conditions | One blocking call ruins it | Serialisation cost |

The costs in the middle rows are reported orders of magnitude, not measurements from this lesson; the startup cost of processes is measured in worked example 1, where it is anything but negligible.

## The three models: threads, for waiting with libraries you already have
<!-- bite: fed1598a-c053-4be5-a9a0-6820aa1fabe3 -->

For blocking I/O with an existing synchronous library. Simple to bolt on; you inherit every classic concurrency bug — races, deadlocks, and shared mutable state → [[os/06-concurrency-primitives|concurrency primitives]].

Fragment — `fetch_url` and `urls` stand for yours, and the shape is the lesson:

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=10) as ex:
    results = list(ex.map(fetch_url, urls))
```

**Use `concurrent.futures` rather than raw threads.** The pool handles lifecycle, and exceptions surface when you read the result instead of vanishing into a dead thread. Worked example 2 runs this shape complete, on waiting tasks.

## The three models: asyncio, for waiting at scale
<!-- bite: f1e82787-38c0-46a0-938b-303e36f15ec6 -->

Cooperative concurrency on one thread, via an event loop. Fragment — `httpx` is a third-party async HTTP client, named because the model needs async libraries end to end:

```python
import asyncio

import httpx


async def fetch(client, url):
    r = await client.get(url)
    return r.text


async def main(urls):
    async with httpx.AsyncClient() as client:
        return await asyncio.gather(*(fetch(client, u) for u in urls))


asyncio.run(main(urls))
```

## The three models: asyncio, what the switch buys
<!-- bite: d03fa42e-26cc-4334-a7f5-4326d1b83622 -->

`await` marks a point where this coroutine may suspend and the loop runs something else. Because switches happen only at `await`, **you can reason about atomicity between them** — a real simplification over threads. One trap in the shape above is worth naming before you copy it anywhere: `asyncio.run` takes a coroutine, so the `gather` call lives inside an `async def main`. Writing `asyncio.run(asyncio.gather(...))` instead creates the coroutines outside any running loop, and on Python 3.14 here that fails with `RuntimeError: There is no current event loop in thread 'MainThread'` — caught by running a first draft of worked example 2 exactly that way.

## The three models: the blocking-call failure
<!-- bite: b0eec515-8e10-4986-89b0-54f8a89e529d -->

**The failure mode, and it is the one that bites everyone:**

```python
async def handler():
    data = requests.get(url)        # ✗ BLOCKING — freezes the ENTIRE event loop
    time.sleep(1)                   # ✗ same
```

One synchronous call stops every other task in the process. Async is all-or-nothing per call path: you need `httpx`/`aiohttp` not `requests`, `asyncpg`/async SQLAlchemy not `psycopg2`, `asyncio.sleep` not `time.sleep`. **This "function colour" problem — async functions can only be awaited by async functions — is the genuine cost of the model.**

If you must call something blocking, hand it to a thread and await that:

```python
async def handler():
    await asyncio.to_thread(blocking_function, arg)      # 3.9+
```

Fragment — `blocking_function` stands for yours. Worked example 3 runs it complete and shows the tick that gets unfrozen.

## The three models: processes, for real parallelism
<!-- bite: 108c9dcd-4de9-4794-9ee7-2690128b0fb9 -->

Separate processes, separate interpreters, **real parallelism**. Fragment — `heavy_computation` and `chunks` stand for yours:

```python
from concurrent.futures import ProcessPoolExecutor

with ProcessPoolExecutor() as ex:
    results = list(ex.map(heavy_computation, chunks))
```

The costs are real: arguments and results are **pickled** across the boundary (so they must be picklable, and large data is expensive to move), startup is tens of milliseconds, and nothing is shared by default.

**The rule: the work per task must dwarf the serialisation cost.** Parallelising something cheap across processes is reliably slower than doing it in one — worked example 1 puts a price on both sides of that rule.

**Done when** you can say which row of the three-models table each of `ThreadPoolExecutor.map`, `asyncio.gather` and `ProcessPoolExecutor.map` belongs to, and what each one costs per unit of work.

## Worked example 1: arithmetic, three ways round
<!-- bite: 2dbbd1da-661f-4f78-ab0b-f9c8136348ca -->

Save as `gil_cpu_timing.py` in `python-course/` and run it. Predict the ordering of the three big timings before you run:

```python
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor


def cpu_chunk(n):
    total = 0
    for i in range(n):
        total += i * i
    return total


def timed(label, run):
    start = time.perf_counter()
    result = run()
    print(f"{label}: {time.perf_counter() - start:.3f}s")
    return result


if __name__ == "__main__":
    big = [2_000_000] * 4
    expected = [cpu_chunk(n) for n in big[:1]] * 4

    sequential = timed("sequential  ", lambda: [cpu_chunk(n) for n in big])
    threaded = timed("4 threads   ", lambda: list(ThreadPoolExecutor(4).map(cpu_chunk, big)))
    processed = timed("4 processes ", lambda: list(ProcessPoolExecutor(4).map(cpu_chunk, big)))
    print("all three agree:", sequential == threaded == processed == expected)

    small = [2_000] * 40
    timed("small sequential", lambda: [cpu_chunk(n) for n in small])
    timed("small processes ", lambda: list(ProcessPoolExecutor(4).map(cpu_chunk, small)))
```

One run on this machine (Python 3.14.10, 8 cores) printed $1.022$s sequential, $1.880$s threaded, $0.497$s processed, and all three agreed. Read the ratios, not the decimals: processes took a little under half the sequential time, threads took *more* than sequential. Repeated runs here moved the sequential time between about $0.95$s and $1.62$s and the threaded time between roughly equal to sequential and about twice it — never anywhere near the $4\times$ a four-core speedup would need, and never near the processes bar. The small chunks flip the process result entirely: $0.007$s sequential against $0.040$s in processes, startup and pickling swamping $2{,}000$ iterations of real work each.

**Done when** your run shows processes under the sequential time for the big chunks, threads nowhere near the processes time, and processes *over* the sequential time for the small ones — and you can say which cost caused each of the three.

## Seeing the measured bars
<!-- bite: 3c2f6389-a2c2-4271-b3f2-3bece3d2bbf8 -->

That run, drawn. The bar lengths and labels are the seconds of the run that drew the picture — the diagram script re-measures and asserts the ordering before it draws, so treat the picture as a fresh measurement each time it is regenerated, not as a copy of the numbers above.

![Measured CPU bars: sequential and four threads bars are long, the four processes bar is well under half of either, with seconds labelled from the run that drew the picture on an 8 core machine](images/py-measured-speedup.svg)

## Worked example 2: waiting, three ways round
<!-- bite: e6bba3fc-3d64-4fc2-b810-0a49b1465f91 -->

Save as `waiting_overlap.py` in `python-course/` and run it. `time.sleep` and `asyncio.sleep` stand in for waiting on I/O — no network is touched, and that is deliberate: the lock behaviour is the thing being measured.

```python
import asyncio
import time
from concurrent.futures import ThreadPoolExecutor


def wait_then_double(x):
    time.sleep(0.25)          # stands in for waiting on I/O: the GIL is released
    return x * 2


async def all_async(values):
    return await asyncio.gather(*(wait_async(x) for x in values))


async def wait_async(x):
    await asyncio.sleep(0.25)  # the event loop can run other tasks meanwhile
    return x * 2


def timed(label, run):
    start = time.perf_counter()
    result = run()
    print(f"{label}: {time.perf_counter() - start:.3f}s -> {result}")
    return result


if __name__ == "__main__":
    values = [1, 2, 3, 4]
    timed("sequential      ", lambda: [wait_then_double(x) for x in values])
    timed("4 threads       ", lambda: list(ThreadPoolExecutor(4).map(wait_then_double, values)))
    timed("asyncio gather  ", lambda: asyncio.run(all_async(values)))
```

Four waits of $0.25$s run one at a time take $1.001$s; overlapped four ways they take $0.254$s in threads and $0.252$s under `asyncio.gather`, and the answers are identical. The sleep is the workload — swap it for a socket read and the shape is the same, which is why this is worth measuring once, slowly, instead of discovering it against a live server.

**Done when** your sequential time is about $4 \times 0.25$s and both overlapped times are about $0.25$s, and you can say which release — the GIL during `time.sleep`, or the `await` during `asyncio.sleep` — did the work in each case.

## Worked example 3: one blocking call freezes the loop
<!-- bite: 8c630652-fee1-4ab1-ad3b-9ae09d3cdf95 -->

Save as `async_blocking.py` in `python-course/` and run it. Predict the order of the two events in each list before you run:

```python
import asyncio
import time


async def run(blocking):
    events = []

    async def tick():
        await asyncio.sleep(0.05)
        events.append("tick after 0.05s")

    async def blocker():
        if blocking:
            time.sleep(0.30)                       # blocks the whole loop
            events.append("blocker after 0.30s")
        else:
            await asyncio.to_thread(time.sleep, 0.30)
            events.append("blocker after 0.30s")

    await asyncio.gather(tick(), blocker())
    return events


if __name__ == "__main__":
    print("blocking call:   ", asyncio.run(run(blocking=True)))
    print("via to_thread:   ", asyncio.run(run(blocking=False)))
```

The output is exact, not a snapshot: `['blocker after 0.30s', 'tick after 0.05s']` for the blocking version — the tick that asked for $0.05$s could not even record itself until the $0.30$s sleep finished, because the loop itself was asleep inside `time.sleep` — and `['tick after 0.05s', 'blocker after 0.30s']` via `to_thread`, where the blocking call happens on a thread and the loop stays free to notice the tick.

**Done when** you can predict both lists before running, and name the one line you would change in a real handler that called a synchronous library by accident.

## Choosing
<!-- bite: dacc2bc9-5231-4219-9cc1-f9633de69dc4 -->

**Is the work CPU-bound?**
→ Yes: `multiprocessing`. Or NumPy/Polars, which release the GIL. Or push the hot part into C/Rust → [[languages/06-python/14-performance-and-the-runtime|14 — Performance and the Runtime]]
→ No, it's I/O:
- **Thousands of concurrent operations** → `asyncio`
- **A few dozen, with existing sync libraries** → `ThreadPoolExecutor`
- **A framework already chose** → follow it. FastAPI is async, Django is (mostly) sync

**And check first that you need concurrency at all.** A great deal of "we need async" is a database query missing an index. Worked examples 1 and 2 are the check made concrete: before choosing, find out whether your time is arithmetic or waiting, because the two kinds want opposite tools.

## The GIL is going away
<!-- bite: a1b0b60f-264f-4b34-8a05-4a0c7f650a59 -->

**PEP 703** was accepted, and Python 3.13 ships an **experimental free-threaded build** with no GIL. Python 3.14 continues that work toward it being officially supported, with the two builds coexisting for years.

That paragraph is reported from PEP 703 and the release notes, **not run here**: in the environment used to verify this lesson the default `python3` is Python 3.14.10, `sys._is_gil_enabled()` reports `True`, and no free-threaded interpreter (`python3.14t`) was available to run. So no free-threaded timing is claimed anywhere in this lesson — when you have that build, worked example 1 is the script to rerun on it.

## The GIL is going away: what changes, what does not
<!-- bite: e1497966-83d6-40aa-aa67-74b3ec36d156 -->

The trade is honest: removing the GIL costs single-threaded performance (finer-grained locking isn't free) and requires C extensions to be updated for thread safety. The whole ecosystem has to move.

**What it changes:** `threading` becomes genuinely parallel for CPU-bound Python, and the multiprocessing tax disappears for a large class of work. **What it doesn't:** every race condition threads have always had is still there, and now they actually happen. → [[os/06-concurrency-primitives|concurrency primitives]] and [[computer-architecture/12-multicore-and-memory-models|memory models]] stop being optional reading.

For now: assume the GIL, treat free-threading as something to track rather than deploy.

**Done when** you can say, without looking, which build was actually run in this lesson and which one was only reported.

## The Python in this lesson
<!-- bite: bfb14d34-c518-4a79-b3b7-56ff9e432380 -->

1. **`sys.getswitchinterval()`**: Seconds between forced GIL handovers — $0.005$ by default here. A thread that waits releases the lock early instead of waiting for the timer.
2. **`ThreadPoolExecutor.map(fn, items)`**: Runs `fn` over the items on worker threads, results in input order, exceptions raised when the result is read. The wrapper for blocking I/O with libraries you already have.
3. **`asyncio.gather(*(coro))`**: Awaits several coroutines concurrently on one loop. The coroutines must be created inside the running loop — wrap them in an `async def` and hand that coroutine to `asyncio.run`.
4. **`asyncio.to_thread(fn, arg)`**: Runs a blocking call on a thread and awaits its completion, keeping the loop free. The escape hatch for one synchronous call on an async path.
5. **`ProcessPoolExecutor.map(fn, chunks)`**: Runs `fn` in separate interpreters; arguments and results are pickled. Pays only when the work per task dwarfs startup and serialisation.

## Common pitfalls and traps
<!-- bite: 46c4cbb1-8175-4864-9e2a-b6f23747c268 -->

1. **Threads for arithmetic.** Four threads on four cores still run Python code one at a time. Worked example 1 measured threads at roughly sequential speed or worse, and processes at under half — that gap is the GIL, not a tuning problem.
2. **Processes for tiny tasks.** Startup and pickling are charged per pool and per task. Forty chunks of $2{,}000$ iterations ran about five times slower in processes than sequentially on this machine. Size the chunks to dwarf the serialisation.
## Common pitfalls and traps: the loop-freezing ones
<!-- bite: d3bf05ad-3318-47c1-aa38-bcaa5fd4bab1 -->

3. **One blocking call in async code.** `time.sleep`, `requests.get`, a synchronous database driver — any of them stops the entire event loop, and every other task waits behind it. Worked example 3 shows the tick that asked for $0.05$s recording itself after a $0.30$s block.
4. **`asyncio.run(asyncio.gather(...))`.** The coroutines are created with no running loop, and Python 3.14 here refuses with `RuntimeError`. Put the `gather` inside an `async def` and run that.
5. **Shared mutable state across threads.** Threads share memory, so a list appended from four workers is a race, not a queue. Pools hand results back through futures precisely so you do not have to share.
6. **Believing free-threading numbers you did not run.** PEP 703 is accepted and the build exists, but until you have run worked example 1 on a free-threaded interpreter, every free-threaded speedup you repeat is somebody else's machine.

## Check your understanding
<!-- bite: 3b92686b-ca3f-4d4b-97ab-80ba278ce87d -->

Try each one before you open the answer.

1. <!-- q: mcq id="8a1a58bd" -->
   Four threads run pure-Python arithmetic on a four-core machine. What speedup should you expect?

   - [ ] About $4\times$, one chunk per core
   - [x] Roughly none — only one thread runs Python code at a time
   - [ ] About $2\times$, from switching during arithmetic

   <details><summary>Answer</summary>

   Roughly none. The GIL lets one thread execute bytecode at a time per process, so the four chunks queue for the same lock — measured in worked example 1 at about sequential speed or slower.

   </details>

2. <!-- q: exact id="34defe31" answer="0.005" -->
   `sys.getswitchinterval()` on this machine returns what, in seconds?

   <details><summary>Answer</summary>

   $0.005$ seconds — the default interval between forced handovers of the GIL between runnable threads. A thread waiting on I/O releases the lock early rather than holding it for the interval.

   </details>

3. <!-- q: mcq id="1cbb4e20" -->
   A task spends its time waiting on network replies, and you have thousands of them open at once, with async libraries available. Which model fits?

   - [ ] `ProcessPoolExecutor`, one process per reply
   - [x] `asyncio`, many coroutines on one event loop
   - [ ] Sequential code, because waiting cannot overlap

   <details><summary>Answer</summary>

   `asyncio`. Waiting-bound work at thousands of concurrent operations is its row of the table: one thread, cooperative switching at `await`, a task costing kilobytes rather than a thread stack or a process.

   </details>

4. <!-- q: gap id="8ea101e7" answers="to_thread" -->
   A blocking synchronous call must run on an async path without freezing the loop. `await asyncio.___(blocking_function, arg)` hands it to a thread.

   <details><summary>Answer</summary>

   `asyncio.to_thread`. The call runs on a worker thread and the loop stays free — worked example 3 shows a $0.05$s tick recording on time once the $0.30$s sleep moves there.

   </details>

5. <!-- q: open id="b5c2ff88" -->
   A colleague adds a thread pool to speed up a pure-Python report generator and reports it got slightly slower. Explain why, naming the lock and the kind of work.

   <details><summary>Answer</summary>

   The work is CPU-bound, and threads in one process share the GIL, so only one thread executes bytecode at a time however many cores are free. The pool adds switching and contention on top of roughly one core's throughput — slightly slower is the expected outcome. Processes, or a GIL-releasing library, are the parallel shapes.

   </details>

6. <!-- q: mcq id="996fee30" -->
   What was actually run on the machine used to verify this lesson, regarding free-threading?

   - [x] The default Python 3.14.10 build, reporting the GIL enabled; no free-threaded build was available
   - [ ] A free-threaded 3.14 build, which threaded arithmetic $4\times$ faster
   - [ ] Both builds, with the free-threaded timings averaged in

   <details><summary>Answer</summary>

   Only the default build. `sys._is_gil_enabled()` reported `True` and no `python3.14t` was present, so PEP 703 is reported from its documents and no free-threaded number is claimed.

   </details>

## Check your understanding: worked problems
<!-- bite: 3767ebee-cf46-454a-b0b8-eb427482683e -->

1. <!-- q: exact id="ba3279a3" answer="2.06" sigfigs="3" -->
   Worked example 1's snapshot run took $1.022$s sequentially and $0.497$s in four processes. How many times faster were the processes, sequentially divided by processes, to three significant figures?

   <details><summary>Answer</summary>

   Speedup $= \dfrac{\text{sequential time}}{\text{process time}}$.

   $\text{speedup} = \dfrac{1.022}{0.497}$ (put the values in)

   $\text{speedup} \approx 2.06$ (divide)

   About $2.06\times$ on that run — under half the sequential time, from four workers on eight cores, with startup included.

   </details>

2. <!-- q: exact id="6c554a4b" answer="4" -->
   Four waits of $0.25$s each run sequentially in worked example 2. Ignoring overhead, how many seconds does the sequential version take?

   <details><summary>Answer</summary>

   $\text{sequential} = 4 \times 0.25$ (four waits, one after another)

   $\text{sequential} = 1.00$ (multiply)

   $1.00$s — which is what the overlapped versions then beat by running the waits together, finishing in about $0.25$s.

   </details>

3. <!-- q: exact id="8f811dfc" answer="5.7" sigfigs="2" -->
   The small chunks ran $0.007$s sequentially and $0.040$s in processes. Processes took how many times the sequential time, to two significant figures?

   <details><summary>Answer</summary>

   $\text{ratio} = \dfrac{0.040}{0.007}$ (put the values in)

   $\text{ratio} \approx 5.7$ (divide)

   About $5.7\times$ as long. At $2{,}000$ iterations a chunk, startup and pickling cost more than the arithmetic they were parallelising.

   </details>

4. <!-- q: open id="25d08bfe" -->
   A $0.05$s tick and a $0.30$s `time.sleep` blocker run under `asyncio.gather`, blocker first in the source. Predict the event order with the blocker inline, then with the blocker moved to `asyncio.to_thread`, and say what each order proves.

   <details><summary>Answer</summary>

   Inline: blocker records first, tick second — the loop was blocked inside `time.sleep`, so the tick could not run at $0.05$s at all. Via `to_thread`: tick first, blocker second — the sleep happened on a thread, the loop stayed free, and the tick fired on schedule. The first order proves one blocking call freezes every task; the second proves the escape hatch works.

   </details>

## Practice — independent task
<!-- bite: 43823811-7b3a-4767-8ab7-a79f606ea953 -->

In your own `python-course/` folder, write `choose_model.py`:

1. On chunks of arithmetic sized to take about a second each sequentially (tune the size until it does), time sequential, `ThreadPoolExecutor` and `ProcessPoolExecutor`, and print the three times with the results asserted equal.
2. On ten waits of $0.10$s, time sequential, threads and `asyncio.gather`, and print the three times.
3. Print one line per workload naming the model your measurements picked, and why, in terms of arithmetic against waiting.

**Done when** the arithmetic table shows processes clearly under sequential and threads nowhere near processes, the waiting table shows both overlapped versions near a single wait's length, and your two print-outs name the model each table actually measured — on your machine, not this lesson's.

## Your project so far
<!-- bite: 63236850-542f-441c-9e86-ca2e5b93ca49 -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges: the floor version and the packages accepted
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
├── gil_cpu_timing.py      ← worked example 1: arithmetic three ways, small chunks flip
├── waiting_overlap.py     ← worked example 2: four waits, overlapped two ways
└── async_blocking.py      ← worked example 3: blocked loop, then to_thread frees it
```

## Tradeoffs, limits and extensions
<!-- bite: a6e608f7-4ff0-4fd3-91d5-bb0fff4c70fb -->

Each model trades a different currency. Threads cost you reasoning — shared memory, races, the GIL's ceiling on arithmetic — and buy you the simplest possible waiting overlap with the libraries you already have. `asyncio` costs you the function-colour problem everywhere on the call path and buys you thousands of concurrent waits cheaply, with atomicity between `await`s as a consolation. Processes cost you startup, pickling and per-chunk overhead and buy you the only true parallelism pure Python has today. The honest limits of the measurements here are just as load-bearing: one machine, eight cores, synthetic waits instead of sockets, and no free-threaded build run at all — the tables are shapes to re-measure on your workload, not constants to quote. [[languages/06-python/14-performance-and-the-runtime|Lesson 14]] picks up the other half of the speed question: what to do when the answer is neither a pool nor a process, but the code itself.

## Before moving on
<!-- bite: b9ab9367-1ce8-4ab3-a2ff-abc94bec369f -->

Arithmetic wants processes, waiting wants threads or a loop, and one blocking call can freeze the loop entirely: the three models are now measured facts in your folder instead of a table someone asserted. The code that runs all this is still unchecked by anything except your eyes — every rename a gamble, every fix a hope.

**Next:** [[languages/06-python/13-testing-and-tooling|13 — Testing and Tooling]]. The safety net that makes a dynamic language changeable, and the tools that run it on every save.

## Related
<!-- bite: ca47b401-eab1-4d60-9937-a3654193d109 -->
- [[os/02-processes-and-threads|processes and threads]] — what's underneath
- [[os/06-concurrency-primitives|concurrency primitives]] — locks, and why they're hard
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime and concurrency models]] — the cross-language comparison
- [[languages/02-go/06-goroutines-and-channels|goroutines]] — the model Python doesn't have

## About this lesson
<!-- bite: 070af8df-cde7-4423-a37a-921bdf55e9a8 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10, 8 cores) using only the standard library — `gil_cpu_timing.py` (snapshot sequential $1.022$s, threads $1.880$s, processes $0.497$s; small chunks $0.007$s against $0.040$s; repeated runs moved sequential and threaded times around without changing the ordering against processes), `waiting_overlap.py` ($1.001$s sequential, $0.254$s threaded, $0.252$s asyncio) and `async_blocking.py` (both event orders exact). The switch-interval line printed $0.005$. Fragments are labelled where they stand: the `fetch_url` pool shape, the `httpx` handler shape, the blocking-call sketch and the `ProcessPoolExecutor` sketch use your own names. One draft bug was caught by running it: `asyncio.run(asyncio.gather(...))` raises `RuntimeError` on 3.14 here, and worked example 2 wraps the `gather` in an `async def` instead.
- **Free-threaded, reported not run:** `sys._is_gil_enabled()` returned `True` on this default build and no free-threaded interpreter was available, so PEP 703 and every free-threading consequence above come from the PEP and release notes, not from a measurement. `multiprocessing` here is measured at pool-of-four scale, not at production scale; NumPy's GIL release is likewise reported, not measured in this lesson.
- **Level:** Advanced. Why threads don't speed up computation, when they still help enormously, and how to choose between threading, asyncio and multiprocessing.

*Source: [reference] — from CPython documentation, PEP 703, and the `asyncio`/`multiprocessing` docs.*
