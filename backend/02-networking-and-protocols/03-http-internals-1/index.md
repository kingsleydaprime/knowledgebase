---
id: a483a88f-e95c-4181-ab02-ab35a57e10b4
---

# HTTP Internals 1: The Message on the Wire

**An HTTP message is plain text on a TCP connection: a first line, some header lines, a blank line, then a body whose length a header gives.**

## Before you start
<!-- bite: 40e224d5-a954-4a77-8700-91b70d1ebae9 -->

You should have finished [[backend/02-networking-and-protocols/02-tcp-ip-2/index|TCP/IP 2]]: you know TCP is a byte stream and why messages need framing. You need Node.js 23.6 or later, and `curl`.

After this lesson you will be able to:

1. Read a raw HTTP request and response, line by line.
2. Explain how a server knows where the headers end and where the body ends.
3. Write an HTTP server on plain TCP that `curl`, `fetch` and a browser can all talk to.
4. Explain why `Content-Length` counts bytes, not letters.

## What HTTP is on the wire
<!-- bite: de4ff39a-8df3-436f-93c9-d6f27e71b204 -->

Every framework you'll use (Express, Axum, Django) hands you a tidy `req` object with `req.method`, `req.headers` and `req.body`. Somebody had to make that object from bytes. This lesson is that somebody: you'll take the line buffer idea from TCP/IP 2 and use it to parse real HTTP.

Once you've done it by hand, a whole class of bugs stops being mysterious: a request body that is "empty", a `Content-Length` mismatch, a client hanging forever, a header your proxy dropped.

## Where we stopped
<!-- bite: e6fa6c2f-1a4e-477b-a1c4-716ae0870a86 -->

`wire/order-server.ts` speaks our own little protocol: one `ORDER jollof 2` per line. Only `nc` understands it. A browser, a phone app or `curl` speaks HTTP, so to them our server is useless. We'll keep the same idea (read bytes, find where the message ends, answer) but use HTTP's rules.

## Think of it like this
<!-- bite: 468f35c7-e2ed-4f64-bd11-71748bc1f77b -->

Filling a form at the bank: the top line is what you want ("Withdrawal"). Then there are boxes: name, account number, how much. Then you leave a gap, and below it you attach the documents. And in one box you write "3 pages attached", so the cashier knows when she has them all.

That's an HTTP request. The top line is the request line, the boxes are headers, the gap is a blank line, the attachments are the body, and "3 pages attached" is `Content-Length`.

**Where the picture stops working.** The cashier can look at the pages. A server can only count bytes as they arrive. If the form says 25 bytes and only 20 have come, it must wait, and it can't tell "slow network" from "the client lied" without a timeout.

## Terms used in HTTP messages
<!-- bite: 7bc559ce-de5c-4606-b080-48690ff9e5a3 -->

1. **HTTP (Hypertext Transfer Protocol)**: This is the set of rules browsers, apps and servers use to ask for things and answer. HTTP/1.1, the version here, is plain text.
2. **Request line**: This is the first line of a request: the method, the path and the version, like `POST /orders HTTP/1.1`.
3. **Method**: This is the verb saying what you want done: `GET` reads, `POST` creates, `PUT` and `PATCH` change, `DELETE` removes.
4. **Header**: This is one `Name: value` line of extra information, like `Host: mamaput.example` or `Content-Type: application/json`. Header names ignore capital letters.

## More terms used in HTTP messages
<!-- bite: 24deec32-c228-422d-bce7-13c42757ef5c -->

Four more, about the body and the answer:

5. **Body**: This is the data after the headers, like the JSON of a new order. A `GET` usually has none.
6. **Status line**: This is the first line of a response: the version, a status code and a reason, like `HTTP/1.1 201 Created`.
7. **Status code**: This is the three-digit number saying how it went. 2xx is success, 3xx is "look elsewhere", 4xx is "you, the client, got it wrong", and 5xx is "the server got it wrong".
8. **CRLF**: This is the two bytes `\r\n` (carriage return, line feed) that end every line in HTTP's head.

## The request, byte by byte
<!-- bite: 37fe9f80-3b5e-4299-a779-b392500743ff -->

Here is the request a phone sends to place an order:

![An HTTP request on the wire: request line, three headers, a blank line, then a 25-byte JSON body](../../images/bn-http-anatomy.svg)

## How a server reads it
<!-- bite: 60d721bb-95e8-4540-9a9a-24d5a5ddcf8c -->

A server reads it top to bottom:

1. Read until `\r\n`. That's the request line: method `POST`, path `/orders`.
2. Keep reading lines. Each is a header, until you reach an **empty line**, which means `\r\n\r\n` in a row. The headers are over.
3. Look at `Content-Length: 25`. Read exactly 25 more bytes. That's the body. Anything after it belongs to the *next* request.

