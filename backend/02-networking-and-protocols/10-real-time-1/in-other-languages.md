# Real-time 1 in Other Languages

> **[Intermediate]** · A companion to [[backend/02-networking-and-protocols/10-real-time-1/index|Real-time 1: Polling, Long Polling, Server-Sent Events and WebSockets]], which compares four ways to push news to a client and builds the simplest of them by hand: server-sent events (SSE), one long HTTP response the server keeps writing events into. Every language below streams the same `order-paid` event to a client over one open connection, with a heartbeat comment and clean-up when the client leaves — and what changes is **how each language notices that the client has gone away, which is the one part of SSE every server has to get right**.

## Before you start

You can already:

- Read a streamed HTTP body — keep-alive connections and chunked pieces — and count what a request costs → [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2: keep-alive, chunked bodies, HTTP/2 and HTTP/3]].
- Say what polling, long polling, SSE and a WebSocket each hold open, and which direction each one sends → [[backend/02-networking-and-protocols/10-real-time-1/index|the main lesson]]. Read §1, §2 and your languages.

After this lesson you will be able to:

1. Push one ordered event — an id line, an event-name line and a data line, ended by a blank line — from a server in your language to a client that never polls.
2. Keep a quiet SSE connection alive with heartbeat comments, and remove a departed screen from the server's list so it cannot leak.
3. Pick polling, long polling, SSE or a WebSocket for a given feature, and defend the pick by direction and by cost.

## Think of it like this

Bayo is waiting for his food. He can walk to the counter every minute and ask "is it ready?" — polling. He can ask once and stand there until it is ready — long polling. He can sit down and Mama shouts his name when it is ready — server-sent events. Or he and Mama can each have a walkie-talkie, so either can talk any time: "it's ready", "please add pepper" — a WebSocket. This lesson builds the sitting-down-and-being-shouted-at option, because one-way push is all a kitchen screen that only listens needs.

**Where the analogy stops working.** If Bayo steps outside to take a call, he misses the shout, and Mama will not shout twice. Real connections drop all the time — a tunnel, a dead battery, a closed laptop — so the client must be able to come back and say what it missed; on SSE the browser's `EventSource` does that itself, reconnecting and sending the last event id it saw, which is why every event in these examples carries an `id:`. The other stopping point is the server's memory: every screen that ever connected stays on the server's list unless the server notices the departure and forgets it. Noticing is language-specific, and it is the second half of every example below.

## 1. One open response, five ways to notice a departure

| Mechanism | Direction | Plain HTTP all the way | Reconnects by itself | Good for |
|---|---|---|---|---|
| Polling | client asks on a timer | yes | not needed | rare checks ("has the export finished?") |
| Long polling | client asks, server waits | yes | you write it | old systems and proxies |
| Server-sent events | server to client | yes | yes, `EventSource` | order status, notifications, feeds |
| WebSocket | both ways | starts as HTTP, then switches protocol | you write it | chat, live location, screens that answer back |

That four-way table is the lesson's, and it does not change with language. What changes is the machinery under the SSE row:

| Language | SSE server in the standard library | How the handler notices the client left | What you call to send one event now |
|---|---|---|---|
| Python | `http.server` handler thread per connection | a blocking read on the request stream returns empty | write to the response file object and flush |
| Go | `net/http` handler with `http.Flusher` | `Request.Context()` is cancelled | `flusher.Flush()` after the write |
| Java | the JDK's built-in `HttpServer`, chunked responses | no disconnect callback — see the Java section | flush the exchange's response body stream |
| Rust | hand-written HTTP head on `TcpListener` (production: `hyper`/Axum) | a blocking read on the socket returns 0 | write to a cloned stream handle |
| C# | hand-written HTTP head on `TcpListener` (production: ASP.NET Core) | a blocking read on the network stream returns 0 | write to the registered `NetworkStream` |

Three things are the same everywhere, because they are the SSE format, not any language's choice. The response head says **`Content-Type: text/event-stream`, `Cache-Control: no-cache`, keep-alive** — and then, unusually for HTTP, the response simply does not end. Each event is **`id:`, `event:` and `data:` lines ended by a blank line**; a line starting with `:` is a comment, which is what the heartbeat is: `: heartbeat` and a blank line, sent every 15 seconds in the lesson's server (immediately here, so you can see it) because proxies and load balancers commonly close connections silent for about a minute. And the bookkeeping is the same shape: a list of open screens, append on connect, and **remove on disconnect, clearing any per-screen timer** — forget the removal and every phone that ever connected stays in memory while the server keeps writing to dead responses.

