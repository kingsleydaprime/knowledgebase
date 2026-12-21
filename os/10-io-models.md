---
id: 230aab27-6ae0-4934-a809-58924c6db53f
---

# I/O Models

**I/O, short for input and output, is a program reading or writing data outside itself, such as from the network or a disk, and an I/O model is the way it waits for that data.**

## What an I/O model is
<!-- bite: e019911c-effd-4040-8e72-0dbda92bef28 -->

What does a program do while it waits for data? A chat server may have thousands of connections open, each waiting for messages.

## The five models
<!-- bite: 99593380-9403-4f44-a867-0afa6c00ad60 -->

The classic taxonomy, and the thing to notice is what each does during the two phases of an I/O operation: **waiting for data** and **copying it**.

| Model | Waiting | Copying |
|---|---|---|
| **Blocking** | blocked | blocked |
| **Non-blocking (polling)** | returns `EAGAIN`, you retry | blocked |
| **I/O multiplexing** (`select`/`epoll`) | blocked in `epoll_wait` | blocked |
| **Signal-driven** | not blocked | blocked |
| **Asynchronous** (`io_uring`, AIO) | not blocked | **not blocked** |

Only the last is *truly* asynchronous by POSIX's definition: the kernel does the copy too and tells you when everything is finished. `epoll` is **readiness notification** — it tells you that a read *would* succeed, and you still perform it.

That distinction is why `io_uring` is genuinely different rather than a faster `epoll`.

## Blocking
<!-- bite: 74223d6b-fde5-446b-85ed-0e3197e677f0 -->

```c
ssize_t n = read(fd, buf, size);      // returns when data is ready. Thread sleeps.
```

Simple, and correct. The thread is descheduled and costs nothing while waiting — the problem is that **you need a thread per concurrent operation.**

At 10,000 connections that's 10,000 threads: ~80GB of virtual stack, ~100MB of kernel structures, and a scheduler spending more time context-switching than working. That's **C10K**, and the reason everything below exists. → [[os/02-processes-and-threads|Processes and Threads]]

## Non-blocking
<!-- bite: 442b27b2-2be6-49b9-997f-81ca7754de50 -->

```c
fcntl(fd, F_SETFL, flags | O_NONBLOCK);

ssize_t n = read(fd, buf, size);
if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
    // no data right now — NOT an error
}
```

The call returns immediately either way. Polling every descriptor in a loop is **CPU-burning and pointless** — but non-blocking mode is a prerequisite for everything that follows, because readiness notification is a statement about the past and the data may be gone by the time you read.

## Multiplexing: `select` → `poll` → `epoll`
<!-- bite: aa4f7db8-45eb-4672-a7cf-49b53073b599 -->

**`select`** — the original. Pass a bitmask of descriptors, block until one is ready.

```c
select(nfds, &readfds, &writefds, &exceptfds, &timeout);
```

Two fatal flaws: **`FD_SETSIZE` is 1024**, hard-coded, and it's **O(n)** — the kernel scans every descriptor on every call, and you rescan to find which fired. It also destroys the fd sets, so you rebuild them each iteration.

**`poll`** — removes the 1024 limit with an array instead of a bitmask. Still O(n): you pass the entire array every call, and the kernel walks all of it.

**`epoll`** — the fix, and the reason Linux servers scale:

```c
int ep = epoll_create1(0);

struct epoll_event ev = { .events = EPOLLIN, .data.ptr = conn };
epoll_ctl(ep, EPOLL_CTL_ADD, fd, &ev);            // register ONCE

struct epoll_event events[MAX];
int n = epoll_wait(ep, events, MAX, -1);           // returns ONLY ready fds
for (int i = 0; i < n; i++) handle(events[i].data.ptr);
```

**The interest set lives in the kernel.** You register a descriptor once; `epoll_wait` returns only what's ready. That's **O(ready)**, not O(total) — 100,000 idle connections cost nothing per call.

BSD's `kqueue` is the equivalent, and arguably a better design (it handles files, signals, timers and process events uniformly). Windows has IOCP, which is completion-based like `io_uring`.

### Level vs edge triggered

```c
ev.events = EPOLLIN;              // level: notified WHILE data remains
ev.events = EPOLLIN | EPOLLET;    // edge: notified once per ARRIVAL
```

**Edge-triggered requires draining to `EAGAIN`:**

```c
for (;;) {
    ssize_t n = read(fd, buf, sizeof buf);
    if (n < 0 && errno == EAGAIN) break;      // NOW you're done
    if (n <= 0) { close_conn(c); return; }
    consume(c, buf, n);
}
```

