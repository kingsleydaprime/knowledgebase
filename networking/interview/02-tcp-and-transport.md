---
id: 6fea28c2-6a1d-4dd7-9ab0-7be75c583fb1
kind: interview-bank
---

# Networking Interview Questions: TCP and Transport

These questions check whether you know what TCP is doing for you, and what it's quietly doing to you: the handshake's cost, the socket states that point at your own bugs, the delays and stalls that come from TCP's guarantees, and when UDP is the better choice. Interviewers love the ones you can only answer if you've operated a server.

## Connections

### Three messages in the handshake
<!-- q: interview id="9d01294b" level="beginner" hot="2" -->

Why is the TCP handshake three messages and not two?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Each side must confirm that *both* directions work.
- SYN proves the client can send; SYN-ACK proves the server received it and can send; the final ACK proves the client received the server's message.
- With only two messages, the server never learns that its own packets arrive.
- The handshake also exchanges an initial sequence number for each direction, since TCP is full-duplex.

**Follow-up:** Why is the initial sequence number random, and what does the handshake cost?

**Detail worth adding:** A predictable sequence number would let an attacker who can't see the traffic inject data into a connection or complete a handshake while faking a source address, so it's randomised for security. The handshake costs one full round trip before any data, and TLS adds one or two more. That tax is the whole motivation for connection reuse and for QUIC.

**Revise:** [[networking/06-tcp-connection-lifecycle|TCP Connection Lifecycle]].

</details>

### Thousands of TIME_WAIT sockets
<!-- q: interview id="50b211be" level="intermediate" hot="2" -->

What is `TIME_WAIT`, why does it exist, and what do you do when you have 50,000 of them?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The side that closes first waits twice the maximum segment lifetime (60 s on Linux) before freeing the socket.
- Reason one: if the final ACK is lost, the peer resends its FIN, and someone must be there to answer it.
- Reason two: a delayed duplicate packet from the old connection could otherwise be accepted by a new connection using the same addresses and ports.
- The real fix for 50,000 is to reuse connections (keep-alive, pooling), which removes the churn instead of managing it.
- Then let the server close first where possible, and enable `net.ipv4.tcp_tw_reuse=1` for outgoing connections.

**Follow-up:** A blog post tells you to turn on `tcp_tw_recycle`. Should you?

**Detail worth adding:** Never. It was removed in Linux 4.12 because it broke badly behind NAT: it assumed each host's TCP timestamps only go up, and many clients behind one NAT address break that, so their connections were silently dropped. Naming this unprompted signals you've operated systems, not just read about them.

**Revise:** [[networking/06-tcp-connection-lifecycle|TCP Connection Lifecycle]].

</details>

### Thousands of CLOSE_WAIT sockets
<!-- q: interview id="52b57f8c" level="intermediate" hot="2" -->

You see thousands of sockets stuck in `CLOSE_WAIT`. What's wrong?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `CLOSE_WAIT` means the peer sent a FIN and *your application* hasn't called `close()`.
- The kernel is waiting on you, so this is a file-descriptor leak in your code.
- It's almost always an error path that returns without closing the socket.
- It ends in "too many open files".

**Follow-up:** And `FIN_WAIT_2` piling up?

**Detail worth adding:** That's the mirror image: *you* closed, and the *peer* hasn't. That's their bug, or a peer that vanished. Reading `ss -tan` and knowing which state blames whom is high-signal, because `CLOSE_WAIT` points straight at application code, not the network.

**Revise:** [[networking/06-tcp-connection-lifecycle|TCP Connection Lifecycle]], [[networking/09-sockets-and-the-network-api|Sockets and the Network API]].

</details>

### Messages corrupted only in production
<!-- q: interview id="65903e72" level="intermediate" hot="2" -->

Your protocol works locally but corrupts messages in production. Why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- TCP is a byte stream, not a message stream.
- `write("HELLO")` then `write("WORLD")` may arrive as one read of `"HELLOWORLD"`, or as `"HEL"` and `"LOWORLD"`.
- You must frame messages yourself, with a length prefix or a delimiter.
- It only shows in production because loopback rarely splits or merges data the way a real network does.

