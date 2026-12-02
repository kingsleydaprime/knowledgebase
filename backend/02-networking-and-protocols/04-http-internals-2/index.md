---
id: e2d96615-6379-4be2-840b-0c61060452da
---

# HTTP Internals 2: Keep-Alive, Chunked Bodies, HTTP/2 and HTTP/3

**Newer HTTP reuses one connection for many requests, can send a body before knowing its length, and from HTTP/2 carries many requests at once.**

## Before you start
<!-- bite: dbbe1cb2-341f-4b83-8bab-82ed698dd921 -->

You should have finished [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]] and have `wire/tiny-http.ts`.

After this lesson you will be able to:

1. Explain keep-alive and why it saves a round trip per request.
2. Read and write a chunked body, with its sizes in hexadecimal.
3. Say what HTTP/2 multiplexing fixes, and what HTTP/3 fixes on top.
4. Say what changes for your backend code (very little) and for your infrastructure (more).

## What changed after HTTP/1.0
<!-- bite: 1a726fe1-73f2-4a22-a479-51f4fa1b3eb3 -->

HTTP Internals 1 built a server that answers once and hangs up. The first HTTP worked that way too, and the web got slow: a page with 30 images paid for 30 handshakes. Every change since then has been about the same two costs from TCP/IP 1: **round trips** and **connections**.

This lesson walks through the fixes in the order they came, and for each says what you, the backend engineer, actually have to do about it.

## Where we stopped
<!-- bite: 91493bec-e2b4-40cd-97cb-76b4915a2925 -->

`tiny-http.ts` sends `Connection: close` and works out the full body before sending it. Both are fine for a menu. Neither is fine for a long report that takes 5 seconds to build, or a phone making 10 calls in a row on a slow network.

## Think of it like this
<!-- bite: 2072d29a-29a1-4392-9d0c-9f47f264d432 -->

You call your friend to ask five questions. HTTP/1.0 is: call, ask one question, hang up, call again. Keep-alive is: stay on the line and ask all five, one after the other. HTTP/2 is: send all five questions as voice notes at once, and he answers them in any order, each answer labelled with its question.

**Where the picture stops working.** In HTTP/2 all those voice notes still travel down one TCP connection. If one piece of the connection gets lost, TCP holds back *everything* behind it until it's resent. HTTP/3 exists to fix exactly that.

## Terms used in HTTP versions
<!-- bite: ba0c8b06-e40e-4571-828c-4d47981b0498 -->

1. **Keep-alive**: This is reusing one TCP connection for many requests, one after another. It's the default in HTTP/1.1.
2. **Chunked transfer encoding**: This is sending a body in pieces, each with its size written in front, ending with a size of 0. It lets you start sending before you know the total length.
3. **Hexadecimal**: This is counting in base 16, with digits 0–9 then a–f. `c` is 12, `10` is 16, `1a` is 26.
4. **Head-of-line blocking**: This is when one slow or lost item at the front of a queue holds up everything behind it.

## More terms used in HTTP versions
<!-- bite: 0e19ff58-9000-4a73-baf8-0f6649341a6b -->

And the three newer versions' words:

5. **HTTP/2**: This is the 2015 version. Same methods, headers and status codes, but sent as binary **frames**, with many requests at once on one connection (**multiplexing**) and compressed headers.
6. **Stream**: This is one request and its response inside an HTTP/2 or HTTP/3 connection. Each has a number, so frames from different streams can interleave.
7. **HTTP/3**: This is HTTP/2's ideas carried over **QUIC (Quick UDP Internet Connections)**, a transport built on UDP instead of TCP, so a lost packet only delays its own stream.

## Keep-alive: stay on the line
<!-- bite: 806f9f89-a572-4856-81e7-ff8a7f47679b -->

With HTTP/1.1, a connection stays open after the response unless one side says `Connection: close`. The client sends the next request on the same socket. That saves the handshake round trip (and with HTTPS, the TLS one too) on every request after the first.

But there's a catch. On one HTTP/1.1 connection, requests go **one at a time**: the client can't send the second until the first answer is fully back. Browsers work around it by opening about 6 connections per site. Server-to-server code (your backend calling a payment API) usually uses a **connection pool**: a set of open connections handed out and returned.

What to do in your backend: make sure your HTTP client for outgoing calls keeps connections alive and pools them. In Node, `fetch` does by default; in many other languages you create one client and reuse it, instead of a new client per call.

## Chunked bodies: send before you know the length
<!-- bite: f7bfdb01-aa14-415c-865d-0d0fd338a54f -->

