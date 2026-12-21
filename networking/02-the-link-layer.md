---
id: a0d25ad6-4394-49e3-8b6f-4cd10059624e
---

# The Link Layer — Getting to the Next Machine

**The link layer is the part of networking that moves data from one machine to the very next machine it is directly connected to, over a cable or Wi-Fi.**

## What the link layer is
<!-- bite: 81d284c9-497b-4606-9302-7b33a9238e66 -->

How does data get from your phone to your router? When your phone sends something to your home router, this is the layer doing it. It knows nothing about the wider internet, only the next hop.

## Think of it like this
<!-- bite: a983b03a-9eb0-4523-a87c-013df0103761 -->

Imagine a big office building. To send a memo to someone in another building, you write their full postal address on it — but you don't carry it there yourself. You hand it to the mailroom **on your floor**. The mailroom only knows about desks on this floor and the loading dock downstairs.

- The **postal address** is the IP address — it identifies the final destination anywhere in the world, and it doesn't change as the memo travels.
- The **"hand it to the desk by the door"** step is the link layer — it only knows the people it can physically reach, and it's re-done at every single hop.

So a packet has **two destination addresses at once**, and this trips up nearly everyone learning networking: the IP address of where it's ultimately going (constant end-to-end) and the MAC address of the next machine on this wire (rewritten at every hop).

## Frames, and why MTU matters
<!-- bite: 6d385be1-f7e6-4a75-9829-ab101354dc7d -->

The link layer's unit is a **frame**: a header, a payload (which is the entire IP packet), and a trailer holding a checksum. An Ethernet frame carries at most **1500 bytes** of payload by default — that limit is the **MTU** (Maximum Transmission Unit).

MTU sounds like trivia. It is one of the top causes of "the connection hangs on large responses but small requests work fine":

- If an IP packet is bigger than the next link's MTU, something must **fragment** it or drop it. IPv4 routers could fragment; IPv6 routers refuse to, and send back an ICMP "Packet Too Big."
- Hosts discover the smallest MTU on the path (**Path MTU Discovery**) by setting the *don't fragment* bit and listening for those ICMP messages.
- **If a firewall blocks ICMP** — a depressingly common "hardening" decision — those messages never arrive. The sender keeps sending packets that are too big, and they keep getting silently dropped. Small packets (the handshake, a `GET`) fit and work fine; the first big response vanishes. The connection just... stalls. This is the **PMTU black hole**, and it's why "block all ICMP" is bad advice.

Tunnels (VPN, VXLAN, [[devops/10-orchestration/index|Kubernetes overlay networks]]) add their own headers, shrinking the usable MTU below 1500 — which is why MTU bugs show up so often in container networking specifically.

**Jumbo frames** (MTU ~9000) exist in data centres to cut per-packet overhead, but only work if *every* device on the path agrees.

## MAC addresses
<!-- bite: 3d0ef9e3-b55f-4aeb-8b55-36a2cddf6897 -->

A **MAC address** is 48 bits, burned into the network interface at manufacture (`a4:83:e7:2b:11:9f`). The first half identifies the vendor. Properties worth internalising:

- **Flat, not hierarchical.** Unlike IP, you cannot look at a MAC and infer where it is. There is no routing on MAC addresses across the internet — it wouldn't scale, because every switch would need an entry for every device on Earth. Hierarchy is exactly what makes [[networking/03-ip-addressing-and-subnetting|IP addressing]] scalable.
- **Locally meaningful only.** A MAC address is only useful within one broadcast domain.
- **Randomised now, for privacy.** Modern phones/laptops rotate their Wi-Fi MAC per network, because a stable MAC is a perfect tracking identifier for anyone listening.

## ARP — the join between layers 3 and 2
<!-- bite: e7eadc7b-1651-44d0-8312-104529c5c2d3 -->

Your host has an IP packet for `192.168.1.1` and needs the MAC to put in the frame. It doesn't know it. So it **shouts**:

```text
ARP request  (broadcast to ff:ff:ff:ff:ff:ff): "Who has 192.168.1.1? Tell 192.168.1.42"
ARP reply    (unicast back):                   "192.168.1.1 is at a4:83:e7:2b:11:9f"
```

The answer goes in the **ARP cache** (`ip neigh` on Linux) for a few minutes.

ARP has no authentication whatsoever. Anyone on the segment can answer *any* request, or send unsolicited replies. That's **ARP spoofing** — the classic LAN man-in-the-middle, and the reason [[cybersecurity/03-network-security/02-network-segmentation|network segmentation]] and [[cybersecurity/03-network-security/03-vpns-and-encryption-in-transit|encryption in transit]] are not optional even "inside the perimeter." Your traffic being encrypted is what makes ARP spoofing an annoyance rather than a catastrophe.

IPv6 replaces ARP with **NDP** (Neighbor Discovery), which uses multicast rather than broadcast and can be secured — though usually isn't.

## Hubs, switches, and broadcast domains
<!-- bite: 0a8265a0-e834-4384-a05f-24fc943a70c7 -->

Three generations of "the box in the middle," and the difference explains most LAN behaviour:

- A **hub** (extinct) repeats every bit to every port. Everyone hears everything; two simultaneous senders collide. This is one **collision domain**.
- A **switch** learns which MAC lives behind which port (by watching source addresses on incoming frames) and forwards a frame only to the right port. Each port is its own collision domain, so there are effectively no collisions on modern full-duplex switched Ethernet. **CSMA/CD** — the classic collision-detection algorithm in every textbook — is essentially dead history on wired networks. It still matters conceptually on Wi-Fi, which uses CSMA/**CA** (collision *avoidance*), because radios can't listen while transmitting.
- A **router** connects different networks and operates on IP. It is where one **broadcast domain** ends.

**Broadcast domain** is the concept that matters: the set of machines that receive each other's broadcasts (like ARP). A switch forwards broadcasts everywhere; a router does not. Too many machines in one broadcast domain means broadcast traffic drowns everyone — which is *the* reason to split networks up.

**VLANs** let one physical switch host several logical broadcast domains by tagging frames with a VLAN ID (802.1Q). This is how a single switch serves separate "production" and "guest" networks, and it's the physical mechanism behind a lot of [[cybersecurity/03-network-security/02-network-segmentation|segmentation]] policy.

## Wi-Fi, briefly, because it breaks assumptions
<!-- bite: 908cdfdd-01e8-49ee-a657-c880f197e57c -->

Wired Ethernet is nearly lossless — a dropped packet almost always means congestion. Wi-Fi is not:

- Loss comes from **interference and distance**, not congestion. This wrecks the core assumption of classic [[networking/08-congestion-control|congestion control]] ("loss means slow down"), which is part of why loss-based algorithms behave badly on wireless and why **BBR** measures the path instead of waiting for loss.
- It's **half-duplex and shared** — the access point and every client contend for the same air. Your "1 Gbps Wi-Fi" is shared with everyone in range.
- It retransmits at layer 2, which turns loss into **latency variance** (jitter) instead of loss. Good for TCP throughput, bad for real-time audio.

## Key insight
<!-- bite: 87e65994-b4da-4df6-85fb-9f7fafb43e9c -->

The link layer is where the **abstraction is deliberately broken and re-made at every hop**. The IP header stays intact end-to-end; the Ethernet frame around it is destroyed and rebuilt by every router on the path. Understanding that a packet has a permanent final address *and* a temporary next-hop address is the single mental shift that makes routing, ARP, NAT, and traceroute all make sense at once.

## Check your understanding
<!-- bite: 928ea3e8-fffc-439b-a36f-a5cfd5c3b368 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d066835b" -->
   A packet travels from your laptop through three routers to a server. Which address in it changes at every hop?

   - [ ] The destination IP address
   - [x] The destination MAC address
   - [ ] Both
   - [ ] Neither

   <details><summary>Answer</summary>

   The MAC address. The IP address names the final destination and stays the same end to end. The Ethernet frame around it is rebuilt at each hop with the next machine's MAC.

   </details>

2. <!-- q: exact id="1aff7289" answer="1500" -->
   What is the default MTU of Ethernet, in bytes of payload per frame?

   <details><summary>Answer</summary>

   1500. Tunnels such as VPNs and container overlay networks add their own headers, so the usable MTU inside them is smaller.

   </details>

3. <!-- q: open id="5dfa592b" -->
   A server sits behind a firewall that blocks all ICMP. Small requests work, but large responses hang forever. Explain what is going on.

   <details><summary>Answer</summary>

   It's a Path MTU Discovery black hole. Some link on the path has a smaller MTU, so large packets with the don't-fragment bit set are dropped, and the router sends back an ICMP "too big" message. The firewall blocks that message, so the sender never learns to send smaller packets and keeps sending ones that get dropped. Small packets fit and work fine. Don't block all ICMP.

   </details>

4. <!-- q: mcq id="bfb3781d" -->
   Your laptop at `192.168.1.42` wants to send to the gateway `192.168.1.1` but doesn't know its MAC address. What does it do?

   - [ ] Asks a DNS server
   - [x] Broadcasts an ARP request, "who has 192.168.1.1?", and caches the reply
   - [ ] Sends the frame to every MAC it knows
   - [ ] Uses the gateway's IP address as the MAC

   <details><summary>Answer</summary>

   ARP. The request goes to the broadcast address `ff:ff:ff:ff:ff:ff`, the owner replies directly, and the answer is kept in the ARP cache (`ip neigh`) for a few minutes. ARP has no authentication, which is what ARP spoofing abuses.

   </details>

5. <!-- q: mcq id="f656f9f1" -->
   Where does a broadcast domain end?

   - [ ] At a switch
   - [x] At a router
   - [ ] At a hub
   - [ ] At the Wi-Fi access point

   <details><summary>Answer</summary>

   At a router. A switch forwards broadcasts to every port; a router doesn't forward them between networks. VLANs split one switch into several broadcast domains.

   </details>

6. <!-- q: open id="9efeef33" -->
   Why does packet loss on Wi-Fi confuse classic congestion control, which treats loss as a signal to slow down?

   <details><summary>Answer</summary>

   On wired Ethernet, loss almost always means congestion, so slowing down is right. On Wi-Fi, loss often comes from interference or distance. Slowing down doesn't fix that and only wastes the link. This is part of why BBR measures the path's bandwidth and delay instead of waiting for loss.

   </details>

## Related
<!-- bite: 634ee10d-dd64-4362-852d-b1298097150e -->
- [[networking/03-ip-addressing-and-subnetting|IP Addressing & Subnetting]] — the hierarchical addressing MAC can't do
- [[networking/04-routing|Routing]] — how the next hop is chosen
- [[networking/16-debugging-networks|Debugging Networks]] — `ip neigh`, `arping`, and diagnosing MTU black holes
- [[cybersecurity/03-network-security/02-network-segmentation|Network Segmentation]] — VLANs and broadcast domains as a security boundary

## About this lesson
<!-- bite: 4740dcdd-b70f-4dd9-a054-9c4fa115e3d9 -->

**Level:** Beginner. **Covers:** the layer under IP. Its entire job: move a frame **one hop**, across one physical medium, to a directly-attached neighbour. It has no concept of "the internet."