**Follow-up:** What other lies does the socket API tell you?

**Detail worth adding:** A successful `write()` means "copied to the kernel's buffer", not "delivered"; only an application-level acknowledgement proves the peer processed it. A short `read()` is normal, not an error. And a peer whose machine loses power sends nothing, so your socket stays `ESTABLISHED` until you write, which is why heartbeats exist.

**Revise:** [[networking/09-sockets-and-the-network-api|Sockets and the Network API]].

</details>

## Reliability and speed

### Flow control and congestion control
<!-- q: interview id="e9004d65" level="intermediate" hot="1" -->

What's the difference between flow control and congestion control?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Flow control protects the receiver: don't send faster than it can read, using the receive window advertised in every ACK.
- Congestion control protects the network: don't send faster than the path can carry, using a congestion window the sender infers from feedback.
- The sender is limited by whichever window is smaller.
- They fail differently and need different fixes.

**Follow-up:** You see a connection stalled with a zero window. Network problem or application problem?

**Detail worth adding:** Application. A zero receive window means the receiving app isn't reading its socket fast enough, so the buffer is full: look at the consumer. Retransmissions and a shrinking congestion window point at the network path instead. Confusing the two means optimising the wrong thing.

**Revise:** [[networking/07-tcp-reliability-and-flow-control|TCP Reliability and Flow Control]], [[networking/08-congestion-control|Congestion Control]].

</details>

### Head-of-line blocking and HTTP/2
<!-- q: interview id="bfc6609c" level="advanced" hot="2" -->

What is head-of-line blocking in TCP, and why doesn't HTTP/2 fix it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- TCP delivers bytes strictly in order, and its ACKs are cumulative ("I have everything up to 1,999").
- If one segment is lost, later segments wait in the receiver's buffer and can't reach the application until the gap is filled.
- HTTP/2 puts many streams over *one* TCP connection: it removes blocking at the HTTP layer, but TCP underneath still enforces one order, so one lost packet stalls every stream.
- On a lossy network HTTP/2 can be slower than HTTP/1.1 with six connections, which fail independently.
- QUIC (HTTP/3) gives each stream its own ordering, so a loss stalls only its own stream.

**Follow-up:** Doesn't SACK solve this?

**Detail worth adding:** No. Selective ACK tells the *sender* exactly which pieces are missing, so it resends only the gap; that fixes sender efficiency. The receiver still can't hand later bytes to the application out of order, so head-of-line blocking remains.

**Revise:** [[networking/07-tcp-reliability-and-flow-control|TCP Reliability and Flow Control]], [[networking/13-quic-and-modern-transport|QUIC and Modern Transport]].

</details>

### A mysterious 40 ms delay
<!-- q: interview id="04df7e33" level="intermediate" hot="1" -->

What causes a mysterious 40 ms delay in a request-response protocol?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Nagle's algorithm combined with delayed ACKs.
- Nagle (on the sender) won't send a small segment while an earlier small one is unacknowledged.
- Delayed ACK (on the receiver) waits about 40 ms hoping to piggyback the ACK on outgoing data.
- If your app writes a header, then a body, then waits for a reply: Nagle holds the body, the receiver can't answer an incomplete request so it holds its ACK, and both wait for a timer.
- Fix it by writing the whole message in one `write()` or `writev()`, or by setting `TCP_NODELAY`, which most RPC libraries and database drivers do.

**Follow-up:** What's the general lesson in this bug?

**Detail worth adding:** Two optimisations that each make sense locally can combine into a problem neither causes alone. The same class of bug appears in message queues and event loops, so when a delay matches a timer value exactly, look for two mechanisms waiting on each other.

**Revise:** [[networking/07-tcp-reliability-and-flow-control|TCP Reliability and Flow Control]].

</details>

### Why AIMD
<!-- q: interview id="6d8d01ff" level="advanced" hot="1" -->

