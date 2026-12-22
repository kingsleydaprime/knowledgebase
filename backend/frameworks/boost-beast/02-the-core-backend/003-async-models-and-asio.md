---
id: cc923922-2bc4-4eb5-9f60-b0df6114f5fc
---

# Async Models and asio

**Asio is the C++ library that most C++ web frameworks use underneath to send and receive data over the network.**

## What asio is
<!-- bite: 04e2ad6b-7143-4995-a495-7bbff30037a4 -->

How does one C++ program serve many connections at once? It lets one program wait on many network connections at once without stopping for each one.

## asio is the substrate
<!-- bite: 3126a492-a4a7-4ae8-aab5-2cde09bc2ceb -->

Boost.Asio (and its identical standalone version) is the de facto standard C++ networking library. Drogon, Beast, and most serious C++ network code sit on it — the same position [[backend/frameworks/axum/02-the-core-backend/002-what-axum-is-and-a-first-server|tokio]] holds in Rust.

The core abstraction is the **io_context**: an event loop you run explicitly.

```cpp
#include <asio.hpp>

asio::io_context ctx;

asio::ip::tcp::acceptor acceptor(ctx, {asio::ip::tcp::v4(), 8080});
acceptor.async_accept([](std::error_code ec, asio::ip::tcp::socket sock) {
    if (!ec) handle(std::move(sock));
});

ctx.run();                     // BLOCKS, processing events until there's no work left
```

`ctx.run()` is the event loop from [[backend/frameworks/c-sockets/02-the-core-backend/002-the-accept-loop-and-event-loops|the C note]] — `epoll` on Linux, `kqueue` on BSD, IOCP on Windows — with the portability handled.

**Scaling across cores** is a thread pool all calling `run()` on the same context:

```cpp
std::vector<std::thread> threads;
for (unsigned i = 0; i < std::thread::hardware_concurrency(); ++i)
    threads.emplace_back([&ctx] { ctx.run(); });
```

Any thread may execute any completion handler, so **your handlers must be thread-safe**. The alternative is one `io_context` per thread (thread-per-core), which Drogon uses — no cross-thread synchronisation on the hot path, at the cost of uneven load distribution.

When several handlers touch shared state, a **strand** serialises them without a mutex:

```cpp
auto strand = asio::make_strand(ctx);
asio::post(strand, [] { /* runs serialised with other work on this strand */ });
```

Strands are asio's answer to data races: rather than locking, you guarantee that related handlers never run concurrently. It's the actor model, and it's usually better than a mutex here because it composes with the async operations.

## The three models
<!-- bite: 1b5ea0cf-1274-4303-be9e-8b037a7ba4ca -->

asio supports three ways to express the same operation, which is a real source of confusion when reading examples.

**1. Callbacks** — the original:

```cpp
socket.async_read_some(asio::buffer(data),
    [](std::error_code ec, std::size_t n) {
        if (!ec) { /* ... */ }
    });
```

