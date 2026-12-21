---
id: 9a1d7f6e-9bf9-4ade-9131-5abeda990ada
---

# Congestion Control

**Congestion control is how computers sending data across the internet slow down on their own when the network gets crowded, so it does not jam.**

## What congestion control is
<!-- bite: b8e4cfd4-0d63-4655-87cc-dcf8bbcccf29 -->

Who stops the internet from jamming? Nobody is in charge of the traffic. Each sender watches for signs of trouble and adjusts, which is part of why a video call gets blurry instead of freezing when the connection is busy.

## Think of it like this
<!-- bite: 927bbf74-c822-46ac-9052-9b2ff5bd700d -->

A hundred cars all want to use one bridge. Nobody is directing traffic. There is no radio between drivers. If everyone drives on at once, the bridge jams and *nobody* crosses — worse than if they'd taken turns.

So each driver follows a private rule: **"speed up slowly while things are moving; slow down hard the moment I see trouble."** Nobody agreed to this rule. Nobody enforces it. But if enough drivers follow it, the bridge stays flowing and everyone gets roughly a fair share.

The remarkable part isn't the rule — it's that **"increase gently, decrease sharply" is the only shape of rule that converges to fairness.** That's a theorem, not a heuristic, and it's the reason TCP looks the way it does.

## The problem: congestion collapse
<!-- bite: 228d5d33-51de-4fe7-b18b-3b19f7516327 -->

In October 1986, the link between LBL and UC Berkeley — 400 yards apart — dropped from 32 kbps to **40 bps**. A thousandfold collapse.

The mechanism is a feedback loop that eats itself: the network gets loaded → queues fill → packets are dropped → senders time out and retransmit → **more** traffic enters an already-overloaded network → more drops. The network is now saturated with retransmissions of packets that will also be dropped. Throughput approaches zero while utilisation approaches 100%.

Van Jacobson's response (1988) is the algorithm every TCP still descends from. The core insight, which was not obvious at the time: **packet loss is a signal.** The network can't tell you it's congested — there's no message for that — but a dropped packet *is* the message, because on a wired link, loss is overwhelmingly caused by a full queue rather than corruption.

## The congestion window
<!-- bite: 2d2ae4cd-3752-40ab-a514-c6f83fbb195d -->

The sender keeps a second limit alongside the [[networking/07-tcp-reliability-and-flow-control|receive window]]:

```text
bytes in flight ≤ min(receive window, congestion window)
                       └─ receiver's limit    └─ sender's guess about the network
```

`cwnd` is never told to the sender by anyone. It is a **continuously-updated guess**, revised by feedback. The whole field is about how to make that guess well.

### Slow start — find the ceiling fast

Start at ~10 segments (`IW10`) and **double `cwnd` every RTT**. Despite the name it's exponential and aggressive — "slow" only relative to the pre-1988 behaviour of blasting a full window immediately.

Doubling continues until loss occurs or `cwnd` crosses `ssthresh`, then it switches to congestion avoidance.

The practical consequence is one of the most useful facts in web performance: **a new connection cannot use the available bandwidth immediately.** Reaching 10 Mbps on a 100ms RTT path takes several round trips of doubling. Short HTTP responses *never leave slow start* — they finish before TCP has figured out how fast it could have gone. So for most web traffic, **the bottleneck isn't bandwidth, it's the number of round trips.** That's why connection reuse, HTTP/2 multiplexing, and QUIC's 0-RTT matter so much more than a faster link.

### Congestion avoidance — AIMD

Past `ssthresh`, switch to **AIMD**: **A**dditive **I**ncrease, **M**ultiplicative **D**ecrease.

- No loss for an RTT → `cwnd += 1 segment` (linear, cautious)
- Loss detected → `cwnd = cwnd / 2` (halve it, immediately)

Plotted, this gives TCP's characteristic **sawtooth**: slow climb, sharp drop, repeat. It looks wasteful — the sender is deliberately probing until it causes a drop — and it is. But Chiu & Jain proved (1989) that among linear control rules, **only** additive-increase/multiplicative-decrease converges to a fair *and* efficient allocation from arbitrary starting points. Additive decrease doesn't converge to fairness; multiplicative increase doesn't converge to stability. The shape is forced.

**Fast recovery** (Reno) softens the drop: on a fast-retransmit (3 dupACKs), halve `cwnd` and continue from there rather than collapsing to 1 and re-entering slow start. That's the difference between "the network dropped one packet" and "the network went away" — a timeout means the latter, and *does* reset to slow start.