The polling arithmetic from the lesson belongs in this section too, since it is the reason SSE exists. A screen polling every 2 seconds makes 86,400 divided by 2, or 43,200 requests a day, nearly all answering "nothing new"; every 3 seconds is 28,800 a day, and news that arrives at a random moment waits on average half the interval — 2 seconds average, 4 worst, at a 4-second poll. Polling trades requests for delay and cannot win both. It remains the right answer for rare checks where delay does not matter, which is a feature of the choice, not a failure of it.

## Terms used in this lesson

1. **Polling**: This is the client asking again on a timer: "anything new?". It is simple, wastes most of its requests, and makes news wait on average half the interval.
2. **Long polling**: This is the client asking, and the server holding that request open until there is news or a timeout, then the client asking again at once. News is immediate and each event costs a full request and response.
3. **Server-sent events (SSE)**: This is one long HTTP response, typed `text/event-stream`, that the server keeps writing small text events into. It goes one way only, from server to client, and a browser reconnects it by itself.
4. **`EventSource`**: This is the browser's built-in SSE client. It connects, reads events, and reconnects by itself after a drop, sending the last event id it saw so the server can replay what was missed.
5. **WebSocket**: This is a two-way connection that starts as an HTTP request and then switches to its own small protocol, so either side can send at any time. The lesson defers building one by hand to its second and third parts.
6. **Heartbeat**: This is a tiny comment message, a line starting with `:` followed by a blank line, sent every so often just to keep a quiet connection alive so proxies do not close it for being idle.
7. **Push**: This is the server sending news without being asked, as opposed to answering a request that already arrived.

## 2. Python

Python's `http.server` runs each connection on its own thread, which suits SSE's shape: the handler writes the head, writes the `: connected` comment, registers itself on the server's screen list, and then blocks reading the request stream — the client sends nothing more, so that read returns only when the client goes away, and the `finally` that forgets the screen is the whole clean-up story. Publishing is writing to each registered handler's response file and flushing; do not skip the flush, or the event sits in a buffer while the `id:` line that makes reconnects work goes nowhere. In production you would put this behind a framework's streaming response (the same write-and-flush shape), but the register-block-forget skeleton is the part to keep.

Save as `main.py`, run with `python3 main.py`. It serves `/events` on port 0, publishes one `order-paid` event (id 42, as in the lab) plus a heartbeat, reads the stream as its own client, leaves, and checks the server's list is empty again:

```python
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Screens:
    def __init__(self) -> None:
        self.handlers: list[BaseHTTPRequestHandler] = []
        self.lock = threading.Lock()

    def add(self, handler: BaseHTTPRequestHandler) -> None:
        with self.lock:
            self.handlers.append(handler)

    def remove(self, handler: BaseHTTPRequestHandler) -> None:
        with self.lock:
            if handler in self.handlers:
                self.handlers.remove(handler)

    def publish(self, text: str) -> None:
        with self.lock:
            targets = list(self.handlers)
        for handler in targets:
            handler.wfile.write(text.encode("utf-8"))
            handler.wfile.flush()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_args) -> None:
        pass

    def do_GET(self) -> None:
        if self.path != "/events":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")  # this response never really ends
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        self.wfile.write(b": connected\n\n")  # a line starting with ":" is a comment
        self.wfile.flush()
        screens: Screens = self.server.screens  # type: ignore[attr-defined]
        screens.add(self)
        try:
            while self.rfile.read(1):
                pass  # the client sends nothing; this read ends when it goes away
        except (ConnectionError, OSError):
            pass
        finally:
            screens.remove(self)  # forget the screen, or it leaks forever


def wait_until(predicate, what: str) -> None:
    deadline = time.time() + 3
    while time.time() < deadline:
        if predicate():
            return
        time.sleep(0.01)
    raise AssertionError(f"timed out waiting for {what}")


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)  # port 0: kernel picks a port
    server.screens = Screens()  # type: ignore[attr-defined]
    port = server.server_address[1]
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    received: list[str] = []

    def client() -> None:
        with socket.create_connection(("127.0.0.1", port), timeout=5) as raw:
            raw.sendall(b"GET /events HTTP/1.1\r\nHost: localhost\r\n\r\n")
            lines = raw.makefile("rb")
            while lines.readline() not in (b"\r\n", b"\n", b""):
                pass  # the response head: status line and headers, not events
            blanks = 0
            while blanks < 3:  # connected comment, the event, the heartbeat
                line = lines.readline().decode("utf-8").rstrip("\n")
                received.append(line)
                if line == "":
                    blanks += 1

    client_thread = threading.Thread(target=client)
    client_thread.start()
    wait_until(lambda: len(server.screens.handlers) == 1, "the screen to register")
    server.screens.publish('id: 42\nevent: order-paid\ndata: {"order":42}\n\n')
    server.screens.publish(": heartbeat\n\n")  # in the lesson server, every 15 seconds
    client_thread.join(timeout=3)
    wait_until(lambda: len(server.screens.handlers) == 0, "the server to forget the screen")
    server.shutdown()
    server.server_close()

    for line in received:
        print(line)
    print("ok: one event pushed over an open connection, then the server forgot the screen")


if __name__ == "__main__":
    main()
```

