---
id: 35aaf3d8-54ff-42ec-8eab-0d8b916989af
---

# Real-time 3: Reading and Writing WebSocket Frames

**Every WebSocket message travels as a frame: a type, a length, a mask when it comes from a client, and the data XORed with that mask.**

## Before you start
<!-- bite: 22268b3a-505a-410c-977b-c40d062734ce -->

You should have finished [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2]]: you have a server that completes the handshake. It helps to remember framing from [[backend/02-networking-and-protocols/02-tcp-ip-2/index|TCP/IP 2]]: this is a length-prefix rule.

After this lesson you will be able to:

1. Read a frame's bytes: FIN, opcode, mask bit, length, masking key, data.
2. Unmask a client's message by hand with XOR.
3. Use the right length form for small, medium and large messages.
4. Write an echo server that answers text, ping and close frames, and test it with a real client.

## What a WebSocket frame is
<!-- bite: ea73dd26-e72c-4f90-9594-eff470345220 -->

The TCP stream is still a stream: it doesn't know where one WebSocket message ends. So WebSocket puts a small header in front of every message, saying how long it is and what kind it is. That's a **frame**. It's the length-prefix framing from TCP/IP 2, with a few extra bits.

Most of the time a library handles frames. Knowing them by heart pays off when a load test shows strange disconnects, when a proxy cuts big messages, or when you need to read a packet capture. And frames are small enough to learn completely in one sitting.

## Where we stopped
<!-- bite: d527e75a-3a0b-42ba-8ba9-b6ce1e76f8f2 -->

`wire/ws-handshake.ts` answers the upgrade with `101` and then holds the socket, doing nothing. A real client can connect, but if it sends "order 42 started", our server just ignores the bytes.

## Think of it like this
<!-- bite: 13461810-4d39-404a-9e5e-002668fa0d16 -->

Each message you post through the walkie-talkie line goes in a small envelope. On the front: "this is a text note" or "this is a ping, please say pong" or "I'm hanging up". Then how many letters are inside. Notes going *from you to the base* are also scrambled with a 4-letter code written on the envelope, so a nosy middleman can't mistake them for anything else. The base unscrambles with the same code.

**Where the picture stops working.** The scrambling isn't secret, since the code is on the envelope. It's not for privacy (use `wss://` for that); it's to stop badly built proxies from mistaking WebSocket data for HTTP requests they should cache.

## Terms used in frames
<!-- bite: fb92ec5a-ecd9-4a9c-a3c5-bb9d62ad25c2 -->

1. **Frame**: This is one WebSocket header plus its data. A message is one frame, or several joined.
2. **FIN bit**: This is the top bit of the first byte. 1 means "this is the last frame of the message". Almost every message is a single frame with FIN = 1.
3. **Opcode**: This is the low 4 bits of the first byte, saying what kind of frame it is: 1 text, 2 binary, 8 close, 9 ping, 10 (`a`) pong, 0 continuation.
4. **Mask bit**: This is the top bit of the second byte. Frames from client to server **must** be masked; frames from server to client **must not** be.

## More terms used in frames
<!-- bite: 0380737f-334c-42a7-84df-64dd01276c4f -->

Four more, about lengths, masks and closing:

5. **Payload length**: This is the low 7 bits of the second byte. 0–125 is the length itself. 126 means "the real length is in the next 2 bytes", and 127 means "in the next 8 bytes".
6. **Masking key**: This is the 4 random bytes after the length, used to mask the data.
7. **XOR (exclusive or)**: This is the bit operation where each result bit is 1 when the two input bits differ. Doing it twice with the same key gives back the original: $(a \oplus k) \oplus k = a$.
8. **Close code**: This is a 2-byte number at the start of a close frame's data: 1000 normal, 1001 going away, 1008 policy violation, 1011 server error.

## A real frame, byte by byte
<!-- bite: aabe4d6d-885f-4334-aae6-7c9616537002 -->