Miss that and the remaining bytes sit in the buffer forever with no further notification — a hung connection that looks like a bug in your protocol handling. Edge-triggered is fewer syscalls and less forgiving. **Start level-triggered.** → [[backend/frameworks/c-sockets/02-the-core-backend/002-the-accept-loop-and-event-loops|The Accept Loop]]

### The thundering herd

Multiple threads in `epoll_wait` on the same listening socket all wake on one connection; one wins, the rest go back to sleep having done nothing.

Fixes: `EPOLLEXCLUSIVE` (wake only one), or `SO_REUSEPORT` — each thread gets its own listening socket and the kernel load-balances. `SO_REUSEPORT` is nginx's approach and the cleaner one.

## `io_uring`
<!-- bite: b5acf22c-8353-4f3b-a594-1b814fd92e64 -->

The genuinely new thing (Linux 5.1, 2019), and the first Linux interface that's properly asynchronous.

**Two shared ring buffers, mapped between kernel and user space:**

```text
SUBMISSION QUEUE   →  you write operation descriptions here
COMPLETION QUEUE   ←  the kernel writes results here
```

```c
struct io_uring ring;
io_uring_queue_init(256, &ring, 0);

struct io_uring_sqe *sqe = io_uring_get_sqe(&ring);
io_uring_prep_read(sqe, fd, buf, len, offset);
io_uring_sqe_set_data(sqe, conn);
io_uring_submit(&ring);                        // ONE syscall — can submit MANY operations

struct io_uring_cqe *cqe;
io_uring_wait_cqe(&ring, &cqe);                // the read is ALREADY DONE
```

What's different:

**Batching.** Submit dozens of operations in one syscall. With `IORING_SETUP_SQPOLL`, a kernel thread polls the queue and you make **zero syscalls** in steady state.

**Real completion.** The data is in your buffer when you're notified. No second `read` call.

**It works on regular files.** `epoll` doesn't — a regular file is always "ready", so buffered file I/O had no async story at all before this. That's a large gap it closes.

**Everything, not just I/O.** `openat`, `accept`, `statx`, `send`, `recv`, `fsync`, timeouts, and chained operations (`IOSQE_IO_LINK`) where the next runs only if the previous succeeded.

The costs: **Linux 5.1+ only** (5.6+ realistically, 6.x for the good parts), the API is complex, and there have been enough security issues that **some environments disable it outright** — Google disabled it in ChromeOS and Android, and several container platforms restrict it via seccomp. Check before designing around it.

Use `liburing`, never the raw syscalls.

Adoption is real and growing: tokio has a backend, Netty supports it, and it's the basis of high-performance storage engines.

## Where each runtime sits
<!-- bite: 80a279ab-df3c-4289-b728-2e3f474d863a -->

| Runtime | Underneath |
|---|---|
| **Node.js** | libuv → `epoll`/`kqueue`/IOCP, plus a thread pool for file I/O and DNS |
| **Go** | netpoller → `epoll`, integrated with the scheduler so a blocking read parks the *goroutine* |
| **Rust tokio** | mio → `epoll`; an `io_uring` backend exists |
| **Java NIO** | `epoll`; virtual threads park on it since 21 |
| **nginx** | `epoll` directly, `SO_REUSEPORT`, worker per core |

**Go's integration is the interesting one.** A goroutine calling `read` looks blocking, but the runtime converts it into a non-blocking read plus a netpoller registration and schedules another goroutine. You get blocking-style code with event-loop scaling and no function colouring — which is the concrete reason Go is pleasant for network services. → [[languages/02-go/06-goroutines-and-channels|Goroutines]]

## Choosing
<!-- bite: 3b38753d-ac6a-4f6e-8945-af074693bd4d -->

| Situation | Use |
|---|---|
| A handful of connections | **blocking threads.** Simplest, and correct |
| Thousands of connections | **`epoll`** — or a runtime that wraps it |
| Maximum throughput, modern kernel | **`io_uring`** |
| Async file I/O | **`io_uring`** — it's the only real option |
| Cross-platform | a library: libuv, libevent, asio, tokio |

> **The framing worth keeping:** blocking I/O isn't obsolete, it's *thread-expensive*. If the concurrency is low, threads are simpler and faster to write. Everything above exists to break the one-thread-per-connection coupling — and every runtime you use is one of these models with a nicer surface.

