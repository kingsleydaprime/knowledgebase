# 02. Networking and Protocols

**This section is how a request physically travels: TCP and IP carry the bytes, HTTP gives them shape, TLS keeps them private, DNS finds the server, and real-time protocols keep a line open so the server can speak first.**

Frameworks hide all of this, until a timeout, a "connection refused", a certificate error or a WebSocket that works on your laptop but not in production. Each lesson here builds one piece by hand in a small folder called `wire/`, using only Node's built-in modules, so you see exactly what your framework does for you. The full Mama Put API is built in the [[backend/frameworks/index|framework subjects]].

## Lessons

### TCP/IP

1. [[backend/02-networking-and-protocols/01-tcp-ip-1/index|01 — TCP/IP 1: Addresses, Ports and the Handshake]]: what IP, TCP and ports do, the three-way handshake, and a server that answers orders over raw TCP.
2. [[backend/02-networking-and-protocols/02-tcp-ip-2/index|02 — TCP/IP 2: Byte Streams, Timeouts and Connection Limits]]: why one chunk isn't one message, framing with a line buffer, idle timeouts, TIME_WAIT and keep-alive.

### HTTP internals

3. [[backend/02-networking-and-protocols/03-http-internals-1/index|03 — HTTP Internals 1: The Message on the Wire]]: the request line, headers, blank line and body, and an HTTP server written on raw TCP.
4. [[backend/02-networking-and-protocols/04-http-internals-2/index|04 — HTTP Internals 2: Keep-Alive, Chunked Bodies, HTTP/2 and HTTP/3]]: reusing connections, chunked bodies in hexadecimal, and what HTTP/2 and HTTP/3 change.

### TLS

5. [[backend/02-networking-and-protocols/05-tls-1/index|05 — TLS 1: What HTTPS Promises, and the Handshake]]: what TLS does and doesn't protect, the one-round-trip handshake, and the chain of trust.
6. [[backend/02-networking-and-protocols/06-tls-2/index|06 — TLS 2: Certificates in Your Own Backend]]: serving HTTPS, why clients refuse self-signed certificates, termination at the load balancer, HSTS and mutual TLS.

### DNS

7. [[backend/02-networking-and-protocols/07-dns/index|07 — DNS for Backend Engineers]]: following a lookup, record types, and moving servers safely with TTLs.

### API styles

8. [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|08 — REST, GraphQL and gRPC 1: One Menu, Three Shapes]]: the same request three ways, and protobuf encoded by hand.
9. [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|09 — REST, GraphQL and gRPC 2: What Each One Costs, and Choosing]]: the N+1 problem and a batch loader, caching, changing an API, and choosing.

### Real-time and WebSockets

10. [[backend/02-networking-and-protocols/10-real-time-1/index|10 — Real-time 1: Polling, Long Polling, Server-Sent Events and WebSockets]]: what polling costs, the four ways side by side, and server-sent events by hand.
11. [[backend/02-networking-and-protocols/11-real-time-2/index|11 — Real-time 2: The WebSocket Handshake by Hand]]: the upgrade request, computing the accept value, and checking `Origin`.
12. [[backend/02-networking-and-protocols/12-real-time-3/index|12 — Real-time 3: Reading and Writing WebSocket Frames]]: opcodes, lengths and masking byte by byte, and an echo server a real client talks to.
13. [[backend/02-networking-and-protocols/13-real-time-4/index|13 — Real-time 4: Keeping Connections Alive]]: auth on connect, heartbeats, backoff with jitter, and catching up on missed events.
14. [[backend/02-networking-and-protocols/14-real-time-5/index|14 — Real-time 5: Scaling WebSockets Across Servers]]: pub/sub between servers, how many connections a server holds, slow clients, and load testing.

## By the end you'll be able to

Read any request at the byte level, explain where its time goes (handshakes, round trips, lookups), set up HTTPS correctly behind a load balancer, move a server without stranding users, choose an API style and name what it costs, and build real-time features that survive bad networks and more than one server. You'll have a `wire/` folder with a TCP server, an HTTP server, an HTTPS server, a protobuf encoder, a batch loader, an SSE stream and a WebSocket server, all written by hand and all tested.

## Related

- [[networking/index|Networking]]: the same ground in much more depth, from the link layer up.
- [[backend/03-api-engineering/index|03. API Engineering]]: the next section, designing the requests themselves.

## About this section

Added 2026-11-29 as stage 2 of the backend roadmap (see the backend thread in `BUILD-PLAN.md`). Every lesson has a lab in `labs/typescript/` beside it (except TLS 1 and DNS, which use command-line tools), and its pictures come from `scripts/diagrams/backend_networking.py`, which asserts every number before drawing.