```text
: connected

id: 42
event: order-paid
data: {"order":42}

: heartbeat

ok: one event pushed over an open connection, then the server forgot the screen
```

**Verified here:** `python3 main.py` — checked with Python 3.14.10. The `while self.rfile.read(1)` loop is the disconnect detector: it ends when the client closes, and the `finally` runs the removal the lesson's `req.on("close")` handled in TypeScript.

## 3. Go

Go's idiomatic SSE is a handler that never returns: write the head, `Flush()` so the client sees the connected comment at once, register the writer, then block on `<-r.Context().Done()` — the request context is cancelled by the server when the client goes away, and the deferred removal runs as the handler finally returns. Publishing writes to each registered `ResponseWriter` and flushes after every event; without the flush Go is entitled to buffer your event until it has a fuller buffer or the handler returns, which for a never-ending response means the news arrives late or never. This is the cleanest disconnect story of the five sections — the context cancellation is the framework telling you the socket is gone — and it matches what Go's own SSE examples and frameworks do.

Save as `main.go`, run with `go run main.go`:

```go
package main

import (
	"bufio"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"strings"
	"sync"
	"time"
)

type screen struct {
	writer  http.ResponseWriter
	flusher http.Flusher
}

type sseServer struct {
	mu      sync.Mutex
	screens []*screen
}

func (s *sseServer) add(sc *screen) {
	s.mu.Lock()
	s.screens = append(s.screens, sc)
	s.mu.Unlock()
}

func (s *sseServer) remove(sc *screen) {
	s.mu.Lock()
	for i, other := range s.screens {
		if other == sc {
			s.screens = append(s.screens[:i], s.screens[i+1:]...)
			break
		}
	}
	s.mu.Unlock()
}

func (s *sseServer) publish(text string) {
	s.mu.Lock()
	targets := append([]*screen{}, s.screens...)
	s.mu.Unlock()
	for _, sc := range targets {
		io.WriteString(sc.writer, text)
		sc.flusher.Flush() // push it now, do not buffer the event
	}
}

func (s *sseServer) count() int {
	s.mu.Lock()
	defer s.mu.Unlock()
	return len(s.screens)
}

func (s *sseServer) handler(w http.ResponseWriter, r *http.Request) {
	if r.URL.Path != "/events" {
		http.NotFound(w, r)
		return
	}
	flusher, ok := w.(http.Flusher)
	if !ok {
		http.Error(w, "streaming not supported", http.StatusInternalServerError)
		return
	}
	w.Header().Set("Content-Type", "text/event-stream") // this response never really ends
	w.Header().Set("Cache-Control", "no-cache")
	w.Header().Set("Connection", "keep-alive")
	flusher.Flush()
	io.WriteString(w, ": connected\n\n") // a line starting with ":" is a comment
	flusher.Flush()
	sc := &screen{w, flusher}
	s.add(sc)
	defer s.remove(sc) // forget the screen, or it leaks forever
	<-r.Context().Done() // block until the client goes away, then the defer runs
}

func waitUntil(what string, predicate func() bool) {
	deadline := time.Now().Add(3 * time.Second)
	for time.Now().Before(deadline) {
		if predicate() {
			return
		}
		time.Sleep(10 * time.Millisecond)
	}
	log.Fatalf("timed out waiting for %s", what)
}

func main() {
	server := &sseServer{}
	listener, err := net.Listen("tcp", "127.0.0.1:0") // port 0: kernel picks a port
	if err != nil {
		log.Fatal(err)
	}
	mux := http.NewServeMux()
	mux.HandleFunc("/events", server.handler)
	go http.Serve(listener, mux)
	url := "http://" + listener.Addr().String() + "/events"

	received := []string{}
	clientDone := make(chan struct{})
	go func() {
		defer close(clientDone)
		resp, err := http.Get(url)
		if err != nil {
			log.Print(err)
			return
		}
		defer resp.Body.Close()
		reader := bufio.NewReader(resp.Body)
		blanks := 0
		for blanks < 3 { // connected comment, the event, the heartbeat
			line, err := reader.ReadString('\n')
			if err != nil {
				return
			}
			line = strings.TrimRight(line, "\n")
			received = append(received, line)
			if line == "" {
				blanks++
			}
		}
	}()

	waitUntil("the screen to register", func() bool { return server.count() == 1 })
	server.publish("id: 42\nevent: order-paid\ndata: {\"order\":42}\n\n")
	server.publish(": heartbeat\n\n") // in the lesson server, every 15 seconds
	<-clientDone
	waitUntil("the server to forget the screen", func() bool { return server.count() == 0 })
	listener.Close()

	for _, line := range received {
		fmt.Println(line)
	}
	fmt.Println("ok: one event pushed over an open connection, then the server forgot the screen")
}
```