## Measuring
<!-- bite: 71236e1c-99bf-45c0-aa4a-7406e7090403 -->

```bash
strace -c -e trace=network,read,write ./prog       # syscall counts and time
perf stat -e syscalls:sys_enter_epoll_wait ./prog
ss -tn state established | wc -l                    # actual connection count
cat /proc/<pid>/fdinfo/<fd>                         # per-descriptor state
cat /proc/pressure/io                                # time lost waiting on I/O
```

A high syscall count per request is the signature of a poorly-batched I/O loop — the thing `io_uring` is designed to fix.

---

## Check your understanding
<!-- bite: 7349dfa8-c9a8-4479-84ce-75fa7ed0057f -->

Try each one before you open the answer.

1. <!-- q: mcq id="74b728a9" -->
   Which I/O model is truly asynchronous by POSIX's definition, with the kernel doing the copy and telling you when it's finished?

   - [ ] Blocking
   - [ ] Non-blocking with polling
   - [ ] `epoll`
   - [x] `io_uring`

   <details><summary>Answer</summary>

   `io_uring`. `epoll` is readiness notification: it says a read won't block, and you still make the read call yourself. With `io_uring` the data is already in your buffer when you're told.

   </details>

2. <!-- q: exact id="7d63c64e" answer="1024" -->
   `select()` can't watch descriptors numbered at or above `FD_SETSIZE`. What is that limit?

   <details><summary>Answer</summary>

   1024, hard-coded. `poll` removes that limit but, like `select`, is still O(n) per call. `epoll` is O(ready).

   </details>

3. <!-- q: open id="171ca8ff" -->
   With edge-triggered `epoll` (`EPOLLET`), your handler reads one 4 KB chunk per notification. Some connections hang with data still waiting. Why?

   <details><summary>Answer</summary>

   Edge-triggered mode notifies you once per arrival, not while data remains. If more than 4 KB arrived, the rest stays in the buffer and no new notification comes. Keep reading in a loop until `read` returns `EAGAIN`.

   </details>

4. <!-- q: mcq id="b7f94da3" -->
   Why can't `epoll` make ordinary file reads asynchronous?

   - [ ] Files are too large
   - [x] A regular file is always reported as ready, so `epoll` never helps, and the read itself can still block on disk
   - [ ] `epoll` only works on UDP
   - [ ] Files need root access

   <details><summary>Answer</summary>

   Regular files always look ready. Before `io_uring`, buffered file I/O had no real async path, which is why Node uses a thread pool for file operations.

   </details>

5. <!-- q: mcq id="ddad7ca7" -->
   Eight worker threads all wait in `epoll_wait` on one listening socket. A connection arrives and all eight wake, but only one gets it. What is this, and what is the cleaner fix?

   - [ ] Priority inversion; use priority inheritance
   - [x] The thundering herd; give each worker its own listening socket with `SO_REUSEPORT`
   - [ ] A deadlock; order the locks
   - [ ] Head-of-line blocking; use QUIC

   <details><summary>Answer</summary>

   The thundering herd. `EPOLLEXCLUSIVE` wakes only one waiter, but `SO_REUSEPORT` is cleaner: the kernel spreads connections across separate sockets, one per worker. That's what nginx does.

   </details>

6. <!-- q: open id="fb588155" -->
   A Go goroutine calls `conn.Read()`, which looks like a blocking call. Why doesn't it tie up an OS thread while it waits?

   <details><summary>Answer</summary>

   The Go runtime turns it into a non-blocking read plus a registration with its netpoller, which sits on `epoll`. The goroutine is parked and the OS thread runs other goroutines until the socket is ready. You write blocking-style code, and the runtime multiplexes it.

   </details>

## Related
<!-- bite: a527b640-dc6d-40f0-813c-113cd685e038 -->
- [[os/07-filesystems-and-storage|Filesystems and Storage]] — the page cache and `fsync`
- [[networking/09-sockets-and-the-network-api|Sockets and the Network API]] — the same material, network-side
- [[backend/frameworks/c-sockets/02-the-core-backend/002-the-accept-loop-and-event-loops|Building an Event Loop]] — writing one
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime & Concurrency Models]] — how frameworks expose this
- [[os/index|OS course map]]

## About this lesson
<!-- bite: b761c8da-e75b-45e0-a997-ab5bd57ebcf6 -->

**Level:** Intermediate → Advanced. **Covers:** Blocking, non-blocking, multiplexed, and truly asynchronous — the progression from one thread per connection to a million connections on one core.