## The modern algorithms
<!-- bite: 44d7b099-2cd0-47e9-8dd4-6613222da341 -->

**CUBIC** (Linux default since 2.6.19, and Windows since 2019) fixes Reno's problem on high-bandwidth long-distance links, where additive increase takes absurdly long to refill a large window. It grows `cwnd` as a **cubic function of time since the last loss** — fast when far from the previous ceiling, cautious near it, then aggressive again if the ceiling seems to have moved. It's also *RTT-independent*, which fixes a real unfairness in Reno where short-RTT flows grow their windows faster and starve long-RTT ones.

**BBR** (Google, 2016) rejects the premise. Loss-based control has two flaws that got worse over time:

- **It only reacts after the queue is already full.** By design it *fills* buffers before backing off, adding queueing delay.
- On wireless and long-haul links, **loss isn't only congestion**, so loss-based algorithms back off for no reason.

BBR instead models the path directly: continuously estimate the **bottleneck bandwidth** and the **minimum RTT**, and send at exactly `BtlBw × RTprop` — the bandwidth-delay product, the amount in flight that keeps the pipe full *without* building a queue. It periodically probes higher to detect more bandwidth, and lower to re-measure the true minimum RTT.

This targets the right operating point in theory (Kleinrock's optimum). In practice BBRv1 could be unfair to CUBIC flows and had issues with shallow buffers; BBRv2/v3 incorporate loss and ECN signals to fix that. Worth knowing because **it's what YouTube and much of Google's traffic uses**, and it's a switchable sysctl on Linux (`net.ipv4.tcp_congestion_control=bbr`) that measurably helps on lossy or long-distance paths — one of the highest-leverage single-line server tunings available.

## Bufferbloat — the pathology everyone has felt
<!-- bite: a0572e08-27df-48f1-82cd-72947560406e -->

Memory got cheap, so router and modem vendors added enormous buffers, reasoning that a buffered packet beats a dropped one. This was a mistake.

Loss-based congestion control **needs** loss as its signal. Give it a huge buffer and it fills the entire thing before noticing anything is wrong. Now every packet queues behind seconds' worth of data. Throughput is fine; **latency is destroyed**.

This is exactly the "someone started a big upload and now video calls stutter and web pages take five seconds to start" experience. The buffer that was supposed to help is holding your latency-sensitive packets behind a bulk transfer.

The fixes are all about managing the queue rather than the sender: **AQM** (Active Queue Management) — **CoDel** drops packets based on how long they've been *queued* rather than how full the queue is, and **fq_codel** additionally gives each flow its own queue so a bulk transfer can't monopolise the buffer. Enabling `fq_codel` (or `cake` on a home router) is a genuinely transformative one-line change.

**ECN** (Explicit Congestion Notification) is the cleaner answer: routers *mark* packets instead of dropping them, and the receiver echoes the mark back. Congestion signalled without loss and without delay. Adoption has been slow for a very instructive reason — some middleboxes historically dropped packets with ECN bits set, so enabling it broke connectivity for a minority of users, and nobody would ship a feature that breaks 1% of traffic. That's [[networking/14-nat-firewalls-and-middleboxes|protocol ossification]] in one sentence.

## Incast — the data-centre failure mode
<!-- bite: f5d2f3f9-590c-46b8-92b6-0179958da051 -->

Worth knowing because it bites in [[architecture/index|distributed systems]] specifically. A client fans out a request to 40 servers ([[architecture/02-building-blocks/index|scatter-gather]]); all 40 reply at once. Their responses collide at the top-of-rack switch, its shallow buffer overflows, and packets are lost — often the *last* packets of a response, with nothing after them to trigger fast retransmit. So you wait for an **RTO: 200ms+ in a data centre where RTTs are microseconds.**

The result is a latency distribution that's mostly sub-millisecond with a p99 in the hundreds of milliseconds — the classic "tail latency" signature. Mitigations: smaller RTO minimums, ECN/DCTCP, staggering the fan-out, and application-level hedging. It's a good example of why p99 latency in distributed systems so often has a *transport-layer* explanation that never shows up in application profiling.

## Key insight
<!-- bite: 23e94ec9-0599-4e53-9672-e4e7d5df1513 -->

Congestion control is a **distributed algorithm running on machines that never communicate, allocating a resource none of them can observe, with no enforcement mechanism.** It works because the rule's *shape* — gentle increase, sharp decrease — provably converges to fairness, and because nearly everyone voluntarily runs it. The internet's stability rests on cooperation that is technically optional. That's also why writing a [[networking/05-udp-and-ports|UDP]] application without congestion control isn't just risky engineering — it's defection from the agreement that keeps the whole thing standing.

## Check your understanding
<!-- bite: 71451546-0063-43e9-9090-d06eed52e7b2 -->

Try each one before you open the answer.

1. <!-- q: exact id="1f75bee5" answer="80" -->
   A new TCP connection starts with a congestion window of 10 segments and doubles it every round trip during slow start, with no loss. How many segments is the window after 3 round trips?

   <details><summary>Answer</summary>

   80: 10 → 20 → 40 → 80. Short responses often finish before the window grows very large, which is why round trips, not bandwidth, limit most web traffic.

   </details>

2. <!-- q: exact id="abe69fef" answer="31" -->
   In congestion avoidance, a connection's window is 60 segments when a loss is detected by three duplicate ACKs. With Reno's AIMD and fast recovery, it halves, then grows by 1 segment per round trip. What is the window after 1 more loss-free round trip?

   <details><summary>Answer</summary>

   31. Multiplicative decrease halves 60 to 30, then additive increase adds 1. That slow climb and sharp drop is TCP's sawtooth.

   </details>

3. <!-- q: open id="c19b9ac3" -->
   Why must the rule be additive increase and multiplicative decrease, rather than, say, decreasing by a fixed amount on loss?

   <details><summary>Answer</summary>

   Chiu and Jain proved that among simple linear rules, only additive increase with multiplicative decrease converges to a share that is both fair and efficient, from any starting point. Additive decrease doesn't converge to fairness, and multiplicative increase isn't stable. The sawtooth shape is forced by the maths.

   </details>

4. <!-- q: mcq id="7adc70fc" -->
   Someone at home starts a large upload, and everyone's video calls start stuttering, even though the connection isn't losing packets. What is the most likely cause?

   - [ ] The ISP is throttling video
   - [x] Bufferbloat: an oversized router buffer fills up, so every packet waits behind the upload
   - [ ] UDP has no congestion control
   - [ ] The MTU is too small

   <details><summary>Answer</summary>

   Bufferbloat. Loss-based congestion control fills the whole buffer before it sees a drop, so latency soars while throughput looks fine. Queue management such as `fq_codel` or `cake` on the router fixes it.

   </details>

5. <!-- q: mcq id="01e10896" -->
   How does BBR decide how fast to send?

   - [ ] It doubles its rate until a packet is lost
   - [x] It measures the path's bottleneck bandwidth and minimum RTT, and keeps about their product in flight
   - [ ] It copies the rate of other flows on the same link
   - [ ] It uses a fixed rate set by the administrator

   <details><summary>Answer</summary>

   BBR models the path and sends at the bandwidth-delay product, enough to keep the pipe full without building a queue. Loss-based algorithms such as Reno and CUBIC instead keep probing until something drops.

   </details>

6. <!-- q: open id="1cbf6f8b" -->
   A service asks 40 backend servers for data at once, and they all reply at the same moment. Most requests take under a millisecond, but p99 is over 200 ms. What transport problem explains this?

   <details><summary>Answer</summary>

   Incast. The 40 replies arrive together at one switch port, its shallow buffer overflows, and packets are dropped, often the last ones of a response, so nothing follows them to trigger fast retransmit. The sender has to wait for a retransmission timeout of 200 ms or more, in a network whose RTT is microseconds. Mitigations include ECN or DCTCP, smaller minimum RTOs and staggering the fan-out.

   </details>

## Related
<!-- bite: 04d1c0cf-ff19-47c7-b4bb-e19b1bdd0fe1 -->
- [[networking/07-tcp-reliability-and-flow-control|TCP Reliability & Flow Control]] — the other window
- [[networking/15-network-performance|Network Performance]] — BDP, and why round trips dominate
- [[networking/13-quic-and-modern-transport|QUIC]] — congestion control moved to userspace, where it can be iterated on
- [[architecture/04-distributed-systems/index|Distributed Systems]] — incast, tail latency, and scatter-gather
- [[control-theory/index|Control Theory]] — AIMD is a feedback controller with a delayed, noisy plant. The maths that explains why it oscillates, and why the delay is the hard part

## About this lesson
<!-- bite: c4abf926-42f3-43f6-a531-cb813a5dfaf6 -->

**Level:** Advanced. **Covers:** the most intellectually interesting thing in networking, and the least understood. It's a **distributed resource-allocation algorithm with no coordinator**: millions of independent senders, no communication between them, no central authority, sharing a resource none of them can measure — and it works well enough that the internet has not collapsed since 1986.