The blank line is the delimiter from TCP/IP 2, and `Content-Length` is the length prefix. HTTP uses both framing rules: one for the head, one for the body.

## Step 1: an HTTP server on raw TCP
<!-- bite: e21a8805-dc6a-413e-82cd-c947ec19106b -->

In `wire/`, create `tiny-http.ts`:

```ts
import net from "node:net";

export type Request = { method: string; path: string; headers: Record<string, string>; body: string };

// "POST /orders HTTP/1.1\r\nHost: ...\r\n..." -> method, path and headers.
export function parseHead(head: string): Omit<Request, "body"> {
  const [requestLine, ...headerLines] = head.split("\r\n");
  const [method, path] = requestLine.split(" ");
  const headers: Record<string, string> = {};
  for (const line of headerLines) {
    const colon = line.indexOf(":");
    headers[line.slice(0, colon).trim().toLowerCase()] = line.slice(colon + 1).trim();
  }
  return { method, path, headers };
}

export function respond(status: number, reason: string, body: string): string {
  return (
    `HTTP/1.1 ${status} ${reason}\r\n` +
    `Content-Type: application/json\r\n` +
    `Content-Length: ${Buffer.byteLength(body)}\r\n` + // bytes, not characters
    `Connection: close\r\n` +
    `\r\n` +
    body
  );
}

function route(req: Request): string {
  if (req.method === "GET" && req.path === "/menu") {
    return respond(200, "OK", JSON.stringify({ jollof: "₦1500", suya: "₦2000" }));
  }
  if (req.method === "POST" && req.path === "/orders") {
    try {
      const order = JSON.parse(req.body);
      return respond(201, "Created", JSON.stringify({ dish: order.dish, qty: order.qty }));
    } catch {
      return respond(400, "Bad Request", JSON.stringify({ error: "body is not JSON" }));
    }
  }
  return respond(404, "Not Found", JSON.stringify({ error: "no such page" }));
}

export function startServer(port = 8080): net.Server {
  const server = net.createServer((socket) => {
    let data = Buffer.alloc(0);
    socket.on("data", (chunk: Buffer) => {
      data = Buffer.concat([data, chunk]);
      const end = data.indexOf("\r\n\r\n");
      if (end === -1) return; // the headers haven't all arrived yet
      const head = parseHead(data.subarray(0, end).toString("latin1"));
      const length = Number(head.headers["content-length"] ?? 0);
      const body = data.subarray(end + 4);
      if (body.length < length) return; // the body hasn't all arrived yet
      socket.end(route({ ...head, body: body.subarray(0, length).toString("utf8") }));
    });
    socket.on("error", () => socket.destroy());
  });
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startServer().on("listening", () => console.log("listening on http://localhost:8080"));
}
```

## Step 1: following one request
<!-- bite: 81cc248f-c2b6-48d5-899e-6b16dfcc4473 -->

Follow one request through `startServer`:

1. Bytes arrive and pile up in `data`, exactly like the line buffer.
2. Until `\r\n\r\n` shows up, we wait: the headers aren't complete.
3. Then we parse the head, read `content-length`, and wait again until that many body bytes have arrived.
4. `route` picks an answer, and `respond` writes the status line, headers, blank line and body.

`Connection: close` tells the client we'll hang up after this answer. That keeps this server simple. The next lesson is about *not* hanging up.

## Step 2: bytes, not letters
<!-- bite: 02aadfcf-5514-4a07-a344-7b9ae29488a2 -->

Look at `Buffer.byteLength(body)` in `respond`. Why not `body.length`?

Our menu says `₦1500`. That's 5 characters, but the naira sign is 3 bytes in UTF-8, so it's **7 bytes**. If we sent `Content-Length: 5`, the client would stop reading after `₦15`, and the last two bytes would be taken as the start of the next response. That's the kind of bug that only shows up in production, with real prices.

Remember this one: **lengths on the wire are always in bytes.**

## Step 3: talk to it
<!-- bite: ffdb50f5-bf6c-4903-be6c-f5ceebfea27c -->

Run `node tiny-http.ts`, then in another terminal:

```bash
curl -v http://localhost:8080/menu
curl -v -X POST http://localhost:8080/orders -d '{"dish":"jollof","qty":2}'
curl -v -X POST http://localhost:8080/orders -d 'jollof please'
curl -v http://localhost:8080/nope
```

`-v` prints the request lines (starting `>`) and the response lines (starting `<`). Find the request line, the `Content-Length` curl worked out for your body, and your own `HTTP/1.1 201 Created` coming back. Then open `http://localhost:8080/menu` in a browser: a real browser is talking to your own HTTP parser.