`Content-Length` must be written *before* the body. But what if you're streaming a report row by row as the database produces it? You don't know the total yet.

Chunked encoding solves it. Instead of one length up front, each piece carries its own length, in hexadecimal, and a zero-length piece ends the body:

![A chunked body: size c (12) then the 12 bytes Jollof rice and a space, size 8 then is ready, then size 0 to finish](../../images/bn-chunked.svg)

`c` is 12 in hexadecimal, the number of bytes in `Jollof rice ` (with its space). `8` is the 8 bytes of `is ready`. The client joins them: `Jollof rice is ready`.

## Step 1: chunked by hand, and by Node
<!-- bite: f107971a-3c7d-4302-a3b7-b186de9e6845 -->

In `wire/`, create `chunked.ts`:

```ts
import http from "node:http";

// Each chunk: its size in hexadecimal, \r\n, the bytes, \r\n. A size of 0 ends the body.
export function encodeChunked(parts: string[]): Buffer {
  const pieces: Buffer[] = [];
  for (const part of parts) {
    const bytes = Buffer.from(part);
    pieces.push(Buffer.from(bytes.length.toString(16) + "\r\n"), bytes, Buffer.from("\r\n"));
  }
  pieces.push(Buffer.from("0\r\n\r\n"));
  return Buffer.concat(pieces);
}

export function decodeChunked(wire: Buffer): Buffer {
  const body: Buffer[] = [];
  let at = 0;
  while (true) {
    const lineEnd = wire.indexOf("\r\n", at);
    if (lineEnd === -1) throw new Error("incomplete chunk size line");
    const size = parseInt(wire.subarray(at, lineEnd).toString("latin1"), 16);
    if (Number.isNaN(size)) throw new Error("bad chunk size");
    if (size === 0) return Buffer.concat(body);
    const start = lineEnd + 2;
    body.push(wire.subarray(start, start + size));
    at = start + size + 2; // skip the bytes and their \r\n
  }
}

// Node switches to chunked by itself when you write before you know the length.
export function startServer(port = 8080): http.Server {
  const server = http.createServer((req, res) => {
    res.setHeader("Content-Type", "text/plain");
    res.write("Jollof rice ");
    setTimeout(() => res.end("is ready"), 50); // the rest comes later
  });
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startServer().on("listening", () => console.log("listening on http://localhost:8080"));
}
```

## Step 1: who writes the chunk sizes
<!-- bite: 68db1d8f-2969-4532-829f-8a3ff5c9f88b -->

The server at the bottom never writes a chunk size itself. Node sees `res.write` called before `res.end` with no `Content-Length` set, so it switches to `Transfer-Encoding: chunked` and writes the sizes for you. The lab's test reads the raw bytes off the socket to prove it sends exactly `c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n`.

Run `node chunked.ts`, then in another terminal:

```bash
curl -v --raw http://localhost:8080/
```

`--raw` stops curl joining the chunks, so you see the sizes. Notice the pause: `Jollof rice ` arrives, then 50 ms later `is ready`.

**Done when** `curl --raw` shows `c`, `8` and `0` lines, and you can say what each means.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py http-internals-2/typescript` runs the tests and checks this page still shows the same code.

## HTTP/2: many requests at once
<!-- bite: ae9fc4e7-779e-47c2-99b8-a220ffe06af0 -->

The phone needs the menu, the prices and a photo. On one HTTP/1.1 connection that's three round trips in a row. HTTP/2 splits every request and response into small binary frames tagged with a stream number, so all three travel together:

![Three requests at 100 ms each: HTTP/1.1 on one connection takes 300 ms, HTTP/2 sends them together and finishes in 100 ms](../../images/bn-h1-vs-h2.svg)

At a 100 ms round trip, three requests in a row take 300 ms. Multiplexed, they take about 100 ms. HTTP/2 also compresses headers (HPACK), which matters because the same cookies and tokens go out on every request.

## HTTP/2 and your backend
<!-- bite: c778d828-09c9-45ec-b4bd-7564d9d38316 -->

What to do in your backend: usually **nothing in your code**. Methods, paths, headers and status codes are the same. In most setups the load balancer or reverse proxy (nginx, Caddy, a cloud load balancer) speaks HTTP/2 to the phone and plain HTTP/1.1 to your app on the private network. gRPC, which you'll meet in [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]], is the big exception: it needs HTTP/2 all the way.

## HTTP/3: when TCP itself is the queue
<!-- bite: 39513583-c91d-4a55-9972-db45094f850c -->

HTTP/2 fixed the queue inside HTTP but kept one underneath. TCP delivers bytes in order, so if one packet is lost, every stream waits for it to be resent, even streams whose data already arrived. On a good fibre line that's rare. On a phone moving between a weak 4G signal and Wi-Fi, it's constant.

HTTP/3 runs over QUIC, on UDP. QUIC does its own reliability *per stream*, so a lost packet only delays the stream it belonged to. It also merges the transport and TLS handshakes into one round trip, and a connection can survive the phone changing networks.

What to do in your backend: again, this lives at the edge. Your CDN or load balancer offers HTTP/3 to clients; your app rarely knows. You do need UDP port 443 open if you terminate it yourself.

## Your project so far
<!-- bite: faf77b32-5874-4299-811c-1dc2e925a7cc -->

```text
wire/
  order-server.ts and friends   the TCP order line server
  tiny-http.ts                  HTTP/1.1 on raw TCP
  chunked.ts                    chunked encode/decode, and a server that streams
