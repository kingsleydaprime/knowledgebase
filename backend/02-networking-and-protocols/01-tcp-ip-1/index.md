---
id: ada290ee-daac-4c93-8a14-5dac77b253af
---

# TCP/IP 1: Addresses, Ports and the Handshake

**TCP/IP is the pair of rules that carries your backend's bytes: IP finds the right computer, and TCP gets the bytes to the right program, complete and in order.**

## Before you start
<!-- bite: 62f4cdbb-cb8f-4146-9867-7ba2a4096435 -->

You should know what a backend is and what a request is ([[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]]). You need Node.js 23.6 or later and a terminal. `nc` (netcat) helps too: it's already on macOS and most Linux systems, and on Windows you can use WSL.

After this lesson you will be able to:

1. Say what IP does, what TCP does, and what a port is.
2. Draw the three-way handshake with its sequence numbers.
3. Write a server that listens on a port and answers over plain TCP, and talk to it with `nc`.

## What TCP/IP is
<!-- bite: 01e93d3d-35c9-4534-b81f-2ea99cb1903f -->

Every request your backend ever answers, whether it's a JSON API call, a WebSocket message or a database query, rides on TCP/IP. Frameworks hide it, and that's fine until something goes wrong: a timeout, "connection refused", a request that arrives in pieces. Then you need to know what is really happening underneath.

This lesson sends one order line, `ORDER jollof 2`, from your terminal to a server you write yourself, with no HTTP and no framework. That's the bare floor that everything else in this section is built on. The next lesson then shows why that bare floor has holes in it.

## Think of it like this
<!-- bite: a9a75c84-b61a-47ed-9146-9670c2b6a0c8 -->

Sending a letter to your aunt in Enugu, you write the street address on the envelope. That gets it to the right house. But five people live in that house, so you also write "Attn: Aunty Ngozi". That gets it to the right person.

IP is the street address: it finds the computer. The port is the "Attn:" line: it finds the program on that computer. And TCP is a very careful postman. Before he delivers anything, he knocks and waits for someone to answer. He numbers every page, so if page 3 goes missing he sends it again, and he makes sure your aunt reads the pages in order.

**Where the picture stops working.** A letter is one thing you send once. A TCP connection stays open, like a phone call: either side can keep talking until one of them hangs up.

## Terms used in TCP/IP
<!-- bite: 2fa9b4d2-7053-497e-a5f6-fbb681c401e9 -->

1. **IP (Internet Protocol)**: This is the set of rules that moves small pieces of data, called packets, from one computer to another across many networks. It doesn't promise they arrive, or arrive in order.
2. **IP address**: This is the number that names a computer on a network, like `203.0.113.10` (IPv4) or `2001:db8::10` (IPv6). `127.0.0.1` always means "this same computer", and so does the name `localhost`.
3. **Port**: This is a number from 0 to 65535 that names one program on a computer. Web servers usually listen on 80 (HTTP) and 443 (HTTPS). Your development server might use 3000, 4000 or 8080.
4. **TCP (Transmission Control Protocol)**: This is the set of rules on top of IP that gives two programs a reliable connection. It numbers the bytes, resends lost ones and puts them back in order.

## More terms used in TCP/IP
<!-- bite: 9aff4872-80a5-4dff-92ce-3bd613926af7 -->

And four more, about how a program uses a connection:

5. **Socket**: This is your program's end of a connection. You write bytes into it and read bytes out of it.
6. **Listening**: This is a server waiting on a port for new connections. Only one program can listen on a given port at a time, which is why you sometimes see "address already in use".
7. **Three-way handshake**: This is the three messages (SYN, SYN-ACK, ACK) that open a TCP connection before any data is sent.
8. **Round trip (RTT, round-trip time)**: This is the time for a message to go to the other side and an answer to come back. From Lagos to a server in Europe it's often 80–150 milliseconds.

## Each layer wraps the one inside
<!-- bite: 9029c289-f7f6-4f8a-b6fc-26914af88930 -->