Every chained operation nests one level deeper, and error handling repeats at each. Beyond about three steps it becomes unreadable — the same callback hell as [[backend/frameworks/drogon/02-the-core-backend/002-drogon|Drogon's callback API]].

**2. Coroutines (C++20)** — what you should write now:

```cpp
asio::awaitable<void> session(asio::ip::tcp::socket socket) {
    try {
        char data[1024];
        for (;;) {
            std::size_t n = co_await socket.async_read_some(
                asio::buffer(data), asio::use_awaitable);
            co_await asio::async_write(socket, asio::buffer(data, n), asio::use_awaitable);
        }
    } catch (const std::exception &e) {
        // connection closed, or a real error
    }
}

asio::co_spawn(ctx, session(std::move(sock)), asio::detached);
```

Linear code, one `try/catch`, no nesting. `asio::use_awaitable` is the **completion token** that tells asio to return an awaitable rather than take a callback.

`co_spawn` launches a coroutine on an executor. `asio::detached` means "don't wait for it"; you can pass a completion handler instead to be notified when it finishes — which you should, since a detached coroutine that throws gives you nothing.

**3. Stackful coroutines** — `asio::spawn` with Boost.Coroutine. Predates C++20, still in older codebases, largely superseded.

## Completion tokens
<!-- bite: cab3afd1-932c-434e-b066-5429fa075f27 -->

The design that makes asio unusual: **the last argument decides what the operation returns.**

```cpp
socket.async_read_some(buf, [](auto ec, auto n) {});     // callback
co_await socket.async_read_some(buf, asio::use_awaitable);  // awaitable
auto fut = socket.async_read_some(buf, asio::use_future);   // std::future
socket.async_read_some(buf, asio::deferred);                 // lazy — compose then run
```

One API, four calling conventions. It's elegant and it's why asio's function signatures are so intimidating — they're templated on the token type with a trait computing the return type.

`asio::redirect_error(asio::use_awaitable, ec)` gets you a coroutine that reports errors via an error code rather than an exception, which matters when you can't afford exceptions.

## Timeouts
<!-- bite: 61a21762-a694-4746-be8c-35d50d51b110 -->

There's no timeout parameter. You race a timer against the operation:

```cpp
asio::steady_timer timer(ctx);
timer.expires_after(std::chrono::seconds(30));

// C++20 asio — parallel_group races them properly
auto [order, ec_timer, ec_read, n] = co_await asio::experimental::make_parallel_group(
    timer.async_wait(asio::deferred),
    socket.async_read_some(buf, asio::deferred)
).async_wait(asio::experimental::wait_for_one(), asio::use_awaitable);

if (order[0] == 0) { /* the timer won — timed out */ }
```

Older code uses `cancel()` on the socket when the timer fires. Either way, **timeouts are something you build**, and forgetting them is how a C++ server accumulates stuck connections. Compare with Go's `http.Server` fields or tokio's `timeout()` — both give you one line.

## Buffers and lifetime
<!-- bite: 7aabf6d9-4084-4b36-97db-ccbbb34d7e34 -->

The most dangerous part.

```cpp
void bad() {
    char data[1024];                                  // STACK
    asio::async_read(socket, asio::buffer(data), handler);
}                                                      // data is GONE; asio writes into freed memory
```

**An async operation's buffer must remain valid until the completion handler runs.** `asio::buffer` does not copy or own — it's a pointer and a length, exactly like [[languages/05-cpp/10-the-stl-containers|`std::span`]].

The standard fix is the `shared_from_this` pattern, keeping the object that owns the buffer alive:

```cpp
class Session : public std::enable_shared_from_this<Session> {
    asio::ip::tcp::socket socket_;
    std::array<char, 1024> buffer_;                   // owned by the Session

public:
    void start() { read(); }

private:
    void read() {
        auto self = shared_from_this();                // +1 refcount for the duration
        socket_.async_read_some(asio::buffer(buffer_),
            [this, self](std::error_code ec, std::size_t n) {
                if (!ec) { process(n); read(); }        // self keeps us alive across the chain
            });
    }
};
```

Capturing both `this` (for member access) and `self` (for lifetime) is the idiom. Capturing only `this` compiles and is a use-after-free.

**Coroutines improve this substantially** — locals live in the heap-allocated coroutine frame, so a buffer declared inside an `awaitable` function survives every suspension:

```cpp
asio::awaitable<void> session(asio::ip::tcp::socket socket) {
    char data[1024];                                   // in the coroutine frame — SAFE
    co_await socket.async_read_some(asio::buffer(data), asio::use_awaitable);
}
```

That's the single strongest practical argument for coroutines over callbacks here: an entire bug class disappears.

## Executors, and why `std::net` isn't standard
<!-- bite: bc68fc0d-aca4-46b2-b870-ce90d8b5c86e -->

asio has been the basis of a proposed standard networking library since roughly 2014. It hasn't shipped, and the reason is **executors** — the abstraction for "where does this work run".

The committee spent a decade on the executor design, twice, because it has to serve networking, parallel algorithms, GPU offload, and coroutines simultaneously. `std::execution` (senders/receivers, P2300) landed for C++26 and is the intended foundation; networking will be built on it afterwards.

Practically: **there is no standard C++ networking, and won't be before C++29.** Use asio (which tracks the proposals closely) and expect the eventual standard to look similar.

This is the same "no runtime in the standard library" position as [[languages/03-rust/14-async-and-tokio|Rust's async]], with an important difference — Rust standardised the `Future` trait, so different runtimes share a vocabulary. C++ standardised the coroutine *mechanism* with no common awaitable type, so `drogon::Task`, `asio::awaitable`, and `cppcoro::task` don't interoperate.

## Blocking the loop
<!-- bite: af20a15f-32fd-410b-bee1-8b46c0504767 -->

Same rule as every event-loop system, and worth restating because it's the most common performance bug:

```cpp
asio::awaitable<void> handler() {
    auto result = expensive_cpu_work();               // BLOCKS this thread's event loop
    std::this_thread::sleep_for(1s);                   // same
    auto data = read_file_synchronously();             // same
}
```

Every connection assigned to that thread stalls. Offload:

```cpp
asio::thread_pool pool(4);
auto result = co_await asio::co_spawn(pool,
    []() -> asio::awaitable<Result> { co_return expensive_cpu_work(); },
    asio::use_awaitable);
```

Or `asio::post` to a separate pool with a completion handler. The rule from [[backend/frameworks/axum/08-production/084-async-pitfalls-in-production|Rust's async pitfalls]] applies identically: **the event loop thread does I/O, not computation.**

---

## Related
<!-- bite: 92351488-d127-4f85-82ea-a6626230b6f7 -->
- [[backend/frameworks/drogon/02-the-core-backend/002-drogon|Drogon and the Landscape]] — what's built on this
- [[backend/frameworks/c-sockets/02-the-core-backend/002-the-accept-loop-and-event-loops|C: The Accept Loop]] — the same loop, unwrapped
- [[languages/05-cpp/14-concurrency|C++: Concurrency]] — coroutines, threads, the memory model
- [[backend/frameworks/axum/08-production/084-async-pitfalls-in-production|Rust: Async Pitfalls]] — the same failure modes
- [[backend/frameworks/drogon/index|Drogon]]

## About this lesson
<!-- bite: b43b1752-cb65-4c67-869f-98ad58820c3b -->

**Level:** Advanced. **Covers:** The library underneath every C++ network framework, its three programming models, and the executor question that has kept `std::net` out of the standard for a decade.