```text
: connected

id: 42
event: order-paid
data: {"order":42}

: heartbeat

ok: one event pushed over an open connection, then the server forgot the screen
```

**Verified here:** `go run main.go` — checked with Go 1.26. Note the handler returns only when the context is done: returning early would end the response, which is the one thing an SSE handler must never do while its screen is connected.

## 4. Java

The JDK's built-in server can stream SSE perfectly well — `sendResponseHeaders(200, 0)` chooses chunked encoding with no total length, which is exactly a response that never ends, and flushing the exchange's body stream pushes each event as it is produced — but it has one honest gap the other sections do not: it offers the handler no disconnect callback. There is no "when this client leaves, run this" hook in `HttpServer`; servlet containers give you one through their async APIs, and production Java SSE usually sits in a servlet or framework streaming response for that reason. The example below therefore waits on a flag the client thread sets as it leaves (this program is its own client), and says so in the code: the register, publish and forget shape is the lesson's, and only the departure signal is the demo's substitute for the container callback. Reading the request body cannot substitute either — for a bodyless GET it reports end-of-body immediately, which is about the request, not the connection.

Save as `Sse1.java`, run with `javac Sse1.java && java Sse1`:

```java
import com.sun.net.httpserver.HttpServer;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.atomic.AtomicBoolean;

public final class Sse1 {
    static void waitUntil(String what, BooleanCheck predicate) throws Exception {
        long deadline = System.nanoTime() + 3_000_000_000L;
        while (System.nanoTime() < deadline) {
            if (predicate.get()) return;
            Thread.sleep(10);
        }
        throw new AssertionError("timed out waiting for " + what);
    }

    interface BooleanCheck {
        boolean get();
    }

    public static void main(String[] args) throws Exception {
        List<OutputStream> screens = Collections.synchronizedList(new ArrayList<>());
        AtomicBoolean clientGone = new AtomicBoolean(false);

        HttpServer server = HttpServer.create(
                new java.net.InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 0);
        server.createContext("/events", exchange -> {
            exchange.getResponseHeaders().set("Content-Type", "text/event-stream"); // never really ends
            exchange.getResponseHeaders().set("Cache-Control", "no-cache");
            exchange.getResponseHeaders().set("Connection", "keep-alive");
            exchange.sendResponseHeaders(200, 0); // 0 means chunked: no total length, ever
            OutputStream out = exchange.getResponseBody();
            out.write(": connected\n\n".getBytes(StandardCharsets.UTF_8)); // ":" lines are comments
            out.flush();
            screens.add(out);
            try {
                // The JDK's built-in server offers no disconnect callback, so this
                // handler waits on the flag the client thread sets as it leaves;
                // servlet containers instead signal close through their async API.
                while (!clientGone.get()) {
                    Thread.sleep(10);
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            } finally {
                screens.remove(out); // forget the screen, or it leaks forever
                exchange.close();
            }
        });
        server.setExecutor(java.util.concurrent.Executors.newCachedThreadPool(runnable -> {
            Thread thread = new Thread(runnable);
            thread.setDaemon(true); // a pooled non-daemon thread would keep this program alive
            return thread;
        }));
        server.start();
        String url = "http://127.0.0.1:" + server.getAddress().getPort() + "/events"; // port 0: kernel picked it

        List<String> received = Collections.synchronizedList(new ArrayList<>());
        Thread client = new Thread(() -> {
            try (BufferedReader lines = new BufferedReader(new InputStreamReader(
                    HttpClient.newHttpClient().send(
                            HttpRequest.newBuilder(URI.create(url)).GET().build(),
                            HttpResponse.BodyHandlers.ofInputStream()).body(), StandardCharsets.UTF_8))) {
                int blanks = 0;
                while (blanks < 3) { // connected comment, the event, the heartbeat
                    String line = lines.readLine();
                    if (line == null) break;
                    received.add(line);
                    if (line.isEmpty()) blanks++;
                }
            } catch (Exception e) {
                throw new RuntimeException(e);
            } finally {
                clientGone.set(true); // the reader is closing: tell the handler
            }
        });
        client.start();

        waitUntil("the screen to register", () -> screens.size() == 1);
        publish(screens, "id: 42\nevent: order-paid\ndata: {\"order\":42}\n\n");
        publish(screens, ": heartbeat\n\n"); // in the lesson server, every 15 seconds
        client.join(3000);
        waitUntil("the server to forget the screen", screens::isEmpty);
        server.stop(0);

        for (String line : received) System.out.println(line);
        System.out.println("ok: one event pushed over an open connection, then the server forgot the screen");
    }

    static void publish(List<OutputStream> screens, String text) throws Exception {
        List<OutputStream> targets;
        synchronized (screens) {
            targets = new ArrayList<>(screens);
        }
        for (OutputStream out : targets) {
            out.write(text.getBytes(StandardCharsets.UTF_8));
            out.flush();
        }
    }
}
```

