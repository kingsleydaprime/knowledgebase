---
id: f188e9de-4661-4a3c-84d4-f4cc31ae0352
kind: interview-bank
---

# Networking Interview Questions: Fundamentals and IP

These questions check whether you can follow a packet from your laptop across the internet: why it needs two addresses, how subnets and routing tables decide where it goes, and what NAT and MTU quietly break. Interviewers want the layer underneath, plus the arithmetic done without hesitation.

## The big picture

### Typing a URL and pressing Enter
<!-- q: interview id="187fe3e0" level="beginner" hot="2" -->

Walk me through what happens when you type a URL and press Enter.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- DNS: the stub resolver asks a recursive resolver, which asks root, then TLD, then authoritative servers, with caching at each layer.
- The host ANDs the destination with its subnet mask to decide local or remote, then uses ARP to find the next hop's MAC address.
- Routers forward the packet hop by hop by longest-prefix match, rewriting the Ethernet frame each hop but leaving the IP header's addresses alone.
- A TCP three-way handshake, a TLS handshake, then the HTTP request and response.
- Count the round trips: DNS, TCP, TLS and the request make about 4 before the first byte of HTML.

**Follow-up:** Why does that round-trip count matter more than bandwidth?

**Detail worth adding:** Each round trip costs the full distance to the server and back, whatever your bandwidth, and TCP slow start caps the first response at about 14 KB. So latency dominates page load, which is why CDNs move servers closer and why TLS 1.3 and QUIC cut handshake round trips. Saying that turns a recitation into an engineering answer.

**Revise:** [[networking/01-what-a-network-is|What a Network Is]], [[networking/15-network-performance|Network Performance]].

</details>

### IP and MAC addresses
<!-- q: interview id="99d068d5" level="beginner" hot="1" -->

Why does a packet need both an IP address and a MAC address?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- They answer different questions.
- The IP address is the final destination and stays the same end to end.
- The MAC address is the next machine on this local link and is rewritten at every hop.
- IP addresses are hierarchical, so a router can hold one entry for millions of addresses; MAC addresses are flat, so they can't be routed globally.

**Follow-up:** What joins the two together?

