---
id: 02f5f7ab-b539-4a39-9275-447cda8b45d3
---

# Sockets & the Network API

**A socket is what a program uses to send and receive data over a network, a bit like a phone it can dial out on or answer.**

## What a socket is
<!-- bite: 2d58e9f1-c31d-4ea9-8fab-f705250b1f06 -->

How does a program talk over a network? The network API is the short list of steps for using one. Every app that talks to the internet, from a browser to WhatsApp, uses sockets underneath.

## Think of it like this
<!-- bite: 86a643af-1c0c-4d93-b0c0-48694fd2d0fb -->

A socket is a **phone**. The API is the sequence of things you do with a phone:

- **Server:** get a phone (`socket`), get a number assigned (`bind`), turn the ringer on (`listen`), pick up when it rings (`accept`).
- **Client:** get a phone (`socket`), dial (`connect`).
- **Both:** talk (`write`), listen (`read`), hang up (`close`).

The one thing that surprises people: when the server picks up (`accept`), it gets a **new phone** for that conversation. The original phone keeps ringing for everyone else. That's why a server has one listening socket and thousands of connected ones.

## The two sequences
<!-- bite: cdffdc14-5648-48b3-89fb-479373e9a2ef -->

```text
SERVER                          CLIENT
socket()                        socket()
bind(addr, port)                
listen(backlog)                 
accept()  ──── blocks ────►     connect(addr, port)   ← the 3-way handshake
   │ returns a NEW fd                │
read()/write()   ◄───────────►  write()/read()
close()                         close()
```

Two things worth pinning down, because they're the source of a lot of confusion:

- **`accept()` returns a different file descriptor.** The listening socket is identified by `(local IP, local port)`; each accepted socket by the full [[networking/05-udp-and-ports|4-tuple]]. That's how the kernel routes incoming packets to the right connection.
- **`connect()` blocks for a full round trip** — it's performing the [[networking/06-tcp-connection-lifecycle|handshake]]. In an async runtime, this is the call that must never happen on your event loop thread.

**"Everything is a file"** is doing real work here: a socket is a file descriptor, so `read`/`write`/`close`/`select` all work on it, and so do pipes and files. This is why Unix's I/O model composes so well, and it links directly to [[os/fundamentals|OS fundamentals]].

## The socket options you will actually need
<!-- bite: 3015325e-5afe-4210-9a47-f654e53f13e5 -->

Most socket options are trivia. These five are not:

- **`SO_REUSEADDR`** — allows binding to a port still in `TIME_WAIT` from a previous process. **This is why your server can't restart immediately** with "address already in use," and setting it is standard practice for any server you'll restart. It does *not* let two live processes share a port.
- **`SO_REUSEPORT`** (Linux 3.9+) — genuinely lets **multiple processes bind the same port**, with the kernel load-balancing incoming connections across them. This is how modern multi-process servers (nginx workers, Go/Rust servers, Node's `cluster`) scale across cores without a single accepting thread becoming the bottleneck. It also enables zero-downtime restarts: start the new process, let it bind alongside the old one, drain the old one.
- **`TCP_NODELAY`** — disables [[networking/07-tcp-reliability-and-flow-control|Nagle's algorithm]]. Set by virtually every RPC framework and database driver, for the 40ms-stall reason.
- **`SO_KEEPALIVE`** + `TCP_KEEPIDLE`/`KEEPINTVL`/`KEEPCNT` — detect dead peers. Defaults (2 hours) are useless; if you use it, tune it.
- **`SO_LINGER`** — controls what `close()` does with unsent data. Setting it to 0 makes close send a **RST** instead of a FIN, skipping `TIME_WAIT`. Occasionally the right call for a proxy under extreme connection churn; usually a footgun that discards data in flight.

## Blocking, non-blocking, and the C10K problem
<!-- bite: d32e54c9-a6bf-41ee-82d9-43d7055fb92d -->

This is the part that shapes every server architecture you'll ever work with.

**Blocking I/O:** `read()` sleeps until data arrives. Beautifully simple — the code reads top to bottom. But one thread can serve one connection, so 10,000 connections need 10,000 threads. Each thread costs ~1 MB of stack plus scheduler pressure and context-switch overhead. This is the **C10K problem**: the cost is per-*connection*, but most connections are idle most of the time, so you're paying for concurrency you aren't using.

**Non-blocking + readiness notification:** set sockets non-blocking, and ask the kernel *"which of these thousands of sockets have something to do right now?"* One thread then services only the ready ones.

The evolution of that "ask the kernel" call is worth knowing because the reason for each step is the same reason:

| API | How it asks | Cost |
|---|---|---|
| `select()` | pass a bitmap of all fds, kernel scans all of them | O(n) per call, capped at `FD_SETSIZE` (1024) |
| `poll()` | pass an array, no fixed cap | still O(n) per call |
| **`epoll`** (Linux) / `kqueue` (BSD/macOS) | register fds **once**, kernel keeps the set and hands back only ready ones | O(ready), scales to millions |
| **`io_uring`** (Linux 5.1+) | shared submission/completion ring buffers — submit *operations*, not just readiness | fewer syscalls still; true async, not just readiness |

The pattern is: **stop re-telling the kernel what you care about on every single call.** `epoll` is the foundation under nginx, Redis, Node's libuv, Netty, and Nginx-style event loops generally. `io_uring` goes further by making the I/O itself asynchronous rather than just the notification, which finally makes async *file* I/O work properly too.

**The event-loop trade:** one thread + `epoll` handles enormous connection counts cheaply, but **any blocking work on that thread stalls every connection**. That's the whole reason "don't block the event loop" is the first rule of [[backend/frameworks/node/index|Node]], why Redis (single-threaded) is astonishingly fast until you run one `KEYS *`, and why CPU-bound work needs a worker pool.

**Threads came back, though.** Green threads / virtual threads give you blocking-style code on an event-loop-style runtime — the runtime parks the lightweight thread and reuses the OS thread. Go's goroutines have always worked this way; [[languages/01-java/02-jvm-and-concurrency/index|Java's Project Loom]] brought it to the JVM. The lesson is that the *programming model* (blocking, sequential, readable) and the *execution model* (multiplexed onto few OS threads) were never actually required to match — we just lacked the runtime to separate them.

## Things the API lies to you about
<!-- bite: 9d5870da-537e-47e1-8274-6acf8008c89b -->

The socket API's abstraction leaks in specific, predictable ways. These cause real bugs:

- **`write()` returning doesn't mean anything was delivered.** It means the bytes were copied into the kernel's send buffer. The peer may be dead. Only an application-level acknowledgement tells you the other side *processed* it. This is the networking version of the [[architecture/04-distributed-systems/01-what-makes-distributed-systems-hard|two generals problem]] and the reason "fire and forget plus assume success" is never safe.
- **TCP is a byte stream, not a message stream.** `write("HELLO")` then `write("WORLD")` may arrive as one `read()` of `"HELLOWORLD"`, or as `"HEL"` + `"LOWORLD"`. **You must frame your own messages** — length prefix, or a delimiter. Every "it works locally but corrupts data under load / over the internet" protocol bug is this. Local loopback rarely splits packets; a real network does.
- **A short `read()` is normal.** Asking for 4096 bytes and getting 100 is not an error. Loop until you have what you need.
- **A half-open connection is invisible until you write.** If the peer's machine loses power, no FIN or RST is sent. Your socket stays `ESTABLISHED` forever. You'll discover it on the next write, minutes later. Hence keepalives and application-level heartbeats.

## Key insight
<!-- bite: f6ef981e-3123-42e3-a44e-540d4644ebd1 -->

The socket API models the network as **a file you can read and write**, and that abstraction is what made networking programmable by ordinary developers. But every hard networking bug you will ever hit is a place where the file metaphor breaks: files don't have message boundaries that vanish, files don't silently die between writes, files don't succeed on write and lose your data. **Learn where the metaphor stops being true, and you've learned most of practical network programming.**

## Check your understanding
<!-- bite: 1d7b1bcf-6de7-4f1a-b731-44fb0d5b3138 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5e32cf99" -->
   Put the server's socket calls in order. Which call comes straight after `bind()`?

   - [ ] `accept()`
   - [x] `listen()`
   - [ ] `connect()`
   - [ ] `read()`

   <details><summary>Answer</summary>

   `listen()`. The full order is `socket`, `bind`, `listen`, then `accept` in a loop. `connect` is the client's call.

   </details>

2. <!-- q: open id="a2f1ec04" -->
   A server has one listening socket and 3,000 clients connected. How many sockets does it have, and how does the kernel tell the connections apart?

   <details><summary>Answer</summary>

   3,001: the listening socket plus one new socket returned by each `accept()`. The listening socket is identified by its local IP and port; each connected socket by its full 4-tuple of source IP, source port, destination IP and destination port.

   </details>

3. <!-- q: mcq id="08147de8" -->
   You restart your server and `bind()` fails with "address already in use", even though the old process has exited. Which option fixes this?

   - [x] `SO_REUSEADDR`
   - [ ] `TCP_NODELAY`
   - [ ] `SO_KEEPALIVE`
   - [ ] `SO_LINGER` set to 0

   <details><summary>Answer</summary>

   `SO_REUSEADDR`. The old connections are still in `TIME_WAIT`, and this option lets you bind the port anyway. `SO_REUSEPORT` goes further and lets several live processes share the port.

   </details>

4. <!-- q: open id="7008a644" -->
   A client does `write("PING")` and then `write("PONG")`. The server's single `read()` returns `"PINGPONG"`. Is this a bug in TCP? What must the protocol do?

   <details><summary>Answer</summary>

   Not a bug. TCP is a byte stream with no message boundaries, so writes can be joined or split in any way. The protocol must frame its own messages, with a length prefix or a delimiter, and the reader must loop until it has a full message. Local tests rarely show this; a real network does.

   </details>

5. <!-- q: mcq id="1fc627d0" -->
   Why does `epoll` scale to far more connections than `select()`?

   - [ ] It uses more threads
   - [x] You register the sockets once and the kernel hands back only the ready ones, instead of scanning every socket on every call
   - [ ] It disables TCP's handshake
   - [ ] It only works with UDP

   <details><summary>Answer</summary>

   `select` and `poll` pass the whole set every call and the kernel checks all of them, which is O(n). `epoll` keeps the set in the kernel and returns only what's ready, so the cost depends on activity, not on the number of connections.

   </details>

6. <!-- q: mcq id="ceb1c1c7" -->
   `write()` returned successfully. What do you know?

   - [ ] The peer received the data
   - [ ] The peer's application processed it
   - [x] The bytes were copied into your kernel's send buffer, and nothing more
   - [ ] The connection is definitely still alive

   <details><summary>Answer</summary>

   Only that the kernel accepted the bytes. The peer may already be dead. To know the other side processed something, you need an acknowledgement from its application.

   </details>

## Related
<!-- bite: c96310d3-7e98-4d9a-96da-daa2c1701ec2 -->
- [[networking/06-tcp-connection-lifecycle|TCP Connection Lifecycle]] — the states behind these calls
- [[os/fundamentals|OS Fundamentals]] — file descriptors, threads, context switching
- [[languages/01-java/02-jvm-and-concurrency/index|JVM & Concurrency]] — NIO, Netty, and virtual threads
- [[networking/16-debugging-networks|Debugging Networks]] — `lsof`, `ss`, and finding fd leaks

## About this lesson
<!-- bite: ef12c801-d34e-4d36-a9b0-88770910f33d -->

**Level:** Intermediate. **Covers:** where all the theory becomes code you actually write. The socket API is from 1983 (BSD 4.2) and has barely changed, which means it's the single most portable interface in computing — and also that it carries forty years of assumptions that no longer hold.
