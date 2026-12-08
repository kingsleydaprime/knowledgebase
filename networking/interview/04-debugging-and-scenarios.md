---
id: 9f7a2b0e-58e8-49e0-9f94-558ee04b69b2
kind: interview-bank
---

# Networking Interview Questions: Debugging and Scenarios

These are the questions that actually separate people. Reciting the handshake is the minimum; driving an investigation is the signal. In every one, say your method out loud: the interviewer is marking how you narrow the search, not whether you guess right at once.

## Finding the fault

### "The service is down"
<!-- q: interview id="27a99bc6" level="intermediate" hot="2" -->

"The service is down." Walk me through your investigation.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Go down the layers, cheapest question first.
- Does the name resolve? `dig +short svc`, then `dig @8.8.8.8 svc` to tell a wrong record from a stale resolver.
- Is the host reachable? `mtr host` (not just `ping`, since ICMP is often blocked). Is the port open? `nc -vz host port`, often the most useful step.
- Does TLS complete? `openssl s_client -connect host:443 -servername host`, checking dates and the full chain. Does the app answer? `curl -v`, with `curl -w` for timings.
- Only then a packet capture, with a tight filter.

**Follow-up:** What makes each step a good step?

**Detail worth adding:** Each one gives a yes-or-no answer that rules out about half of the remaining causes. Starting with `tcpdump` and no hypothesis wastes an hour; saying so shows judgement.

**Revise:** [[networking/16-debugging-networks|Debugging Networks]].

</details>

### Refused or hanging
<!-- q: interview id="17494f49" level="intermediate" hot="2" -->

What's the difference between "connection refused" and a connection that hangs?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- "Connection refused" is instant: you reached the host and something said no (a TCP RST or an ICMP unreachable).
- That means nothing is listening on the port, or a firewall is set to REJECT.
- A hang until timeout means something is silently dropping packets: a firewall or security group set to DROP, a wrong route, or an MTU black hole.
- So refused points at the application; a hang points at the network in between.
- Cloud security groups drop, so they hang; a stopped service refuses at once.

**Follow-up:** The service is running, yet connections from other machines are refused. What's the most common cause?

**Detail worth adding:** It's bound to `127.0.0.1` instead of `0.0.0.0`, so it only accepts connections from the same machine. `ss -lntp` shows the listening address in one line. It's the most common self-inflicted "refused", especially in containers.

**Revise:** [[networking/16-debugging-networks|Debugging Networks]], [[networking/09-sockets-and-the-network-api|Sockets and the Network API]].

</details>

### Large responses hang over the VPN
<!-- q: interview id="64fef59f" level="intermediate" hot="2" -->

An app works on the office LAN, but large responses hang over the VPN. What's your first hypothesis?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An MTU (path MTU) black hole.
- The VPN wraps packets in extra headers, so the usable MTU drops below 1,500.
- Packets bigger than the path allows are dropped, and the ICMP "Packet Too Big" replies that would tell the sender to shrink them are blocked by a firewall.
- Small packets (the handshake, the request) fit; the first big response disappears.

**Follow-up:** How do you confirm it, and how do you fix it?

**Detail worth adding:** Confirm with `ping -M do -s 1472 <host>` (1,472 bytes plus 28 of headers makes 1,500), lowering the size until it passes; that's the real path MTU. Fix by allowing ICMP type 3 code 4, clamping the TCP MSS on the tunnel (`--clamp-mss-to-pmtu`), or lowering the interface MTU. Kubernetes overlay networks hit the same bug.

**Revise:** [[networking/14-nat-firewalls-and-middleboxes|NAT, Firewalls and Middleboxes]].

</details>

## Performance

### Fast locally, slow on another continent
<!-- q: interview id="f2a8cb5b" level="intermediate" hot="1" -->

Your page loads in 200 ms locally and 3 seconds for users on another continent. The link is 1 Gbps. What's happening?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Latency, not bandwidth: round trips dominate.
- DNS, TCP, TLS and the request take about 4 round trips before the first byte; at 250 ms each, that's a second before anything renders.
- Slow start caps the first response at about 14 KB and doubles each round trip, so a 100 KB page needs several more trips whatever the link speed.
- Latency has a physical floor: light in fibre travels about 200,000 km/s, so distance can't be bought away.

**Follow-up:** Rank the fixes.