The WebSocket standard's own example: a client sends the text `Hello`. On the wire it's 11 bytes:

![A masked text frame for Hello: 81 85, then the mask 37 fa 21 3d, then 7f 9f 4d 51 58, each byte XORed with the mask to give H e l l o](../../images/bn-ws-frame.svg)

1. **`81`** is `1000 0001`: FIN = 1 (last frame), opcode = 1 (text).
2. **`85`** is `1000 0101`: mask bit = 1, length = 5.
3. **`37 fa 21 3d`** is the masking key.
4. **`7f 9f 4d 51 58`** is the masked data.

## Unmasking the frame
<!-- bite: 13ea149b-5418-40f0-aedc-ae2b6479dd2c -->

To unmask, XOR data byte $i$ with key byte $i \bmod 4$. The table in the picture does it: `7f` XOR `37` = `48`, which is `H`. `9f` XOR `fa` = `65`, `e`. The fifth byte wraps back to the first key byte: `58` XOR `37` = `6f`, `o`.

Write it as a rule, with $d_i$ the data bytes and $k$ the four key bytes:

$$\text{original}_i = d_i \oplus k_{\,i \bmod 4}$$

The picture's table is this rule, one row per $i$.

## The three length forms
<!-- bite: 9ee3107f-398b-4a63-af49-09e202eb8627 -->

The second byte has only 7 bits for the length, so bigger messages borrow more bytes:

1. **0 to 125 bytes**: the length goes straight in. `Hello` is `85` (mask bit + 5).
2. **126 to 65,535 bytes**: write 126, then the length in the next 2 bytes. A 200-byte message from the server starts `81 7e 00 c8` (`7e` is 126, `00 c8` is 200).
3. **65,536 bytes and over**: write 127, then the length in the next 8 bytes.

Large messages are where homemade WebSocket code breaks first, and where your server needs a **maximum message size**: without one, a client can announce an 8-byte length of several gigabytes and your server will try to collect it all.

## Step 1: encode and decode
<!-- bite: ab269b23-2a43-4383-a7e5-f0ed5a48a9dc -->

In `wire/`, create `ws-frames.ts`:

```ts
export const TEXT = 0x1, CLOSE = 0x8, PING = 0x9, PONG = 0xa;

export type Frame = { fin: boolean; opcode: number; payload: Buffer; size: number };

// Read one frame from the front of `buf`, or return null if it hasn't all arrived.
export function decodeFrame(buf: Buffer): Frame | null {
  if (buf.length < 2) return null;
  const fin = (buf[0] & 0x80) !== 0;
  const opcode = buf[0] & 0x0f;
  const masked = (buf[1] & 0x80) !== 0;
  let length = buf[1] & 0x7f;
  let at = 2;
  if (length === 126) { // the real length is in the next 2 bytes
    if (buf.length < 4) return null;
    length = buf.readUInt16BE(2);
    at = 4;
  } else if (length === 127) { // ... or the next 8 bytes
    if (buf.length < 10) return null;
    length = Number(buf.readBigUInt64BE(2));
    at = 10;
  }
  const mask = masked ? buf.subarray(at, at + 4) : null;
  if (masked) at += 4;
  if (buf.length < at + length) return null;
  const payload = Buffer.from(buf.subarray(at, at + length));
  if (mask) for (let i = 0; i < payload.length; i++) payload[i] ^= mask[i % 4];
  return { fin, opcode, payload, size: at + length };
}

// Server-to-client frames are never masked.
export function encodeFrame(opcode: number, payload: Buffer): Buffer {
  const n = payload.length;
  let head: Buffer;
  if (n < 126) {
    head = Buffer.from([0x80 | opcode, n]);
  } else if (n < 65536) {
    head = Buffer.alloc(4);
    head[0] = 0x80 | opcode; head[1] = 126; head.writeUInt16BE(n, 2);
  } else {
    head = Buffer.alloc(10);
    head[0] = 0x80 | opcode; head[1] = 127; head.writeBigUInt64BE(BigInt(n), 2);
  }
  return Buffer.concat([head, payload]);
}
```

