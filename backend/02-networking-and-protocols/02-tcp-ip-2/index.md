---
id: f38fc909-8fee-49b1-bc33-b1fa16fee200
---

# TCP/IP 2: Byte Streams, Timeouts and Connection Limits

**TCP delivers a stream of bytes, not separate messages, so your server must find where each message ends and limit what each connection can cost.**

## Before you start
<!-- bite: aa8355ee-eca7-428e-8899-75a1c586d454 -->

You should have finished [[backend/02-networking-and-protocols/01-tcp-ip-1/index|TCP/IP 1]] and have `wire/order-server.ts` running.

After this lesson you will be able to:

1. Explain why one `data` event isn't one message, and fix it with framing.
2. Refuse a line that is too long, so pasted junk can't eat your memory.
3. Hang up on idle clients with a timeout, and cap connections.
4. Say what TIME_WAIT and keep-alive are, and when they matter to a backend.

## What a byte stream is
<!-- bite: 722668f6-6dce-4b02-bcb9-c786a9f6585a -->

TCP promises that the bytes arrive complete and in order. It does **not** promise that they arrive in the same pieces you sent. A byte stream is like water through a pipe: you poured two cups in, but the other side just sees water. Where one cup ended is up to you to mark.

This lesson breaks the server from TCP/IP 1 on purpose, then fixes it. The same fix (find the end of each message) is inside every HTTP parser, database driver and WebSocket library you'll ever use.

## Where we stopped
<!-- bite: f1d0f830-4347-40ef-ac12-0bbea39ad922 -->

`wire/order-server.ts` answers one order per `data` event. It works when you type into `nc` slowly, because each line you type goes out in its own packet. A real client is faster. A phone app might send two orders in one write, and a slow mobile network might deliver one order in two pieces.

## Think of it like this
<!-- bite: a6258c30-ebae-4fec-9bd2-420cf459268c -->

You send your friend two voice notes: "Bring rice." and "Bring stew." His phone joins them into one long recording: "Bring rice. Bring stew." Or the network cuts the first one: "Bring ri..." and then "...ce."

If your friend acts on each piece as it arrives, he'll go and look for something called "ri". The fix is to agree on a full stop: "I only act when I hear the full stop, and anything after it waits for the next one."

**Where the picture stops working.** Voice notes have a natural pause. TCP has none: the receiver can't hear any pauses, only the bytes, so the full stop has to be an actual byte (here, the newline `\n`) or a length written in front.

## Terms used in byte streams
<!-- bite: 77199236-4408-42da-9e8f-6e561008c464 -->