Why does TCP use AIMD (additive increase, multiplicative decrease)? Why not some other rule?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Chiu and Jain (1989) proved that among linear rules, only AIMD converges to a fair and efficient share from any starting point.
- Additive decrease never becomes fair: flows keep their relative advantage.
- Multiplicative increase is unstable: it overshoots and oscillates.
- So TCP's sawtooth isn't a heuristic; the maths forces it.
- It's resource sharing with no coordinator and no communication between flows, which works because nearly everyone runs it, so a UDP app with no congestion control is defecting.

**Follow-up:** How do CUBIC and BBR differ from classic AIMD?

**Detail worth adding:** CUBIC, Linux's default, grows as a cubic function of the time since the last loss, so it recovers fast on long, fast links and is fairer between flows with different round-trip times. BBR stops treating loss as the signal: it measures the bottleneck bandwidth and minimum round-trip time and paces to match, so it doesn't need to fill queues to learn anything. That matters on wireless, where loss isn't always congestion, and against bufferbloat.

**Revise:** [[networking/08-congestion-control|Congestion Control]].

</details>

### Short responses and slow start
<!-- q: interview id="5e80c8a1" level="intermediate" hot="1" -->

Why don't short HTTP responses use all the available bandwidth?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Slow start: a new connection begins at about 10 segments and doubles each round trip.
- A small response finishes before TCP has found out how fast the path could go.
- So for typical web traffic the limit is the number of round trips, not bandwidth.
- That's why upgrading a link often changes nothing you can measure.

**Follow-up:** What does this mean for how you build web apps?

**Detail worth adding:** Reuse connections, because a warm connection has already grown its window; keep the critical first response small, since about the first 14 KB arrives in the first round trip; and cut round trips (fewer redirects, preconnect, TLS 1.3). Bandwidth upgrades help big downloads; round-trip cuts help everything else.

**Revise:** [[networking/08-congestion-control|Congestion Control]], [[networking/15-network-performance|Network Performance]].

</details>

## Choices

### UDP or TCP
<!-- q: interview id="24b25207" level="intermediate" hot="2" -->

When would you choose UDP over TCP?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- When TCP's guarantees are harmful, not just unnecessary.
- Real-time media: a late packet is worse than a lost one, and retransmission would stall the stream.
- Independent streams, where TCP's single order creates head-of-line blocking between unrelated messages.
- A single small request and reply, like DNS, where a handshake would triple the cost.
- When you need behaviour TCP can't give: partial reliability, your own congestion control, or a connection that survives an IP change; TCP lives in the kernel and can't be reshaped.

**Follow-up:** What responsibility do you take on by choosing UDP?

**Detail worth adding:** Congestion control. A UDP app sending at a fixed rate starves every TCP flow sharing the path and can drive congestion collapse. QUIC and WebRTC both implement full congestion control in user space because they had to. This is what the interviewer is listening for.

**Revise:** [[networking/05-udp-and-ports|UDP and Ports]], [[networking/13-quic-and-modern-transport|QUIC and Modern Transport]].

</details>

### From select to epoll
<!-- q: interview id="430aca76" level="advanced" hot="2" -->

Walk me from `select()` to `epoll`. Why did each one exist?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The driver was C10K: one blocking thread per connection costs about 1 MB of stack plus scheduling, yet most connections sit idle.
- `select()` passes a bitmap of all descriptors every call and the kernel scans them all: O(n) per call, capped at 1,024.
- `poll()` uses an array with no cap, but is still O(n).
- `epoll` (and `kqueue`) registers descriptors once and returns only the ready ones: O(ready), scaling to millions.
- `io_uring` shares submission and completion rings with the kernel and submits whole operations, genuinely async even for file I/O; each step stops re-telling the kernel what you care about.

**Follow-up:** What's the catch with an event loop?

**Detail worth adding:** Any blocking work stalls every connection on that loop, hence "never block the event loop" in Node, and why Redis is blazing until someone runs `KEYS *`. Threads came back as green or virtual threads (goroutines, Java's Loom): the readable blocking style and the efficient multiplexed execution never had to match.

**Revise:** [[networking/09-sockets-and-the-network-api|Sockets and the Network API]], [[os/10-io-models|I/O Models]].

</details>