## Step 1: waiting for the rest of a frame
<!-- bite: 034411fd-0020-4304-819e-89a919181e48 -->

`decodeFrame` returns `null` when the frame hasn't fully arrived: the TCP stream may cut it anywhere, just like the orders in TCP/IP 2. It returns `size` so the caller knows where the next frame starts.

## Step 2: an echo server
<!-- bite: e9c48b8f-435c-423c-819b-6b4c6f0fce34 -->

Create `echo-server.ts`. It's the handshake from Real-time 2, plus a loop that decodes frames:

```ts
import http from "node:http";
import crypto from "node:crypto";
import type { Duplex } from "node:stream";
import { CLOSE, PING, PONG, TEXT, decodeFrame, encodeFrame } from "./ws-frames.ts";

const GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";

export function startServer(port = 8080) {
  const open = new Set<Duplex>();
  const server = http.createServer((req, res) => res.writeHead(426).end());

  server.on("upgrade", (req, socket) => {
    const key = String(req.headers["sec-websocket-key"]);
    const accept = crypto.createHash("sha1").update(key + GUID).digest("base64");
    socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`);
    open.add(socket);

    let pending = Buffer.alloc(0);
    socket.on("data", (chunk: Buffer) => {
      pending = Buffer.concat([pending, chunk]);
      let frame: ReturnType<typeof decodeFrame>;
      while ((frame = decodeFrame(pending))) { // a chunk can hold several frames, or half of one
        pending = pending.subarray(frame.size);
        if (frame.opcode === TEXT) socket.write(encodeFrame(TEXT, frame.payload));
        else if (frame.opcode === PING) socket.write(encodeFrame(PONG, frame.payload));
        else if (frame.opcode === CLOSE) { socket.end(encodeFrame(CLOSE, frame.payload)); return; }
      }
    });
    socket.on("close", () => open.delete(socket));
    socket.on("error", () => socket.destroy());
  });

  server.listen(port);
  return { server, stop: () => { for (const s of open) s.destroy(); server.close(); } };
}
```

## Step 2: the frame loop and its answers
<!-- bite: 9e6fd2fa-d374-4c45-802f-173aa77b3974 -->

The `while` loop matters: one TCP chunk can hold three frames, or half of one. Keep a `pending` buffer, pull out every complete frame, and leave the rest for the next chunk.

Three kinds of frame get an answer:

1. **Text**: echo it back, unmasked (server frames are never masked).
2. **Ping**: answer with a pong carrying the same data. Browsers and servers use this to check a quiet connection is still alive ([[backend/02-networking-and-protocols/13-real-time-4/index|part 4]]).
3. **Close**: echo the close frame back, then end the TCP connection. That's the **closing handshake**: each side sends one close frame.

## Step 3: talk to it
<!-- bite: d044623a-ff80-4c78-b659-a273ca243c7b -->

Add a start line to `echo-server.ts` (`if (import.meta.main) startServer();`), run it, and in another terminal:

```bash
node -e '
const ws = new WebSocket("ws://localhost:8080/live");
ws.onopen = () => ws.send("order 42 started");
ws.onmessage = (e) => { console.log("echo:", e.data); ws.close(1000, "done"); };
ws.onclose = (e) => console.log("closed with code", e.code);
'
```

## Step 3: what you should see
<!-- bite: 6db6183d-0932-45ce-8651-b391c5bb2231 -->

You should see `echo: order 42 started` and `closed with code 1000`. The browser's WebSocket client masked the message, your code unmasked it, and the close handshake finished cleanly.

**Done when** the client prints the echo and close code 1000, and you can decode the bytes `81 82 01 02 03 04 49 6b` by hand into a two-letter message.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py real-time-3/typescript` decodes the RFC frame, checks a half frame waits, checks the 126 and 127 length forms (including a 70,000-byte message through a real client), checks the clean close, and checks this page still shows the same code.