**Detail worth adding:** Don't make the request at all (caching, `immutable` on hashed assets), then make it closer (a CDN or edge, the only thing that cuts the round-trip time itself), then make it in fewer trips (TLS 1.3, QUIC 0-RTT, connection reuse, `preconnect`), and only then make it faster. Also remove HTTP/1.1-era domain sharding, which actively hurts here.

**Revise:** [[networking/15-network-performance|Network Performance]].

</details>

### 40 Mbps on a 1 Gbps link
<!-- q: interview id="6dc2d1dd" level="advanced" hot="1" -->

Throughput between two data centres is 40 Mbps on a 1 Gbps link with a 100 ms round trip. Where do you look?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Cause one: a window too small for the bandwidth-delay product. $\text{BDP} = 1\ \text{Gbps} \times 0.1\ \text{s} = 100\ \text{Mbit} = 12.5\ \text{MB}$ must be in flight to fill the link.
- If the receive window is smaller, you can't fill the link; check that window scaling was negotiated (a middlebox stripping it gives exactly "fine locally, slow far away") and that buffer autotuning (`net.ipv4.tcp_rmem`) is on.
- Cause two: packet loss. The Mathis formula, $\text{throughput} \approx \dfrac{1.22 \times MSS}{RTT \sqrt{p}}$, with a 1,500-byte MSS (12,000 bits) and 0.1 s RTT gives about 46 Mbps at a loss rate of just $p = 0.00001$ (0.001%), close to the symptom; at 0.1% loss it falls to about 4.6 Mbps, so even tiny loss caps a long path hard.
- `ss -tin` shows each socket's `cwnd`, `rtt` and `retrans`: rising retransmits mean loss; a small flat window with no retransmits means a window limit.
- `mtr` finds where the loss happens.

**Follow-up:** It's loss on a long path you can't fix. What one-line change might help a lot?

**Detail worth adding:** Switch the congestion control to BBR (`net.ipv4.tcp_congestion_control=bbr`). Loss-based algorithms like CUBIC treat every loss as congestion and back off; BBR paces to its measured bandwidth and round-trip time, so random loss on a long path hurts it far less. And don't pin `SO_RCVBUF` by hand: it turns autotuning off and usually makes things worse.

**Revise:** [[networking/15-network-performance|Network Performance]], [[networking/08-congestion-control|Congestion Control]].

</details>

### p99 far above the median
<!-- q: interview id="daa910a1" level="advanced" hot="1" -->

Why might your p99 latency be 500 ms when your median is 5 ms?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Tail latency often has transport causes that never show in application profiling.
- Tail loss: if the *last* packets of a response are lost, nothing behind them triggers a fast retransmit, so you wait a full retransmission timeout, 200 ms or more where round trips take microseconds.
- Incast: a fan-out to 40 servers returns 40 responses at once that overflow a switch's small buffer.
- Bufferbloat, garbage-collection pauses that coincide with a retransmit, and DNS timeouts.
- Mitigations: hedged requests (send a second request after the p95 time and take the first answer), narrower fan-out, ECN or DCTCP in the data centre, a lower minimum retransmission timeout.

**Follow-up:** Why does the tail matter more than it looks when one request fans out to many backends?

**Detail worth adding:** The user waits for the *slowest* backend. If each call has a 1% chance of hitting its p99, a 100-call fan-out hits at least one with probability $1 - 0.99^{100} \approx 63\%$. So your median user experiences your backends' p99, which is the point of Dean and Barroso's "The Tail at Scale".

**Revise:** [[networking/15-network-performance|Network Performance]].

</details>

### Everything slow during an upload
<!-- q: interview id="3812227f" level="intermediate" hot="1" -->

Everything got slow right after someone started a large upload: video calls stutter, pages take seconds. Bandwidth graphs look fine. What's happening?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Bufferbloat.
- Cheap memory led vendors to fit huge buffers, reasoning that a queued packet beats a dropped one.
- Loss-based congestion control needs loss as its signal, so the upload fills the whole buffer before backing off.
- Every latency-sensitive packet now queues behind seconds of upload data: throughput is fine, latency is destroyed, which is why the bandwidth graph looks healthy.

**Follow-up:** How do you confirm it, and what fixes it?

**Detail worth adding:** Run `mtr` or a ping *during* the upload and watch latency climb across the board. The fix is active queue management: `fq_codel`, or `cake` on a home router. CoDel drops packets based on how long they've *waited* rather than how full the queue is, and the "fq" part gives each flow its own queue so one upload can't take over. It's often a one-line change.

**Revise:** [[networking/15-network-performance|Network Performance]].