```text
: connected

id: 42
event: order-paid
data: {"order":42}

: heartbeat

ok: one event pushed over an open connection, then the server forgot the screen
```

**Verified here:** `javac Sse1.java && java Sse1` — checked with Java 21.0.13. The departure flag is this one-file demo's substitute for a container disconnect callback, and it is labelled as such in the code; the register-publish-forget bookkeeping around it is the lesson's shape unchanged.

## 5. Rust

Rust's standard library has no HTTP server, so this section writes the smallest possible one by hand over `TcpListener`: read the request head to its blank line, check the route, write the SSE head and the connected comment, register a cloned stream handle, then block reading from the socket — the client sends nothing more, so the read returns 0 exactly when it goes away, and the handler removes its handle (matched by peer address) from the shared list. Publishing writes to each registered clone under the mutex's snapshot; `try_clone` gives each publisher its own handle to the same socket, which is Rust's ownership answer to "many threads, one connection". The client is the mirror image: a `TcpStream`, a hand-written request, the response head consumed line by line, then `read_line` until three blank lines have ended the connected comment, the event and the heartbeat. In production this head-and-stream shape is what `hyper` or Axum manages for you; hand-writing it once is how you learn what their SSE helpers are automating.

Save as `main.rs`, run with `rustc main.rs -o main && ./main`:

```rust
use std::io::{BufRead, BufReader, Read, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::{Duration, Instant};

fn wait_until(what: &str, mut predicate: impl FnMut() -> bool) {
    let deadline = Instant::now() + Duration::from_secs(3);
    while Instant::now() < deadline {
        if predicate() {
            return;
        }
        thread::sleep(Duration::from_millis(10));
    }
    panic!("timed out waiting for {}", what);
}

fn serve_one(mut stream: TcpStream, screens: Arc<Mutex<Vec<TcpStream>>>) {
    // Read the request head first; anything else is not the events route.
    let mut request = Vec::new();
    let mut buf = [0u8; 1024];
    while !request.windows(4).any(|w| w == b"\r\n\r\n") {
        match stream.read(&mut buf) {
            Ok(0) | Err(_) => return,
            Ok(n) => request.extend_from_slice(&buf[..n]),
        }
    }
    let head = String::from_utf8_lossy(&request);
    if !head.starts_with("GET /events ") {
        let _ = stream.write_all(b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n");
        return;
    }
    // SSE is still plain HTTP: a 200 head, then bytes whenever there is news.
    let _ = stream.write_all(
        b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\nCache-Control: no-cache\r\nConnection: keep-alive\r\n\r\n: connected\n\n",
    );
    let _ = stream.flush();
    let Ok(writer) = stream.try_clone() else { return };
    screens.lock().expect("screens lock").push(writer);
    // The client sends nothing more. This read blocks until it goes away,
    // which is the moment to forget the screen, just below.
    let mut sink = [0u8; 64];
    while matches!(stream.read(&mut sink), Ok(n) if n > 0) {}
    let addr = stream.peer_addr().ok();
    let mut screens = screens.lock().expect("screens lock");
    screens.retain(|s| s.peer_addr().ok() != addr);
}

fn publish(screens: &Arc<Mutex<Vec<TcpStream>>>, text: &str) {
    let targets: Vec<TcpStream> = screens.lock().expect("screens lock").iter().map(|s| s.try_clone().expect("clone screen")).collect();
    for mut target in targets {
        let _ = target.write_all(text.as_bytes());
        let _ = target.flush();
    }
}

fn main() {
    let listener = TcpListener::bind("127.0.0.1:0").expect("bind"); // port 0: kernel picks a port
    let addr = listener.local_addr().expect("local addr");
    let screens: Arc<Mutex<Vec<TcpStream>>> = Arc::new(Mutex::new(Vec::new()));
    let serving = Arc::clone(&screens);
    let server = thread::spawn(move || {
        for stream in listener.incoming() {
            let Ok(stream) = stream else { break };
            let screens = Arc::clone(&serving);
            thread::spawn(move || serve_one(stream, screens));
        }
    });

    let received = Arc::new(Mutex::new(Vec::<String>::new()));
    let client_received = Arc::clone(&received);
    let client = thread::spawn(move || {
        let mut stream = TcpStream::connect(addr).expect("connect");
        stream
            .write_all(b"GET /events HTTP/1.1\r\nHost: localhost\r\n\r\n")
            .expect("write request");
        let mut lines = BufReader::new(stream);
        let mut head_line = String::new();
        // Consume the response head (status line, then headers to the blank line).
        loop {
            head_line.clear();
            if lines.read_line(&mut head_line).unwrap_or(0) == 0 {
                break;
            }
            if head_line == "\r\n" || head_line == "\n" {
                break;
            }
        }
        let mut blanks = 0;
        let mut got = Vec::new();
        while blanks < 3 {
            // connected comment, the event, the heartbeat
            let mut line = String::new();
            if lines.read_line(&mut line).unwrap_or(0) == 0 {
                break;
            }
            let line = line.trim_end_matches(['\r', '\n']).to_string();
            if line.is_empty() {
                blanks += 1;
            }
            got.push(line);
        }
        *client_received.lock().expect("received lock") = got;
    });

    wait_until("the screen to register", || screens.lock().expect("screens lock").len() == 1);
    publish(&screens, "id: 42\nevent: order-paid\ndata: {\"order\":42}\n\n");
    publish(&screens, ": heartbeat\n\n"); // in the lesson server, every 15 seconds
    let _ = client.join();
    wait_until("the server to forget the screen", || screens.lock().expect("screens lock").is_empty());
    drop(server);

    for line in received.lock().expect("received lock").iter() {
        println!("{line}");
    }
    println!("ok: one event pushed over an open connection, then the server forgot the screen");
}
```

```text
: connected

id: 42
event: order-paid
data: {"order":42}

: heartbeat

ok: one event pushed over an open connection, then the server forgot the screen
```

**Verified here:** `rustc main.rs -o main && ./main` — checked with Rust 1.96.0. One Rust-specific trap is worth naming: the registered handle is a clone of the connection stream, and the handler thread's own read from its original handle is what detects the departure — two handles, one socket, no shared mutable state beyond the list.

## 6. C#

C#'s production SSE lives in ASP.NET Core, where a handler writes to the response body stream and flushes, and `HttpContext`'s cancellation token is the disconnect signal — the counterpart of Go's context. A one-file console program has no Kestrel project to stand in, so this example hand-writes the HTTP head over a `TcpListener` (as in the previous lesson's C# section) and keeps the lesson's bookkeeping exact: write the head and the connected comment, register the `NetworkStream`, then block reading it — a read returning 0 means the client is gone, and the `finally` removes the stream from the list. That read loop is also the honest C# analogue of the lesson's `req.on("close")`: in ASP.NET Core you would instead await the request-aborted token, and the removal code around it would not change. The client is a real `HttpClient` reading with `ResponseHeadersRead`, so the stream is consumed line by line as it arrives rather than buffered whole — the same discipline a browser's `EventSource` applies.

Save as `Program.cs` (any modern .NET project: `dotnet new console`, replace its `Program.cs`, then `dotnet run`):

