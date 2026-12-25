---
id: a0533c61-5467-4502-962b-a8142d1db4b3
---

# Real-time 2: The WebSocket Handshake by Hand

**A WebSocket starts as an HTTP request asking to upgrade; the server answers `101` with a value made from the client's key, and the protocol switches.**

## Before you start
<!-- bite: 61836665-f41a-441a-a746-d8a954247436 -->

You should have finished [[backend/02-networking-and-protocols/10-real-time-1/index|Real-time 1]] and [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]] (you've parsed an HTTP request by hand). You need Node.js 23.6 or later, which has a WebSocket client built in.

After this lesson you will be able to:

1. Read the upgrade request and the `101` answer, header by header.
2. Compute `Sec-WebSocket-Accept` from `Sec-WebSocket-Key`, by hand and in code.
3. Accept a real WebSocket connection on a plain Node HTTP server, with no library.
4. Say what the handshake protects against, and what it doesn't.

## What the WebSocket handshake is
<!-- bite: 998974f4-7974-4fa5-b6bc-c65106c7b275 -->

Real-time 1 said a WebSocket "starts as HTTP and then switches". That switch is the handshake. It exists so WebSockets can use port 80 or 443, pass through the same load balancers as your API, and carry the same cookies, while making sure a server really means to speak WebSocket and isn't fooled by a confused HTTP client.

Libraries like `ws` (Node), `tokio-tungstenite` (Rust) or `gorilla/websocket` (Go) do this for you. We're doing it by hand once, so that when a WebSocket fails to connect behind a proxy, you know exactly which header to look for.

## Where we stopped
<!-- bite: f34b637b-1e40-42d4-b941-a13d4b556524 -->

`wire/sse.ts` pushes events one way. The kitchen screen also needs to talk back ("order 42 started"), so we need a WebSocket. Step one is getting the connection open.

## Think of it like this
<!-- bite: 745dfa3d-a7a1-4a52-9080-d90f52c79aa0 -->

You phone a company's main line (HTTP) and say, "I'd like to switch to the private line. My code word is *blue-mango*." The receptionist does a calculation only real staff know, and answers: "Switching you now. My answer is *7-tiger-9*." You do the same calculation, and if your answer matches, you know a real member of staff picked up, not a recorded message. From then on you're on the private line, and nobody's following the main line's script any more.

**Where the picture stops working.** The calculation isn't a secret, it's in a public standard. It doesn't prove *who* the server is (that's TLS's job). It only proves the server understood a WebSocket request and wasn't some old HTTP server or cache replaying an answer.

## Terms used in the handshake
<!-- bite: eb884861-4fdf-493a-a9d9-526885a084e0 -->

1. **Upgrade**: This is an HTTP/1.1 mechanism where the client asks to switch the connection to another protocol, with `Connection: Upgrade` and `Upgrade: websocket`.
2. **`101 Switching Protocols`**: This is the status code that says "yes, switching". After its blank line, there's no more HTTP on this connection.
3. **`Sec-WebSocket-Key`**: This is 16 random bytes, base64-encoded, that the client sends.
4. **`Sec-WebSocket-Accept`**: This is the server's answer: the key joined to a fixed string, hashed with SHA-1, then base64-encoded.
5. **SHA-1 (Secure Hash Algorithm 1)**: This is a hash function: it turns any input into 20 bytes, and the same input always gives the same 20 bytes.
6. **Base64**: This is a way to write any bytes using only letters, digits, `+` and `/`, so they can go in a header.
7. **`ws://` and `wss://`**: These are WebSocket addresses. `wss://` is WebSocket over TLS, like `https://`, and is what you use in production.
8. **`Origin`**: This is the header a browser adds saying which website the page that opened the connection came from.

## The handshake on the wire
<!-- bite: e7339c9a-6c08-4df9-9884-012b5ede618d -->

![The WebSocket handshake: an HTTP GET asking to upgrade with Sec-WebSocket-Key, a 101 Switching Protocols answer with the matching Sec-WebSocket-Accept, then frames in both directions](../../images/bn-ws-handshake.svg)

The kitchen screen sends:

```http
GET /live HTTP/1.1
Host: api.mamaput.example
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13
Origin: https://kitchen.mamaput.example
```

## The server's answer
<!-- bite: e15d28ce-9450-4f50-9ac3-f8befc81282d -->

The server answers, and this blank line is the last HTTP the connection ever sees:

```http
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

## Working out the accept value
<!-- bite: f6260650-5edb-4f74-9e0f-c53519c74da4 -->

The rule, from the WebSocket standard (RFC 6455): join the key to the fixed string `258EAFA5-E914-47DA-95CA-C5AB0DC85B11`, take the SHA-1 hash of that text, and base64-encode the 20 bytes.

$$\text{accept} = \operatorname{base64}\big(\operatorname{SHA1}(\text{key} \mathbin{\Vert} \texttt{258EAFA5-E914-47DA-95CA-C5AB0DC85B11})\big)$$

The handshake picture above shows each piece in place: the key going out in the request, the accept value coming back in the `101`. Here $\Vert$ means "joined end to end". For the key above:

1. Join: `dGhlIHNhbXBsZSBub25jZQ==258EAFA5-E914-47DA-95CA-C5AB0DC85B11`
2. SHA-1: 20 bytes, starting `b3 7a 4f 2c`...
3. Base64: `s3pPLMBiTxaQ9kYGzzhZRbK+xOo=`

## Working it out yourself
<!-- bite: f8cf88f9-3a63-49c8-a1f9-fd64f8e67155 -->

You can do the same sum in a terminal:

```bash
printf '%s' 'dGhlIHNhbXBsZSBub25jZQ==258EAFA5-E914-47DA-95CA-C5AB0DC85B11' | openssl sha1 -binary | base64
```

The client does the same sum and refuses the connection if the answers differ. Since the key is fresh and random each time, a cache or a plain HTTP server can't fake a matching answer by accident.

## Step 1: accept a WebSocket with no library
<!-- bite: f375e53b-c109-4cc8-8b90-c18aeaf4c327 -->

In `wire/`, create `ws-handshake.ts`:

```ts
import http from "node:http";
import crypto from "node:crypto";
import type { Duplex } from "node:stream";

const GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"; // fixed by the WebSocket standard, RFC 6455

export function acceptValue(key: string): string {
  return crypto.createHash("sha1").update(key + GUID).digest("base64");
}

export function startServer(port = 8080) {
  const open = new Set<Duplex>();
  const server = http.createServer((req, res) => {
    res.writeHead(426, { Upgrade: "websocket" }).end("this address only speaks WebSocket");
  });

  server.on("upgrade", (req, socket) => {
    const key = req.headers["sec-websocket-key"];
    if (req.headers.upgrade?.toLowerCase() !== "websocket" || typeof key !== "string") {
      socket.end("HTTP/1.1 400 Bad Request\r\n\r\n");
      return;
    }
    socket.write(
      "HTTP/1.1 101 Switching Protocols\r\n" +
      "Upgrade: websocket\r\n" +
      "Connection: Upgrade\r\n" +
      `Sec-WebSocket-Accept: ${acceptValue(key)}\r\n\r\n`,
    );
    // From here on this socket carries WebSocket frames, not HTTP (next lesson).
    open.add(socket);
    socket.on("close", () => open.delete(socket));
    socket.on("error", () => socket.destroy());
  });

  function stop(): void {
    for (const s of open) s.destroy();
    server.close();
  }

  server.listen(port);
  return { server, stop };
}
```

## Step 1: how the upgrade handler works
<!-- bite: 211e03a6-35a6-4810-9b1c-1e23b7e8c513 -->

Here is how the upgrade handler works:

1. Node's HTTP server parses the request as usual. When it sees `Upgrade:`, it doesn't call the normal handler; it fires the **`upgrade`** event and hands you the raw TCP socket.
2. We check it really is a WebSocket upgrade with a key, or answer `400`.
3. We write the `101` response straight onto the socket, by hand, with the accept value.
4. A plain HTTP request to the same address gets `426 Upgrade Required`.
5. After the `101`, the socket is ours. Frames come next lesson; for now we just keep it open.

## Step 2: connect a real client
<!-- bite: 51d3072f-fce2-4fc7-8fa9-f8a3f906a0f8 -->

Add a start line at the bottom of `ws-handshake.ts` and run it:

```ts
if (import.meta.main) startServer().server.on("listening", () => console.log("ws://localhost:8080/live"));
```

Then in another terminal, with Node's built-in client:

```bash
node -e 'const ws = new WebSocket("ws://localhost:8080/live"); ws.onopen = () => { console.log("open!"); process.exit(0) }; ws.onerror = (e) => console.log("failed", e.message)'
```

You should see `open!`. Now break it on purpose: change one character of `GUID` in your file, restart, and run the client again. It fails, because the accept value no longer matches. Put it back.

## Step 2: the raw handshake in curl
<!-- bite: ab1818e3-a3de-4e4b-ab59-189657706c3e -->

You can also see the raw handshake with `curl`:

```bash
curl -i -N -H 'Connection: Upgrade' -H 'Upgrade: websocket' \
  -H 'Sec-WebSocket-Version: 13' -H 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==' \
  http://localhost:8080/live
```

You get the `101` with `s3pPLMBiTxaQ9kYGzzhZRbK+xOo=`, and then curl just waits, because the connection is no longer HTTP.

**Done when** the Node client prints `open!`, it fails with a wrong `GUID`, and `curl` shows the `101` with the accept value you worked out by hand.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py real-time-2/typescript` checks the RFC example, connects Node's own `WebSocket` client, checks plain HTTP gets 426, and checks this page still shows the same code.

## What the handshake doesn't do
<!-- bite: b2582565-ea50-4e04-bdb8-10fd397e782b -->

1. **It isn't login.** Anyone can do the sum. You still have to check who's connecting: [[backend/02-networking-and-protocols/13-real-time-4/index|part 4]] does auth on connect.
2. **It doesn't check where the page came from.** Browsers send cookies with WebSocket upgrades, and the same-origin rules that protect your REST API with CORS *don't apply*. A page on `evil.example` can open a WebSocket to your server with the user's cookies attached. That's called cross-site WebSocket hijacking. **Check the `Origin` header** against your own sites before you send `101`.
3. **It isn't encryption.** Use `wss://` in production. Many proxies also mangle unencrypted WebSocket traffic; over TLS they can't see it to mangle it.
4. **Proxies must pass it through.** nginx, for example, needs `proxy_http_version 1.1` and to forward the `Upgrade` and `Connection` headers, or the upgrade silently becomes a normal request. "WebSocket works locally but not in production" is very often this.

## Check your understanding
<!-- bite: f2a1e622-191a-47bd-bb7b-a9b41ed92726 -->

Try each one before you open the answer.

1. <!-- q: exact id="a887d74c" answer="101" -->
   What status code does a server send to accept a WebSocket upgrade?

   <details><summary>Answer</summary>

   101 Switching Protocols.

   </details>

2. <!-- q: exact id="66cb9bf7" answer="HSmrc0sMlYUkAGmm5OPpG2HaGWk=" -->
   A client sends `Sec-WebSocket-Key: x3JJHMbDL1EzLkh9GBhXDw==`. Using the rule base64(SHA-1(key + `258EAFA5-E914-47DA-95CA-C5AB0DC85B11`)), what must `Sec-WebSocket-Accept` be? Use the `openssl` command from the lesson.

   <details><summary>Answer</summary>

   `HSmrc0sMlYUkAGmm5OPpG2HaGWk=`. From `printf '%s' 'x3JJHMbDL1EzLkh9GBhXDw==258EAFA5-E914-47DA-95CA-C5AB0DC85B11' | openssl sha1 -binary | base64`.

   </details>

3. <!-- q: mcq id="16251cda" -->
   A page on `https://evil.example` opens `new WebSocket("wss://api.mamaput.example/live")` while the user is logged in to Mama Put. What should stop it?

   - [ ] CORS, as for `fetch`
   - [ ] the `Sec-WebSocket-Accept` check
   - [x] the server checking the `Origin` header before accepting
   - [ ] TLS

   <details><summary>Answer</summary>

   The `Origin` check. CORS doesn't apply to WebSockets, the accept sum isn't secret, and TLS only encrypts. The browser does send `Origin: https://evil.example`, so the server can refuse.

   </details>

4. <!-- q: mcq id="0126a78d" -->
   WebSockets work on your laptop, but behind nginx in production every connection gets a normal `200` or `404` instead of `101`. What's the likely cause?

   - [ ] the certificate expired
   - [x] nginx isn't forwarding the `Upgrade` and `Connection` headers
   - [ ] the accept value is wrong
   - [ ] the server needs HTTP/3

   <details><summary>Answer</summary>

   The proxy dropped the upgrade headers (and may be speaking HTTP/1.0 upstream), so the app saw an ordinary `GET`.

   </details>

5. <!-- q: open id="405f5cff" -->
   Why does the WebSocket handshake use a random key and a computed answer at all, when it isn't a password?

   <details><summary>Answer</summary>

   To prove the server actually understood a WebSocket request, rather than an ordinary HTTP server, a cache or a misbehaving proxy answering. A fresh random key means an old or cached response can't match, so the client only switches protocol when a real WebSocket server deliberately agreed.

   </details>

## Before moving on
<!-- bite: cfd6f9d3-be33-42a4-b614-769a55327507 -->

The connection is open, but nobody can say anything yet. WebSocket messages travel as **frames**: a couple of header bytes, a length, a mask, then the data. In [[backend/02-networking-and-protocols/12-real-time-3/index|Real-time 3]] we unmask a frame byte by byte, write an echo server, and send it messages from a real client.

## Related
<!-- bite: a5f079d6-ce24-4d13-b628-e7dff40480e0 -->

- [[backend/08-cross-cutting/06-security-headers-and-cors-2/index|Security Headers and CORS 2]]: why CORS protects `fetch` but not WebSockets.
- [[networking/11-http-evolution/index|Networking: HTTP and Its Evolution]]: the Upgrade mechanism in HTTP/1.1.

## About this lesson
<!-- bite: e42eae53-5cfa-47c6-900b-ef6e2a329d51 -->

- **Level:** intermediate. Part 2 of 5 on real-time, in backend section 02.
- **Checked:** the accept value `s3pPLMBiTxaQ9kYGzzhZRbK+xOo=` for the RFC 6455 example key is asserted by the lab and by `scripts/diagrams/backend_networking.py`; the quiz's second key was worked out with the same rule. The lab's test opens a connection with Node's built-in `WebSocket` client against the hand-written handshake.