## What this echo server still lacks
<!-- bite: 8b600549-db6b-4309-a545-947d48f6720c -->

A library handles all of these, and now you know what each one means:

1. **Fragmented messages** (FIN = 0 then continuation frames): our server ignores opcode 0.
2. **A maximum message size**, to refuse huge announced lengths.
3. **Checking that client frames are masked**, and closing with 1002 (protocol error) if not.
4. **Valid UTF-8 in text frames.**
5. **Compression** (`permessage-deflate`), negotiated in the handshake.

So in real code, use a well-tested library (`ws` in Node), and set its `maxPayload` option.

## Check your understanding
<!-- bite: 52b5b37f-dd0e-4b83-994c-868fcc5bc9e5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cd05bee4" -->
   A frame's first byte is `89`. What is it?

   - [ ] a text frame
   - [ ] a close frame
   - [x] a ping
   - [ ] a pong

   <details><summary>Answer</summary>

   A ping. `89` is `1000 1001`: FIN = 1 and opcode 9.

   </details>

2. <!-- q: exact id="38c8bf51" answer="Hi" accept="hi" -->
   Decode this client frame: `81 82 01 02 03 04 49 6b`. The first two bytes say text, masked, length 2; the next four are the mask. What is the message? (`48` is H and `69` is i.)

   <details><summary>Answer</summary>

   `Hi`. `49` XOR `01` = `48` (H) and `6b` XOR `02` = `69` (i).

   </details>

3. <!-- q: exact id="461a3ccc" answer="01 2c" accept="012c|0x012c|1 2c|01 2C" -->
   The server sends a 300-byte text message. Its second byte is `7e` (126). What are the next two bytes, in hexadecimal?

   <details><summary>Answer</summary>

   `01 2c`: 300 = 1 × 256 + 44, and 44 is `2c`.

   </details>

4. <!-- q: gap id="8e034814" answers="client;server" -->
   Frames sent by the ___ must be masked, and frames sent by the ___ must not be.

   <details><summary>Answer</summary>

   Client, then server.

   </details>

5. <!-- q: open id="612276ed" -->
   Why must a WebSocket server keep a buffer of leftover bytes between `data` events, instead of decoding each chunk as one frame?

   <details><summary>Answer</summary>

   TCP is a byte stream and can cut it anywhere: one chunk may hold several frames, or only part of one (the header but not all the data). The server must decode every complete frame and keep the unfinished bytes until the rest arrives, the same framing problem as the order lines in TCP/IP 2.

   </details>

## Before moving on
<!-- bite: 398d37fa-3e98-4704-bb3e-2c709b8f419c -->

Your server now speaks real WebSocket. But real screens live on real networks: Wi-Fi drops, phones sleep, servers restart, and a connection can go silent with neither side knowing it's dead. In [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4]] we log screens in, detect dead connections with heartbeats, reconnect without stampeding the server, and make sure nobody misses an order.

## Related
<!-- bite: 822b3f3f-9993-41f4-af20-4101d1dd91b6 -->

- [[backend/02-networking-and-protocols/02-tcp-ip-2/index|TCP/IP 2]]: the framing problem this solves.
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]]: load testing WebSocket servers.

## About this lesson
<!-- bite: 0eced8de-2cf8-4765-8fd2-7f6961f93602 -->

- **Level:** intermediate to advanced. Part 3 of 5 on real-time, in backend section 02.
- **Checked:** the `Hello` frame `81 85 37 fa 21 3d 7f 9f 4d 51 58` is the example in RFC 6455 section 5.7; the lab decodes it and `scripts/diagrams/backend_networking.py` asserts every XOR in the table. The quiz's `Hi` frame and the `01 2c` length were worked out with the same rules. The lab's echo test sends 70,000 bytes through Node's built-in client, which uses the 8-byte length form.
