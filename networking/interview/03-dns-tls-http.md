---
id: c63959ea-0a10-4e86-8ec7-297a7b4bf325
kind: interview-bank
---

# Networking Interview Questions: DNS, TLS and HTTP

These questions cover the three protocols every web request touches before your code runs. Interviewers check whether you understand DNS caching well enough to avoid an outage, what TLS really guarantees, and why HTTP kept changing, ending with why QUIC hides from the network on purpose.

## DNS

### Recursive and iterative resolution
<!-- q: interview id="0be690a0" level="beginner" hot="2" -->

Explain DNS resolution. What's the difference between recursive and iterative queries?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Your OS's stub resolver asks a recursive resolver (your ISP's, 8.8.8.8 or 1.1.1.1), which asks root, then TLD, then authoritative servers, with caching at every layer.
- Recursive means "go and find the answer, I'll wait": what your machine asks of its resolver.
- Iterative means "tell me what you know and I'll follow up": what the resolver does with each server in the chain.
- Root and TLD servers only answer iteratively, because doing recursion for the whole world would melt them.

**Follow-up:** There are 13 root servers. Does that mean 13 machines?

**Detail worth adding:** No. Thirteen *names* is a limit from fitting the list in a 512-byte UDP response. Behind those names are well over 1,000 machines worldwide, reached by anycast, where many sites announce the same address and your query goes to the nearest.

**Revise:** [[networking/10-dns-in-depth/index|DNS in Depth]].

</details>

### A DNS change that didn't take
<!-- q: interview id="742270ce" level="intermediate" hot="2" -->

You changed a DNS record and some users still reach the old server. Why, and what should you have done?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The TTL: resolvers cache the answer for that long and won't ask again, whatever you do.
- You can't revoke a DNS answer; once it's out, it lasts until it expires.
- Caching happens in several independent layers (browser, OS, resolver), and some enforce their own minimum TTLs.
- What you should have done: lower the TTL to about 60 seconds a day or two *before* the move, so the old long TTL expires everywhere first; then migrate; then raise it again.

**Follow-up:** You just created a new record, and a colleague still gets "not found" while it works for you. Why?

**Detail worth adding:** Negative caching. Their resolver looked the name up before it existed and cached the `NXDOMAIN` answer for the time set in the zone's SOA record. It will keep saying "doesn't exist" until that runs out, which is the "works for me, not for my colleague" case right after setup.

**Revise:** [[networking/10-dns-in-depth/index|DNS in Depth]].

</details>

### Why DNS causes outages
<!-- q: interview id="51eacc38" level="intermediate" hot="1" -->

Why does DNS cause so many outages?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Everything depends on it, it's cached invisibly, and it's rarely monitored.
- It's the first step in every request path, so a slow resolver taxes every connection.
- DNS load balancing is coarse: answers are cached everywhere, so failover takes a full TTL; real load balancing happens at layer 4 or 7, with DNS pointing at the balancer.
- It's often a third-party single point of failure: the 2016 attack on Dyn took down Twitter, GitHub, Netflix and Reddit, none of which were attacked themselves.

**Follow-up:** Pods in Kubernetes see intermittent 5-second delays on outbound calls. How could DNS be involved?

**Detail worth adding:** The default `ndots:5` means a name with fewer than five dots, like `api.example.com`, is first tried against every cluster search domain, several failed lookups before the real one. Combined with an old conntrack race that dropped UDP packets, some lookups waited out a 5-second timeout. Fixes: `ndots:2`, fully qualified names with a trailing dot, or NodeLocal DNSCache.

**Revise:** [[networking/10-dns-in-depth/index|DNS in Depth]].

</details>

### DNSSEC and DNS over HTTPS
<!-- q: interview id="a4d6b142" level="intermediate" hot="2" -->

DNSSEC and DNS over HTTPS: what does each actually give you?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- They solve different problems, and mixing them up is the common mistake.
- DNSSEC gives authenticity and integrity: records are signed with a chain of trust from the root, so you can verify an answer is genuine.
- DNSSEC encrypts nothing; anyone can still read your queries.
- DoH and DoT give confidentiality: queries are encrypted so the network can't read or change them, but they don't prove the answer is genuine, so a lying resolver still lies, privately.
- You want both.

**Follow-up:** Why haven't both been adopted everywhere?

**Detail worth adding:** DNSSEC is operationally unforgiving: a botched key rollover removes your domain from the internet for everyone who validates. DoH is contentious for a non-technical reason: it concentrates resolution on a few large providers and bypasses the network-level filtering that companies and parental controls relied on.

**Revise:** [[networking/10-dns-in-depth/index|DNS in Depth]].

</details>

## TLS

### What TLS solves
<!-- q: interview id="7bc32b44" level="intermediate" hot="2" -->

What problems does TLS solve, and in what order of importance?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Confidentiality, through symmetric encryption.
- Integrity, through authenticated encryption (AEAD).
- Authentication, through X.509 certificates and a chain of trust to a certificate authority.
- Authentication matters most: if you're talking to an impostor, encryption is worthless, because you've encrypted your secret *to the attacker*.
- Most real TLS failures are authentication failures (expired certificates, rogue CAs, verification turned off, downgrades), not broken ciphers.

**Follow-up:** What does the padlock in the browser actually tell you, and what doesn't TLS protect?

**Detail worth adding:** Only that the connection is encrypted and authenticated *to the domain you named*, not that the site is trustworthy; phishing sites have valid certificates, which are free. TLS doesn't hide metadata (sizes, timing, destination IPs), doesn't protect anything after it ends at your load balancer (that's what mutual TLS inside the network is for), and doesn't protect the endpoints themselves.

**Revise:** [[networking/12-tls-and-transport-security/index|TLS and Transport Security]].

</details>

### Forward secrecy
<!-- q: interview id="42ebf255" level="advanced" hot="2" -->

What is forward secrecy, and why did TLS 1.3 make it mandatory?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- With old RSA key transport, the client encrypted the session secret with the server's public key.
- If that private key is ever stolen, every past session someone recorded can be decrypted: "harvest now, decrypt later", a real and funded strategy.
- With ephemeral Diffie-Hellman (ECDHE), both sides make throwaway key pairs per connection and derive a shared secret that never crosses the wire and can't be rebuilt from a recording.
- The server's long-term key only *signs* the exchange to prove who it is.
- So stealing that key tomorrow reveals nothing about traffic recorded today; TLS 1.3 removed every key exchange without this property.

**Follow-up:** What else did TLS 1.3 change, and what's the lesson in it?

**Detail worth adding:** One round trip instead of two, an encrypted handshake including the certificate, 0-RTT resumption, and mass deletion: RSA key transport, static DH, RC4, 3DES, MD5 and SHA-1, CBC modes, compression and renegotiation are gone. Nearly every TLS attack of the previous decade (BEAST, CRIME, POODLE, FREAK, Logjam) came from optional legacy support and downgrades, so removing choices was the security fix. One caveat: 0-RTT data can be replayed, so allow it only for idempotent requests.

**Revise:** [[networking/12-tls-and-transport-security/index|TLS and Transport Security]].

</details>

## HTTP

### What HTTP/2 fixed and couldn't fix
<!-- q: interview id="22ac3a55" level="intermediate" hot="2" -->

What did HTTP/2 fix, and what couldn't it fix?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Fixed: head-of-line blocking at the HTTP layer, through binary framing and real multiplexing of many streams over one connection.
- Fixed: repeated headers, through HPACK compression, a big win on cookie-heavy sites.
- Couldn't fix: head-of-line blocking at the TCP layer; all streams share one TCP connection, so one lost packet stalls every stream.
- Server push was removed from Chrome in 2022 because it mostly pushed things clients already had; `103 Early Hints` is the idea that survived.

**Follow-up:** Which HTTP/1.1-era performance tricks are now harmful?

**Detail worth adding:** Domain sharding (it defeats multiplexing and multiplies DNS, TCP and TLS setup), concatenating files and image sprites (they ruin cache granularity), and inlining assets (it defeats caching completely). Auditing an old codebase for these is real, cheap performance work.

**Revise:** [[networking/11-http-evolution/index|HTTP Evolution]].

</details>

### QUIC on UDP
<!-- q: interview id="6a3b8dbf" level="advanced" hot="2" -->

Why is QUIC built on UDP instead of as a new protocol, and what does it give you?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Real stream multiplexing: each stream has its own ordering, so a loss blocks only its own stream.
- A merged transport and crypto handshake: 1 round trip for a new connection, 0 for a resumed one, against 2 or more for TCP plus TLS.
- Connection migration: connections are named by a connection ID, not addresses and ports, so moving from Wi-Fi to mobile data doesn't drop them.
- On UDP because you can't deploy a new IP protocol on today's internet; boxes in the middle drop what they don't recognise (TCP Fast Open, standardised in 2014, still isn't reliably usable).
- In user space, so it ships with a browser release instead of waiting a decade for kernels and middleboxes.

**Follow-up:** Why does QUIC encrypt almost all of its own header?

**Detail worth adding:** Not only for privacy: so middleboxes *can't* read it and therefore can't start depending on it. Any part of a protocol others can observe becomes impossible to change (Hyrum's law), which is what froze TCP. The costs: more CPU, some networks throttle UDP so you need a TCP fallback, and your usual tcpdump tooling can't see inside, so you debug with qlog.

**Revise:** [[networking/13-quic-and-modern-transport|QUIC and Modern Transport]].

</details>

### Methods that are safe to retry
<!-- q: interview id="97a1051a" level="intermediate" hot="1" -->

Which HTTP methods can be retried automatically, and why does that matter?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Safe (no side effects): `GET` and `HEAD`.
- Idempotent (repeating is harmless): `GET`, `HEAD`, `PUT` and `DELETE`.
- Neither: `POST` and `PATCH`.
- This decides what clients, proxies and load balancers may retry by themselves.
- A `POST` retried after a timeout can charge a customer twice, because the failure may have come *after* the server did the work.

**Follow-up:** How do payment APIs make `POST` safe to retry?

**Detail worth adding:** With an idempotency key: the client sends a unique key with the request, and the server stores key → result and returns the stored result for a repeat. It's the same ambiguity as in distributed systems (a lost request looks like a lost reply), which is why exactly-once delivery is impossible and receivers must be idempotent.

**Revise:** [[networking/11-http-evolution/index|HTTP Evolution]], [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]].

</details>