```

## Check your understanding
<!-- bite: f5190970-7286-4ba4-9d40-d973be557998 -->

Try each one before you open the answer.

1. <!-- q: exact id="d9b6ff13" answer="1a" accept="1A|0x1a" -->
   A chunk holds 26 bytes. What size line, in hexadecimal, goes in front of it?

   <details><summary>Answer</summary>

   `1a`. 26 = 1 × 16 + 10, and 10 is `a`.

   </details>

2. <!-- q: exact id="e90522de" answer="200" accept="200 ms|200ms" -->
   A phone makes 4 requests on one HTTP/1.1 keep-alive connection, each waiting for the previous answer. The round trip is 50 ms and the server answers instantly. How many milliseconds until all 4 answers are back (ignore the handshake)?

   <details><summary>Answer</summary>

   200 ms: four round trips in a row, 4 × 50. With HTTP/2 multiplexing it would be about 50 ms.

   </details>

3. <!-- q: mcq id="caa968fa" -->
   Which problem does HTTP/3 fix that HTTP/2 does not?

   - [ ] requests on one connection have to wait for each other
   - [x] one lost TCP packet holds up every stream on the connection
   - [ ] headers are sent uncompressed
   - [ ] bodies need a `Content-Length`

   <details><summary>Answer</summary>

   Head-of-line blocking in TCP. HTTP/2 already multiplexes and compresses headers, but all its streams share one TCP byte stream. QUIC recovers lost packets per stream.

   </details>

4. <!-- q: mcq id="7f878d6e" -->
   Your Express app sits behind a load balancer that serves HTTP/2 and HTTP/3 to phones. What must you change in your route handlers?

   - [x] nothing: the load balancer talks HTTP/1.1 to the app, and HTTP semantics are the same
   - [ ] rewrite handlers to send binary frames
   - [ ] add a stream number to each response
   - [ ] switch every endpoint to chunked encoding

   <details><summary>Answer</summary>

   Nothing. Versions 2 and 3 change how messages are carried, not what they mean, and the edge usually translates.

   </details>

5. <!-- q: open id="aeb9a416" -->
   When does a backend send a chunked response instead of setting `Content-Length`?

   <details><summary>Answer</summary>

   When it starts sending before it knows the total size: streaming a large export or report as rows are produced, or a server that writes the first part of an answer while the rest is still being made. Each chunk carries its own size, and a 0-size chunk marks the end.

   </details>

## Before moving on
<!-- bite: e23d7622-951c-4528-a206-c8d703812fcc -->

Every byte in these four lessons has crossed the network in plain text. Anyone on the same café Wi-Fi could read Ada's order and her token. In [[backend/02-networking-and-protocols/05-tls-1/index|TLS 1]] we see what HTTPS adds, and what it costs in round trips.

## Related
<!-- bite: 0dddaa16-f001-4365-9d0e-3afef1e2238b -->

- [[networking/11-http-evolution/index|Networking: HTTP and Its Evolution]]: HTTP/1.0 to HTTP/3 in depth.
- [[networking/13-quic-and-modern-transport|Networking: QUIC and Modern Transport]]: how QUIC does reliability per stream.
- [[networking/15-network-performance|Networking: Network Performance]]: why round trips, not bandwidth, decide most latency.

## About this lesson
<!-- bite: 555e6c4c-d9b1-49d7-8f64-6a4a6c1b6237 -->

- **Level:** intermediate. Part 2 of 2 on HTTP internals, in backend section 02.
- **Checked:** the lab's tests encode and decode `c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n` and read those exact bytes from Node's own server. The 300 ms and 100 ms in the picture are asserted by `scripts/diagrams/backend_networking.py`; they're an idealised case (instant server, no bandwidth limit), not a measurement.