1. **Byte stream**: This is data with no built-in boundaries. TCP delivers bytes in order, but in whatever pieces the network and operating system choose.
2. **Chunk**: This is the piece of bytes one `data` event hands you. Its size has nothing to do with your messages.
3. **Framing**: This is the rule for where one message ends. The two common rules are a **delimiter** (end each message with `\n`, as here and in HTTP headers) and a **length prefix** (write the length first, as HTTP's `Content-Length` and WebSocket frames do).
4. **Timeout**: This is a limit on how long you wait. An **idle timeout** closes a connection that has sent nothing for a while.

## More terms used in byte streams
<!-- bite: 020d7b84-297b-4814-9bb4-c4bded10ab25 -->

Three more, about what a connection costs and how it ends:

5. **File descriptor**: This is the number the operating system gives each open connection or file. Every process has a limit (often 1024 by default on Linux, `ulimit -n`), so connections aren't free.
6. **TIME_WAIT**: This is the state the side that closes first stays in for a minute or two after a connection closes, so stray late packets can't be mistaken for a new connection.
7. **TCP keep-alive**: This is a tiny probe the operating system sends on a quiet connection to check the other side still exists. It's different from HTTP keep-alive (reusing a connection for many requests), which you'll meet in HTTP Internals 2.

## Step 1: see it break
<!-- bite: c69d32cc-2fdc-4e68-8a76-5e895bb981f7 -->

Send two orders in one write. In a terminal (with the server from TCP/IP 1 running):

```bash
printf 'ORDER jollof 2\nORDER suya 1\n' | nc localhost 4000
```

You get **one** answer, `OK 3000`. The server read both lines as one chunk, split on spaces, and only looked at the first three words. Ada's suya just vanished, and nobody got an error.

## Step 2: what actually arrived
<!-- bite: 46e6c3ff-29e5-4e6c-bb97-ce072f5f78cc -->

Here are two orders that went out as two writes and arrived as two different chunks:

![Two order lines sent as two writes arrive cut in a different place; the line buffer keeps the unfinished end until the rest of the line arrives](../../images/bn-stream-chunks.svg)

The fix is a buffer. Each time a chunk arrives, add it to what's left over, hand out every **complete** line, and keep the unfinished end for next time. After chunk 1 the buffer keeps `ORD`. Chunk 2 completes it into `ORDER suya 1`.

## Step 3: a line buffer
<!-- bite: 8059a257-7d95-48a7-b0e1-4b13f0abcffe -->

Create `line-buffer.ts`:

```ts
// TCP delivers a stream of bytes, not messages. This turns the stream back into
// lines: it hands out every complete line and keeps the unfinished end for later.
export class LineBuffer {
  private rest = "";
  private maxLine: number;

  constructor(maxLine = 1024) {
    this.maxLine = maxLine;
  }

  push(chunk: string): string[] {
    this.rest += chunk;
    const lines = this.rest.split("\n");
    this.rest = lines.pop() ?? ""; // the piece after the last \n is unfinished
    if (this.rest.length > this.maxLine) throw new Error("line too long");
    return lines;
  }

  get leftover(): string {
    return this.rest;
  }
}
```

## Step 3: two decisions in the line buffer
<!-- bite: 44e18b18-b5eb-4fc0-8c8f-4dc5344737b2 -->

Two decisions in the line buffer are worth seeing:

1. `lines.pop()` removes the last piece, the part after the final `\n`. If the chunk ended exactly on `\n`, that piece is the empty string, which is what we want.
2. `maxLine` is a guard. Without it, a client that sends a million bytes with no newline makes the buffer grow forever. That's one of the "paste unusually long text into every field" attacks from [[backend/15-testing-and-hardening/index|Testing and Hardening]], at the lowest level.

## Step 4: timeouts and limits
<!-- bite: 92440673-abdd-4936-96e4-61b099517e64 -->

Move `answer` into its own file, `answer.ts` (the same function, exported), and rewrite `order-server.ts`:

```ts
import net from "node:net";
import { LineBuffer } from "./line-buffer.ts";
import { answer } from "./answer.ts";

export function startServer(port = 4000, idleMs = 30_000): net.Server {
  const server = net.createServer((socket) => {
    const buffer = new LineBuffer();
    socket.setEncoding("utf8");
    socket.setTimeout(idleMs); // a silent client gets hung up on
    socket.on("timeout", () => socket.end("ERROR idle too long\n"));
    socket.on("error", () => socket.destroy()); // a reset must not crash the server
    socket.on("data", (chunk: string) => {
      let lines: string[];
      try {
        lines = buffer.push(chunk);
      } catch {
        socket.end("ERROR line too long\n");
        return;
      }
      for (const line of lines) socket.write(answer(line) + "\n");
    });
  });
  server.maxConnections = 1000; // beyond this, new connections are refused
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startServer().on("listening", () => console.log("listening on port 4000"));
}
```

## Step 4: what the new lines guard against
<!-- bite: 27016010-a14a-45a5-81d4-34b459049761 -->

Each new line in the server guards against something:

1. **`setTimeout(idleMs)`**: a client that connects and then says nothing would hold a file descriptor forever. A thousand of those and the server can't accept anyone else. That's a real attack called Slowloris. After 30 quiet seconds, we hang up.
2. **`socket.on("error", ...)`**: when a phone loses signal mid-connection, the socket gets a reset error. With no handler, Node crashes the whole server for one bad phone.
3. **`maxConnections`**: beyond 1000, new connections are refused instead of slowly starving everyone.

## Step 5: try to break it again
<!-- bite: 164d9a5f-25a0-42c6-8347-7c405250ac5c -->

Run the new server, then:

```bash
printf 'ORDER jollof 2\nORDER suya 1\n' | nc localhost 4000
nc localhost 4000        # type nothing and wait 30 seconds
head -c 5000 /dev/zero | tr '\0' 'x' | nc localhost 4000
```

The first gets both answers. The second gets `ERROR idle too long`. The third gets `ERROR line too long`.

**Done when** all three commands give those answers, and the lab tests pass.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py tcp-ip-2/typescript` runs the tests (they force odd chunking and a 50 ms timeout) and checks this page still shows the same code.

## Closing, TIME_WAIT and keep-alive
<!-- bite: cb08f397-7f01-4d7e-8735-0f1e84a89181 -->

When a connection closes, the side that closes first sits in **TIME_WAIT** for about a minute. That's normally harmless. It bites when a service opens and closes a new connection for every single call to another service, thousands a second: TIME_WAIT sockets pile up until it runs out of local ports. The cure is the same as for the handshake cost: **reuse connections** (a connection pool to your database, an HTTP agent with keep-alive for outgoing calls).

**TCP keep-alive** is the other half. A phone that loses signal doesn't say goodbye; its connection just goes silent. Your server would hold it forever without a timeout or a probe. That's why every long-lived connection (database pools, WebSockets in [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4]]) needs a heartbeat or a timeout.

## Your project so far
<!-- bite: 44d3aa33-6bc0-47a6-974a-5fc09657b500 -->

```text
wire/
  answer.ts         prices one order line
  line-buffer.ts    turns the byte stream back into lines, refuses huge ones
  order-server.ts   TCP server with framing, an idle timeout and a connection cap
```

## Check your understanding
<!-- bite: ca69bc34-a9af-4535-9a40-d3a8de7de188 -->

Try each one before you open the answer.

1. <!-- q: mcq id="438fdf5c" -->
   A client writes `"PAY 42\n"` then `"PAY 43\n"` as two separate writes. What can the server's `data` events contain? Choose all that apply.

   - [x] `"PAY 42\nPAY 43\n"` in one chunk
   - [x] `"PAY 4"` then `"2\nPAY 43\n"`
   - [x] `"PAY 42\n"` then `"PAY 43\n"`
   - [ ] `"PAY 43\n"` then `"PAY 42\n"`

   <details><summary>Answer</summary>

   The first three. TCP can cut the stream anywhere, but it never reorders it.

   </details>

2. <!-- q: mcq id="f30d5f9c" -->
   A line buffer starts empty. It receives the chunk `ORDER puff 1⏎CHE` (⏎ is a newline), then the chunk `CK 4`. What text is it still holding, not yet handed out, after the second chunk?

   - [ ] `CHE`
   - [ ] `CK 4`
   - [x] `CHECK 4`
   - [ ] nothing: both chunks were handed out

   <details><summary>Answer</summary>

   `CHECK 4`. After chunk 1 it hands out `ORDER puff 1` and keeps `CHE`. Chunk 2 adds `CK 4` but no newline, so the line isn't finished: it holds `CHECK 4` until a newline comes.

   </details>

3. <!-- q: gap id="4fbf5424" answers="delimiter;length" -->
   Two ways to mark where a message ends in a byte stream: end it with a special byte, a ___, or write its ___ in front of it.

   <details><summary>Answer</summary>

   A delimiter (like `\n`) or a length prefix (like `Content-Length`).

   </details>

4. <!-- q: open id="1fa0a822" -->
   Why must a server put an idle timeout on connections, even when its handlers are fast?

   <details><summary>Answer</summary>

   Each open connection holds a file descriptor and some memory. A client that connects and sends nothing (by accident or on purpose, as in Slowloris) costs nothing to keep sending, but holds those resources forever. Without a timeout, enough quiet connections stop the server accepting real users.

   </details>

5. <!-- q: mcq id="3585bee0" -->
   A service opens a new TCP connection for each of its 5,000 calls a second to another service and closes it straight after. After a few minutes calls start failing. What's the most likely cause?

   - [ ] the handshake is too slow
   - [x] closed connections in TIME_WAIT have used up the local ports
   - [ ] the other service's IP address changed
   - [ ] TCP keep-alive probes are flooding the network

   <details><summary>Answer</summary>

   TIME_WAIT. Each closed connection holds its port for about a minute, and 5,000 a second exhausts the roughly 28,000 ephemeral ports Linux uses by default. Reusing connections fixes it.

   </details>

## Before moving on
<!-- bite: 24977588-87fc-4f36-a646-14c83f9d0947 -->

You now have a server that reads a byte stream properly. HTTP is exactly this problem solved once, carefully: headers end at a blank line, and the body's length is written in front. In [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]] you'll write an HTTP server on raw TCP, and a real browser will talk to it.

## Related
<!-- bite: 1453c194-7349-446b-9b43-c71f0af873b5 -->

- [[networking/07-tcp-reliability-and-flow-control|Networking: TCP Reliability and Flow Control]]: how TCP resends and paces bytes.
- [[networking/06-tcp-connection-lifecycle|Networking: TCP Connection Lifecycle]]: TIME_WAIT and closing in depth.
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models]]: how one Node process holds thousands of these connections.

## About this lesson
<!-- bite: e520e586-103d-42ab-aa95-f4a5d641497c -->

- **Level:** beginner to intermediate. Part 2 of 2 on TCP/IP, in backend section 02.
- **Checked:** the lab's tests send `ORDER jollof 2\nORD` and `ER suya 1\n` as separate writes and expect both answers, and use a 50 ms idle timeout to see the hang-up. The chunk picture is drawn by `scripts/diagrams/backend_networking.py`, which runs the same split rule. The 28,000 ports figure is Linux's default ephemeral range (32768–60999).