```csharp
using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Net.Http;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

static class Program
{
    static readonly List<NetworkStream> Screens = new();
    static readonly object Gate = new();

    static int ScreenCount()
    {
        lock (Gate) return Screens.Count;
    }

    static void Publish(string text)
    {
        List<NetworkStream> targets;
        lock (Gate) targets = new List<NetworkStream>(Screens);
        foreach (NetworkStream stream in targets)
        {
            byte[] bytes = Encoding.UTF8.GetBytes(text);
            stream.Write(bytes, 0, bytes.Length);
            stream.Flush();
        }
    }

    static void ServeOne(TcpClient conn)
    {
        using (conn)
        {
            NetworkStream stream = conn.GetStream();
            var request = new List<byte>();
            byte[] buf = new byte[1024];
            while (Encoding.Latin1.GetString(request.ToArray()).IndexOf("\r\n\r\n", StringComparison.Ordinal) < 0)
            {
                int n = stream.Read(buf, 0, buf.Length);
                if (n <= 0) return;
                request.AddRange(new ArraySegment<byte>(buf, 0, n));
            }
            if (!Encoding.Latin1.GetString(request.ToArray()).StartsWith("GET /events ", StringComparison.Ordinal))
            {
                byte[] notFound = Encoding.ASCII.GetBytes(
                    "HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n");
                stream.Write(notFound, 0, notFound.Length);
                return;
            }
            // SSE is still plain HTTP: a 200 head, then bytes whenever there is news.
            byte[] head = Encoding.ASCII.GetBytes("HTTP/1.1 200 OK\r\n"
                + "Content-Type: text/event-stream\r\nCache-Control: no-cache\r\n"
                + "Connection: keep-alive\r\n\r\n: connected\n\n");
            stream.Write(head, 0, head.Length);
            stream.Flush();
            lock (Gate) Screens.Add(stream);
            try
            {
                // The client sends nothing more. This read blocks until it goes
                // away, which is the moment to forget the screen.
                while (stream.Read(buf, 0, buf.Length) > 0) { }
            }
            catch (Exception)
            {
                // A vanished client is the normal way this loop ends.
            }
            finally
            {
                lock (Gate) Screens.Remove(stream); // forget it, or it leaks forever
            }
        }
    }

    static void WaitUntil(string what, Func<bool> predicate)
    {
        long deadline = Environment.TickCount64 + 3000;
        while (Environment.TickCount64 < deadline)
        {
            if (predicate()) return;
            Thread.Sleep(10);
        }
        throw new Exception($"timed out waiting for {what}");
    }

    static async Task Main()
    {
        var listener = new TcpListener(IPAddress.Loopback, 0); // port 0: kernel picks a port
        listener.Start();
        int port = ((IPEndPoint)listener.LocalEndpoint).Port;
        var server = new Thread(() =>
        {
            while (true)
            {
                TcpClient conn;
                try { conn = listener.AcceptTcpClient(); }
                catch (Exception) { return; }
                new Thread(() => ServeOne(conn)).Start();
            }
        });
        server.Start();
        string url = $"http://127.0.0.1:{port}/events";

        var received = new List<string>();
        var client = Task.Run(async () =>
        {
            using var http = new HttpClient();
            using HttpResponseMessage resp = await http.GetAsync(
                url, HttpCompletionOption.ResponseHeadersRead);
            using var reader = new StreamReader(await resp.Content.ReadAsStreamAsync());
            int blanks = 0;
            while (blanks < 3) // connected comment, the event, the heartbeat
            {
                string? line = await reader.ReadLineAsync();
                if (line == null) break;
                received.Add(line);
                if (line.Length == 0) blanks++;
            }
        });

        WaitUntil("the screen to register", () => ScreenCount() == 1);
        Publish("id: 42\nevent: order-paid\ndata: {\"order\":42}\n\n");
        Publish(": heartbeat\n\n"); // in the lesson server, every 15 seconds
        await client;
        WaitUntil("the server to forget the screen", () => ScreenCount() == 0);
        listener.Stop();

        foreach (string line in received) Console.WriteLine(line);
        Console.WriteLine("ok: one event pushed over an open connection, then the server forgot the screen");
    }
}
```

```text
: connected

id: 42
event: order-paid
data: {"order":42}

: heartbeat

ok: one event pushed over an open connection, then the server forgot the screen
```

**Not run here:** no .NET SDK is installed on the machine this companion was checked on (`dotnet` is not found), so this example is shown unrun and the block above is its expected output, not a captured one. Its Python, Go, Java and Rust twins above produce exactly those lines.

## Why there is no C section