Your 15 bytes don't travel alone. Each layer adds its own small header in front, like envelopes inside envelopes. TCP adds 20 bytes saying which port it's for and which byte number this is. IP adds 20 bytes saying which computer. On your Wi-Fi or Ethernet, the link layer adds 14 more saying which device on this network.

![An order line of 15 bytes inside a 20-byte TCP header, inside a 20-byte IP header, inside a 14-byte Ethernet header](../../images/bn-layers.svg)

That's 54 bytes of envelopes for 15 bytes of order. It's one reason why sending many tiny messages is wasteful, and why later lessons care about batching.

## The handshake: knock before you talk
<!-- bite: 2320542f-1275-416c-9cf1-24a8ba2ece7c -->

Before your first byte goes anywhere, TCP opens the connection in three messages:

1. Your client sends **SYN** ("synchronise"): "I'd like to talk. I'll number my bytes from 100."
2. The server answers **SYN-ACK**: "I hear you (acknowledging 100, so I expect 101 next). I'll number mine from 300."
3. The client sends **ACK**: "Got it, I expect your 301 next."

![The TCP three-way handshake: SYN seq 100, SYN-ACK seq 300 ack 101, ACK ack 301, then the order line](../../images/bn-tcp-handshake.svg)

## Why the handshake costs you time
<!-- bite: 0a8ebcf5-7e68-4494-9d41-e5f726b0d89d -->

Real starting numbers are random, which makes it hard for an attacker to guess them. 100 and 300 just make the picture easy to read. Each acknowledgement is "the next byte number I expect", which is why it's one more than the number received.

Remember this one: **a new connection costs one full round trip before any data moves.** At 100 ms that's 100 ms of nothing for every new connection. Keeping connections open and reusing them (connection pools, keep-alive) exists because of this, and you'll meet it again in [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2]].

## Step 1: write a TCP server
<!-- bite: 600f6076-a025-4808-a720-84017b4e380e -->

Make a folder `wire/` for this whole section. Inside it, create `order-server.ts`:

```ts
import net from "node:net";

const PRICES: Record<string, number> = { jollof: 1500, suya: 2000, puff: 300 };

// Turn one line like "ORDER jollof 2" into the server's answer.
export function answer(line: string): string {
  const [command, dish, qtyText] = line.trim().split(" ");
  if (command !== "ORDER") return "ERROR unknown command";
  const price = PRICES[dish];
  const qty = Number(qtyText);
  if (price === undefined) return "ERROR unknown dish";
  if (!Number.isInteger(qty) || qty < 1) return "ERROR bad quantity";
  return `OK ${price * qty}`;
}

export function startServer(port = 4000): net.Server {
  const server = net.createServer((socket) => {
    // One call per connection: the handshake has already finished here.
    socket.setEncoding("utf8");
    socket.on("data", (chunk: string) => {
      socket.write(answer(chunk) + "\n"); // naive: assumes one chunk = one line
    });
  });
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startServer().on("listening", () => console.log("listening on port 4000"));
}
```

## Step 1: what each part does
<!-- bite: 5e693d16-0da3-4177-b02b-bda2eadea8ab -->

Here is what each part of the server does:

1. `net.createServer` gives you a TCP server. The function you pass runs once for every new connection, after the handshake.
2. `server.listen(4000)` claims port 4000 on this computer.
3. `socket.on("data", ...)` runs every time some bytes arrive, and `socket.write` sends bytes back on the same connection.

Notice the comment "naive". Hold on to it: it's wrong, and the next lesson shows how.

## Step 2: talk to it by hand
<!-- bite: 2d7cc2e2-aa36-48dd-a32d-8ca88a011bc0 -->

Start the server:

```bash
node order-server.ts
```

In a second terminal, open a raw TCP connection with `nc` and type orders:

```text
$ nc localhost 4000
ORDER jollof 2
OK 3000
ORDER pizza 1
ERROR unknown dish
```

## Step 2: three experiments
<!-- bite: ed709873-d9a6-4bec-b659-7a7827d8d737 -->

Press Ctrl+C to hang up. Now break things on purpose. Now try three things and note what you see:

1. Stop the server and run `nc localhost 4000` again. You get "connection refused": nothing is listening on that port, so the computer answers the SYN with a reset.
2. Start two copies of the server. The second one crashes with `EADDRINUSE`: only one program can listen on a port.
3. On Linux, run `ss -tlnp | grep 4000` (on macOS, `lsof -iTCP:4000 -sTCP:LISTEN`) while the server runs. You see your server listening.

**Done when** `nc localhost 4000` gets `OK 6000` for `ORDER suya 3`, and you can say which of the three experiments failed at the handshake.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py tcp-ip-1/typescript` runs the tests and checks this page still shows the same code.

## Your project so far
<!-- bite: 20c43c72-38d3-4cb2-b163-f161b464fecb -->

```text
wire/
  order-server.ts   a TCP server on port 4000 that prices one order per line
```

## Check your understanding
<!-- bite: 3ce6e63e-78b4-4ef1-b95f-9c92e897eff9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="33a97345" -->
   A phone connects to a server. Which number gets the bytes to the right *program* on that server?

   - [ ] the IP address
   - [x] the port
   - [ ] the sequence number
   - [ ] the Ethernet address

   <details><summary>Answer</summary>

   The port. The IP address finds the computer; the port finds the program listening on it.

   </details>

2. <!-- q: exact id="35470a94" answer="701" -->
   A client opens a connection with SYN seq=700. What `ack` number does the server put in its SYN-ACK?

   <details><summary>Answer</summary>

   701. An acknowledgement is the next number expected, one past the SYN's number.

   </details>

3. <!-- q: exact id="4e64e6c5" answer="150" accept="150 ms|150ms" -->
   The round trip from a user to your server is 150 ms. How many milliseconds pass before the client can send its first byte of data on a brand-new connection?

   <details><summary>Answer</summary>

   150 ms: the SYN goes out and the SYN-ACK comes back (one round trip). The client sends its ACK and can put data right behind it.

   </details>

4. <!-- q: gap id="011d111c" answers="EADDRINUSE;refused|connection refused" -->
   Starting a second server on a port that's already taken fails with ___. Connecting to a port where nothing listens fails with "connection ___".

   <details><summary>Answer</summary>

   `EADDRINUSE` (address in use) and "connection refused".

   </details>

5. <!-- q: open id="4c98ce43" -->
   Why does keeping one connection open and reusing it make an API feel faster than opening a new connection for every request?

   <details><summary>Answer</summary>

   Every new TCP connection spends one round trip on the handshake before any data moves (more with TLS on top). Reusing an open connection skips that, so each request costs only its own round trip.

   </details>

## Before moving on
<!-- bite: e66a6cb3-766c-4d57-a6a2-df6d42bc906d -->

You have a server that answers orders over TCP. But the comment said "naive: assumes one chunk = one line", and TCP never promised that. In the next lesson, [[backend/02-networking-and-protocols/02-tcp-ip-2/index|TCP/IP 2]], two orders arrive glued together and one arrives cut in half, and we fix the server so neither breaks it.

## Related
<!-- bite: c3275647-4757-47c1-86ef-2fb3c1b29740 -->

- [[networking/06-tcp-connection-lifecycle|Networking: TCP Connection Lifecycle]]: the handshake, closing, and every connection state in depth.
- [[networking/01-what-a-network-is|Networking: What a Network Is]]: packets and layers from the start.
- [[networking/09-sockets-and-the-network-api|Networking: Sockets]]: the system calls under `net.createServer`.

## About this lesson
<!-- bite: 6026c2e7-1a99-4fc2-9c0a-5e29def3a979 -->

- **Level:** beginner. Part 1 of 2 on TCP/IP, the first lesson of backend section 02, Networking and Protocols.
- **Project:** the section builds `wire/`, a tiny Mama Put server written straight on TCP, then HTTP, TLS and WebSockets by hand, so you see what frameworks do for you. The framework subjects build the full Mama Put API.
- **Checked:** the lab's tests send `ORDER suya 3` over a real connection and expect `OK 6000`. The 54 bytes of headers and the handshake numbers are asserted by `scripts/diagrams/backend_networking.py`. Header sizes are the usual minimums: TCP and IP headers grow when options are added.