**Detail worth adding:** ARP. A host knows the IP address of its next hop (the gateway, or the destination if it's local) and broadcasts "who has this IP?"; the owner replies with its MAC, which goes into the frame. It's the translation between layer 3 and layer 2.

**Revise:** [[networking/02-the-link-layer|The Link Layer]].

</details>

## Addressing and routing

### Subnet arithmetic
<!-- q: interview id="fdede915" level="beginner" hot="2" -->

What is `192.168.1.0/24`? How many usable hosts does it have, and what's its broadcast address?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `/24` means the first 24 bits are the network part, leaving 8 bits for hosts.
- That's $2^8 = 256$ addresses, 254 usable, because the network address (`.0`) and broadcast (`.255`) are reserved.
- The broadcast address is `192.168.1.255`, and the mask is `255.255.255.0`.
- A smaller prefix means a bigger network (`/16` is bigger than `/24`): fewer bits pinned down.

**Follow-up:** Now do `10.0.5.37/28` out loud: network, broadcast and usable range.

**Detail worth adding:** A `/28` mask is `.240`, so blocks are $256 - 240 = 16$ addresses: `.0–.15`, `.16–.31`, `.32–.47`. `.37` sits in the `.32` block, so the network is `10.0.5.32`, broadcast `10.0.5.47`, usable `.33` to `.46`, 14 hosts. Practise until it's reflexive; it's the arithmetic they actually make you do, and hesitating reads badly.

**Revise:** [[networking/03-ip-addressing-and-subnetting|IP Addressing and Subnetting]].

</details>

### Switches and routers
<!-- q: interview id="8b418e11" level="intermediate" hot="1" -->

What's the difference between a switch and a router?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A switch works at layer 2 and forwards frames by MAC address.
- It learns which MAC is behind which port by watching source addresses, and floods broadcasts out of every port, so everything on it is one broadcast domain.
- A router works at layer 3, forwards by IP prefix using longest-prefix match, and connects different networks.
- A router does not forward broadcasts: it's where a broadcast domain ends.

**Follow-up:** How do you get several separate networks on one physical switch?

**Detail worth adding:** VLANs. 802.1Q tags mark each frame with a VLAN number, and the switch keeps each VLAN its own broadcast domain, so one box serves, say, staff, guests and cameras separately. Traffic between VLANs must go through a router or firewall, which is the mechanism under most network segmentation.

**Revise:** [[networking/02-the-link-layer|The Link Layer]], [[networking/04-routing|Routing]].

</details>

### Longest prefix match
<!-- q: interview id="855ae2d8" level="intermediate" hot="2" -->

Explain longest prefix match.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- When several routing entries match a destination, the most specific (longest) prefix wins.
- A packet for `192.168.1.5` matches both `192.168.1.0/24` and the default `0.0.0.0/0`; the `/24` wins.
- It makes hierarchical addressing work: a provider advertises a `/16` while a customer inside it advertises a `/24`, and traffic still reaches the customer.
- It's how VPN split tunnelling works: more specific routes point into the tunnel.

**Follow-up:** After installing Docker, you can't reach a corporate server at `172.17.4.10`. Why?

**Detail worth adding:** Docker's default bridge network is `172.17.0.0/16`, so your machine now has a route saying that whole range is local to the Docker bridge. Traffic for the corporate server goes to the bridge instead of the VPN. Fix it by moving Docker's address range (`bip` or `default-address-pools`) to one that doesn't overlap.

**Revise:** [[networking/04-routing|Routing]].

</details>

### BGP and the internet's routes
<!-- q: interview id="695699e7" level="advanced" hot="1" -->

How does routing between organisations on the internet work, and why isn't it shortest-path?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- BGP, a path-vector protocol between autonomous systems (networks run by one organisation).
- Each AS advertises the prefixes it can reach with the full list of ASes on the path, which detects loops without a global map.
- Route choice follows policy before path length, because it's commercial: traffic over a free peering link costs nothing, transit costs money.
- So traffic routinely takes a longer path because it's cheaper.
- Anycast, announcing one prefix from many places, sends clients to the nearest; DNS roots and CDNs use it.

**Follow-up:** BGP is built on trust. What goes wrong because of that?

**Detail worth adding:** Historically any AS could announce any prefix and much of the internet would believe it: BGP hijacking, as when Pakistan Telecom took YouTube offline in 2008, and several crypto thefts since. RPKI origin validation is the partial fix, still rolling out. The conclusion: your traffic's path is a business decision made by strangers, unauthenticated and changing without warning, which is a strong argument for encrypting everything.

**Revise:** [[networking/04-routing|Routing]].

</details>

## What breaks

### NAT
<!-- q: interview id="2eabab83" level="intermediate" hot="2" -->

What is NAT, and what does it break?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A router rewrites the source address and port of outgoing packets to its own public address, keeping a table to reverse it on the way back.
- It exists because IPv4 has about 4.3 billion addresses and there are far more devices.
- It breaks inbound connections, since no table entry exists until the inside host sends first, which is why peer-to-peer needs STUN, hole punching or TURN.
- It breaks the end-to-end principle: a box in the middle rewrites headers.
- NAT isn't a firewall, even though it happens to block unsolicited inbound traffic.

**Follow-up:** A WebSocket or database connection dies after a few idle minutes. How might NAT be the cause?

**Detail worth adding:** NAT table entries time out when idle. Once the entry is gone, the next packet from either side has nowhere to go and the connection silently dies. Fix it with application-level keepalives (or TCP keepalive) sent more often than the shortest timeout on the path.

**Revise:** [[networking/14-nat-firewalls-and-middleboxes|NAT, Firewalls and Middleboxes]].

</details>

### Stars in traceroute
<!-- q: interview id="03655841" level="intermediate" hot="2" -->

A `traceroute` shows `* * *` at hop 7, but hop 12 responds fine. Is hop 7 broken?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- No.
- Stars mean that router didn't send an ICMP Time Exceeded reply, usually because it rate-limits or blocks generating ICMP, a low-priority task for routers.
- If later hops respond, packets are passing through hop 7 fine.
- The same goes for a latency spike at one hop that disappears at later hops: slow ICMP replies, not slow forwarding; only latency that carries on to the destination is real.

**Follow-up:** What else makes traceroute misleading, and what would you use instead?

**Detail worth adding:** It only shows the forward path; replies may come back by a completely different route, so per-hop times can mislead. Use `mtr`, which runs continuously and shows loss per hop over time, and remember that loss at one hop only matters if it persists to the end.

**Revise:** [[networking/16-debugging-networks|Debugging Networks]].

</details>

### MTU black holes
<!-- q: interview id="1a4f8de3" level="intermediate" hot="1" -->

What's MTU, and how can it cause a bug where small requests work but large responses hang?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- MTU is the largest packet a link carries: 1,500 bytes on standard Ethernet.
- Path MTU Discovery sends packets with "don't fragment" set and relies on routers returning ICMP "Packet Too Big" when one is too large.
- If a firewall blocks that ICMP, the sender never learns, and its oversized packets are silently dropped.
- Small packets (the handshake, a `GET`) fit; the first large response vanishes and the connection stalls: a PMTU black hole.
- It's the concrete reason "block all ICMP" is bad advice.

**Follow-up:** Where do you meet this most, and how do you confirm it?

**Detail worth adding:** In tunnels: VPNs, VXLAN and Kubernetes overlay networks add headers that shrink the usable MTU below 1,500, so container networking hits it often. Confirm with `ping -M do -s 1472 <host>` (1,472 bytes of data plus 28 of headers is 1,500) and shrink the size until it passes; that's your real path MTU.

**Revise:** [[networking/14-nat-firewalls-and-middleboxes|NAT, Firewalls and Middleboxes]], [[networking/16-debugging-networks|Debugging Networks]].

</details>

### A 169.254 address
<!-- q: interview id="bd7cdb4b" level="beginner" hot="1" -->

Your laptop shows an address in `169.254.x.x`. What does that tell you?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It's a link-local address the machine gave itself.
- That means DHCP didn't answer.
- So it's an instant diagnosis, not a configuration: check the cable or Wi-Fi association, then the DHCP server.
- With such an address you can only talk to machines on the same link.

**Follow-up:** Which special `169.254` address must every cloud engineer know?

**Detail worth adding:** `169.254.169.254`, the cloud metadata service on AWS, Google Cloud and Azure, which hands instance credentials to anything that asks. It's the target behind most SSRF privilege escalations, which is why IMDSv2 (requiring a session token) exists and should be enforced.

**Revise:** [[networking/03-ip-addressing-and-subnetting|IP Addressing and Subnetting]].

</details>