SSE over a raw socket is temptingly close to this lesson — the format is plain text lines, and C needs no library to write them — but that closeness is exactly the trap. The lesson's server is built on an HTTP framework's write-and-flush abstraction with a close event: the parts being taught are the event format, the heartbeat, and the forget-on-close bookkeeping. A C version would first hand-parse the HTTP head and hand-manage a thread per screen plus its socket list, so the SSE idea would arrive as a passenger in a sockets-and-threads exercise that the TCP/IP companions already covered from the other side. C is therefore left out here deliberately, even though writing SSE in raw C is entirely possible. If you are writing C for real, you would put the same register, write-and-flush, and forget-on-read-zero shape around an event-loop or thread-per-connection server — and the format and bookkeeping above transfer unchanged.

## Check your understanding

1. A screen polls every 3 seconds, all day. How many requests does it make in one day of 86,400 seconds?
2. A screen polls every 4 seconds, and an order is paid at a random moment. On average, how long before the screen sees it — and what is the worst case?
3. The rider's phone sends its location every 5 seconds, and the customer's screen shows it live. Which mechanism fits the rider's side, which fits the customer's screen, and why?
4. An SSE response has what `Content-Type`, and what ends each event?
5. An SSE server works for a day, then its memory climbs until it crashes. The code adds each response to a set of screens. What was probably forgotten, and what does the heartbeat have to do with it?

<details>
<summary>Answers — after your attempt</summary>

1. 28,800 requests: 86,400 divided by 3. Nearly all of them answer "nothing new", which is the cost polling pays for its simplicity.
2. Two seconds on average — half the interval, since the payment lands anywhere between two polls — and four seconds at worst, when it lands just after a poll.
3. A WebSocket for the rider's phone, because it sends often and needs a client-to-server direction on an open connection — "I have moved" is not an answer to a question. The customer's screen only listens, so SSE fits it, with `EventSource` reconnecting and sending the last event id after any drop.
4. `text/event-stream`, and a blank line. The blank line is the parser's event boundary; without it, consecutive `id:`, `event:` and `data:` fields blur into one event.
5. Removing the screen from the set when its connection closes — and clearing its heartbeat timer with it. Every departed phone stays registered, its timer keeps firing, and the server keeps writing to dead responses: a slow leak that looks like a memory problem a day later and in no stack trace.

</details>

## Practice — independent task

**In the language you'd most like to use after TypeScript:** rebuild the SSE server from memory — head with `text/event-stream`, a connected comment, one published `order-paid` event with id 42, a heartbeat, and forget-on-disconnect — then connect a client, read the lines, kill the client mid-stream, and reconnect a fresh client. Watch your screen list's size at each step.

**Done when:** the client prints the connected comment, the three event lines and their blank line, and the heartbeat; after the first client dies your list is empty again; and you can point at the line in your code that noticed the departure.

## Before moving on

You can push one-way news over one open HTTP connection in your language, keep it alive with heartbeats, and forget a screen the moment it leaves.

**Recap.** Polling trades requests for delay — 43,200 requests a day at a 2-second poll, news waiting half the interval on average. SSE holds one response open typed `text/event-stream`, writes `id:`/`event:`/`data:` events ended by blank lines, sends `: heartbeat` comments to survive idle-timeout proxies, and lets the browser's `EventSource` reconnect by itself with the last id seen. The server's half of the bargain is bookkeeping: register on connect, flush on publish, and remove on disconnect — through a blocked read in Python, Rust and C#, a cancelled request context in Go, and (in the JDK's built-in server) a container callback this demo substitutes a flag for. WebSockets, which also let the client talk, are the next lesson's hand-built protocol.

**Next.** Back to the course: [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2]] — SSE was easy because it is still HTTP; a WebSocket starts as HTTP and then changes protocol on the same connection. Its companion in other languages is [[backend/02-networking-and-protocols/11-real-time-2/in-other-languages|Real-time 2 in other languages]] — written with the rest of this section's companions ([[backend/02-networking-and-protocols/11-real-time-2/index|lesson 11]]–[[backend/02-networking-and-protocols/14-real-time-5/index|lesson 14]]).

## Related
- [[backend/02-networking-and-protocols/10-real-time-1/index|Real-time 1]] — the main lesson
- [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2]] — building the WebSocket switch by hand
- [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Express: Real-time Updates]] — SSE for the Mama Put kitchen screen, with Redis
- [[architecture/index|Architecture]] — real-time systems at the scale of whole designs