</details>

## Middleboxes

### An idle connection that dies
<!-- q: interview id="4b289210" level="intermediate" hot="2" -->

A long-lived WebSocket or database pool connection dies after a few idle minutes. Why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A stateful box in the middle timed out the flow: a NAT entry or a load balancer's idle timeout.
- Both ends still think the connection is `ESTABLISHED`, because nothing told them otherwise.
- You only find out on the next write, minutes later.
- TCP keepalive doesn't help by default: its first probe comes after 2 hours idle.

**Follow-up:** How do you fix it, and how does it show up in an app?

**Detail worth adding:** Send application heartbeats every 30–60 seconds (WebSocket pings, a pool validation query), comfortably under typical timeouts, or lower `TCP_KEEPIDLE`. It shows up as "the first request after a quiet period always fails", which is why connection pools have "test on borrow" and "maximum idle time" settings.

**Revise:** [[networking/14-nat-firewalls-and-middleboxes|NAT, Firewalls and Middleboxes]].

</details>

### Peer-to-peer through two NATs
<!-- q: interview id="b29efb64" level="advanced" hot="2" -->

Two users behind different home routers want a direct peer-to-peer connection. How?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Both are behind NAT with no public address, and a NAT only lets in packets matching an outbound mapping.
- STUN: each peer asks a public server what its address looks like from outside.
- Hole punching: both send packets to each other's outside address at the same time; each outbound packet creates a mapping in its own NAT, so the other's packet now matches and gets in.
- TURN: if that fails, relay through a public server, which always works but costs bandwidth and latency.
- ICE gathers all candidates (local, STUN, TURN) and races them, using whichever connects first; WebRTC runs this.

**Follow-up:** When does hole punching fail, and what does that mean for your budget?

**Detail worth adding:** Against symmetric NAT, which gives a different outside port for each destination, so the address STUN reported isn't the one your peer will hit. Roughly 10–20% of connections fall back to TURN, so you must pay for TURN servers rather than assume peer-to-peer is free.

**Revise:** [[networking/14-nat-firewalls-and-middleboxes|NAT, Firewalls and Middleboxes]].

</details>

### When ECN broke connections
<!-- q: interview id="e68e3a38" level="advanced" hot="1" -->

Why did turning on ECN break connectivity for some users, and what's the general lesson?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- ECN lets routers *mark* packets as congested instead of dropping them: a congestion signal with no loss or delay.
- Some middleboxes dropped packets with the ECN bits set, because they'd never seen them.
- So enabling ECN broke a small share of users, and nobody ships a feature that breaks 1% of traffic; deployment was delayed about 20 years.
- The lesson is protocol ossification: middleboxes enforce assumptions about layers that aren't theirs, so the internet resists change at exactly the layers meant to evolve.
- The same thing hobbled TCP Fast Open and Multipath TCP.

**Follow-up:** How did QUIC's designers respond to this?

**Detail worth adding:** By running over UDP and encrypting almost the whole header, so middleboxes *can't* read it and so can't ossify it. It's Hyrum's law at internet scale: anything others can observe gets depended on, and anything depended on can't change, which is also why you version APIs and keep internals private.

**Revise:** [[networking/13-quic-and-modern-transport|QUIC and Modern Transport]], [[networking/14-nat-firewalls-and-middleboxes|NAT, Firewalls and Middleboxes]].

</details>

### A rate limiter behind a proxy
<!-- q: interview id="ac6f6cdc" level="intermediate" hot="1" -->

You're behind a reverse proxy and your rate limiter isn't working. What's likely wrong?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The server sees the proxy's IP on every request, so everyone shares one bucket.
- Or you trust `X-Forwarded-For`, which the client controls: anyone can send their own and claim any IP, bypassing rate limits and IP allowlists.
- Only trust hops you control: count from the *rightmost* entry inwards by the number of trusted proxies, rather than taking the leftmost.
- Or use the PROXY protocol, which carries the real client address where the client can't forge it.

**Follow-up:** What other bug comes from a proxy re-reading HTTP?

**Detail worth adding:** Request smuggling. When the front proxy and the back-end server disagree about where a request ends (`Content-Length` against `Transfer-Encoding`), an attacker can hide a second request inside the first, which the back end then treats as coming from the next user. It's another case of a middlebox interpreting a layer it doesn't own.

**Revise:** [[networking/14-nat-firewalls-and-middleboxes|NAT, Firewalls and Middleboxes]].

</details>