**Done when** the four `curl` commands give 200, 201, 400 and 404, and you can point at the blank line in `curl -v`'s output.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py http-internals-1/typescript` runs the tests (Node's own `fetch` is the client) and checks this page still shows the same code.

## What this server still gets wrong
<!-- bite: d94179a2-7d39-43b6-a475-3440332dc864 -->

It's 50 lines, so a lot is missing, and every missing piece is something your framework does for you:

1. **No limits.** A client can send a 10 GB body, or headers that never end. Real servers cap both (Node: 16 KB of headers by default) and answer `413` or `431`.
2. **No timeouts.** We dropped the idle timeout from TCP/IP 2. A client that sends half a request holds the socket forever.
3. **One request per connection.** Reusing the connection is next lesson.
4. **Doesn't check `Content-Type` or the `Host` header.**

So never ship a hand-rolled parser. The point was to see what the framework does, not to replace it.

## Your project so far
<!-- bite: 2e12b7a6-1dfc-4206-ac94-af5ffee74f60 -->

```text
wire/
  answer.ts, line-buffer.ts, order-server.ts   the TCP order line server
  tiny-http.ts                                 an HTTP/1.1 server on raw TCP: /menu, /orders
```

## Check your understanding
<!-- bite: 67e45a39-e99d-447f-8614-f1d59aff8a43 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8a291ef7" -->
   How does an HTTP/1.1 server know the headers are finished?

   - [ ] the `Content-Length` header says so
   - [x] it reads an empty line: `\r\n\r\n`
   - [ ] the TCP connection closes
   - [ ] the first `{` of the body

   <details><summary>Answer</summary>

   An empty line, the bytes `\r\n\r\n`. `Content-Length` is for the body, which comes after.

   </details>

2. <!-- q: exact id="fe9b056a" answer="8" -->
   A response body is `"₦250"`, quotes included (a JSON string). The naira sign takes 3 bytes in UTF-8 and every other character takes 1. What `Content-Length` must the server send?

   <details><summary>Answer</summary>

   8. There are six characters: `"`, `₦`, `2`, `5`, `0`, `"`. Five of them are 1 byte each and `₦` is 3, so 5 + 3 = 8.

   </details>

3. <!-- q: gap id="a942c04e" answers="4xx|400s;5xx|500s" -->
   A request with a body that isn't valid JSON should get a status in the ___ range. A server crash while handling a good request should give one in the ___ range.

   <details><summary>Answer</summary>

   4xx (the client sent something wrong, here 400 Bad Request) and 5xx (the server failed, such as 500 Internal Server Error).

   </details>

4. <!-- q: mcq id="17324b42" -->
   A server reads the head of a request with `Content-Length: 40`, but only 25 body bytes have arrived so far. What should it do?

   - [ ] treat the 25 bytes as the whole body
   - [ ] answer 400 straight away
   - [x] wait for 15 more bytes, with a timeout
   - [ ] close the connection

   <details><summary>Answer</summary>

   Wait. TCP may deliver the body in several chunks. The timeout stops a client that never sends the rest from holding the connection forever.

   </details>

5. <!-- q: open id="39654133" -->
   Why does `Content-Length` count bytes instead of characters?

   <details><summary>Answer</summary>

   The server reads bytes off a TCP stream and doesn't know the text encoding while it's counting. Characters can be 1 to 4 bytes in UTF-8 (₦ is 3), so a character count would make it stop early or read into the next message.

   </details>

## Before moving on
<!-- bite: 1b4cf595-59b2-4aa4-a510-b652002c884d -->

Our server hangs up after every answer, so every request pays for a new handshake (TCP/IP 1 showed that costs a round trip). In [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2]] we keep connections open, send bodies whose length we don't know yet, and see what HTTP/2 and HTTP/3 change.

## Related
<!-- bite: dfb12a54-1240-477b-812c-db2e4d8d4c0f -->

- [[networking/11-http-evolution/index|Networking: HTTP and Its Evolution]]: the full history and every version.
- [[backend/01-foundations/02-http-servers/index|HTTP Servers]]: routing and middleware, the layer above what you built here.
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: choosing methods, paths and status codes well.

## About this lesson
<!-- bite: c79b4f55-418f-4efa-b699-0969096af7b5 -->

- **Level:** beginner to intermediate. Part 1 of 2 on HTTP internals, in backend section 02.
- **Checked:** the lab's tests send real requests with Node's `fetch` (200, 201, 400, 404) and check that `₦1500` is sent with `Content-Length: 7`. The 25-byte body in the picture is asserted by `scripts/diagrams/backend_networking.py`. Node's 16 KB header limit is its default `--max-http-header-size`.
