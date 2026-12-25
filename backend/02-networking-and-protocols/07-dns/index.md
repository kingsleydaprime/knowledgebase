---
id: 5aa75af5-e804-4a4d-97bf-b17aed2b16cd
---

# DNS for Backend Engineers

**DNS turns a name like `api.mamaput.example` into a server's IP address, and every answer has a time-to-live saying how long it may be remembered.**

## Before you start
<!-- bite: f519efa1-0e26-41e5-bb8d-c8297125f959 -->

You should have finished [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]]. You need `dig` (on Debian or Ubuntu it's in `dnsutils`, on Fedora `bind-utils`; it's already on macOS) or `nslookup`, which comes with Windows.

After this lesson you will be able to:

1. Follow a lookup from your laptop through the resolver to the name server that knows the answer.
2. Pick the right record type: A, AAAA, CNAME, TXT, MX.
3. Plan a server move with TTLs so users aren't stranded on the old server.
4. Spot the DNS problems that look like backend bugs.

## What DNS is
<!-- bite: de30862e-8886-4f17-bf22-473d8f848612 -->

Every connection in TCP/IP 1 started with an IP address. Users never type one. They type `mamaput.example`, and something has to turn the name into a number before the SYN can go out. That something is **DNS (Domain Name System)**.

For a backend engineer, DNS shows up in three places: pointing your domain at your servers, proving you own a domain (to Let's Encrypt, to an email provider), and finding other services by name inside your own system. It's also behind a surprising share of outages, because a wrong answer gets *remembered* by resolvers all over the world.

## Where we stopped
<!-- bite: c254975f-4243-48c3-bacd-bef9b6cd18e9 -->

`wire/https-server.ts` serves `https://localhost:8443`. `localhost` is special: it's in your computer's own hosts file and always means `127.0.0.1`. A real domain is looked up in DNS.

## Think of it like this
<!-- bite: ea0b1994-1884-48f1-b170-90d7f61c19ea -->

You want to call your uncle but you only know his name. You ask your mum. She doesn't know either, so she asks grandma, who says "ask Aunty Bisi, she has the family list". Aunty Bisi gives the number. Mum writes it on the fridge so she doesn't have to ask again, and tells you.

Your mum is the resolver. Grandma and Aunty Bisi are the name servers, each knowing who to ask next. The fridge note is the cache, and the TTL is how long mum keeps the note before asking again.

**Where the picture stops working.** If your uncle changes his number, the fridge note is wrong until it's thrown away, and there are millions of fridges. You can't reach in and wipe them. You can only decide, *in advance*, how long they're allowed to keep the note.

## Terms used in DNS
<!-- bite: 8bfe55af-ae08-48b8-9abe-6f8a3e2ab703 -->

1. **DNS (Domain Name System)**: This is the worldwide system that maps names to addresses and other information.
2. **Record**: This is one answer stored in DNS: a name, a type, a value and a TTL.
3. **A record**: This is a name pointing to an IPv4 address, like `api.mamaput.example → 203.0.113.10`. An **AAAA record** is the same for IPv6.
4. **CNAME record**: This is a name pointing to *another name*, like `www.mamaput.example → mamaput.netlify.app`. The lookup continues with the new name.
5. **TXT record**: This is a piece of text attached to a name, used to prove you own a domain and for email rules (SPF, DKIM).

## More terms used in DNS
<!-- bite: 64b60e15-9759-4d45-aa1b-88d58ba71074 -->

And four more, about mail and the servers that answer:

6. **MX record**: This is the mail server for a domain. Without it, nobody can email `hello@mamaput.example`.
7. **Recursive resolver**: This is the server that does the asking for you: your ISP's, or a public one like `1.1.1.1` or `8.8.8.8`.
8. **Authoritative name server**: This is the server that holds a domain's records for real, usually at your DNS provider (Cloudflare, Route 53).
9. **TTL (time to live)**: This is how many seconds an answer may be cached before it must be asked again.

## Following one lookup
<!-- bite: fcb96da5-d869-4ce0-89c6-e6d653d5bf41 -->

Here's what happens the first time anyone asks for `api.mamaput.example`:

![Resolving api.mamaput.example: the laptop asks its resolver, which asks the root servers, then the .example servers, then the mamaput.example name server, and caches the answer for 300 seconds](../../images/bn-dns-resolution.svg)

## The lookup, step by step
<!-- bite: d6e919cd-6bf7-41f5-9010-350964904753 -->

Here is each step of the picture in words:

1. Your laptop asks its resolver.
2. The resolver asks a **root** server, which says "I don't know, but here are the `.example` servers."
3. A `.example` server says "ask `mamaput.example`'s name server."
4. That authoritative server answers: `A 203.0.113.10, TTL 300`.
5. The resolver hands it back and **caches** it for 300 seconds. Anyone else using that resolver gets the cached answer instantly.

(Names that end in `.example` are reserved for books and lessons, so `mamaput.example` doesn't really exist. A real one ends in `.com` or `.ng`, and works the same way.)

Usually most of these steps are already cached, so a lookup takes a few milliseconds. A cold lookup can take 100 ms or more, which is why the first request to a new host is slower.

## Step 1: look it up yourself
<!-- bite: c59f8487-287b-4cd7-b8fd-17aeaffd80d7 -->

```bash
dig github.com
dig github.com +short
dig www.github.com
dig github.com TXT +short
dig github.com MX +short
dig @1.1.1.1 github.com +short
```

For each, note the type and the TTL (the number before `IN` in the `ANSWER SECTION`). Run `dig github.com` twice and watch the TTL count down: that's the cache in your resolver. `@1.1.1.1` asks Cloudflare's resolver instead of yours. If two resolvers give different answers, one has a stale cache.

On Windows, `nslookup github.com` and `nslookup -type=TXT github.com` do the same job.

## Step 2: plan a server move
<!-- bite: a2c2db2e-3392-4578-b022-edf6c560267c -->

You're moving `api.mamaput.example` from an old server to a new one, and its A record has a TTL of 3600 seconds. You change the record at 12:00. A resolver that cached the old answer at 11:59 will keep sending users to the old server until 12:59.

![Moving servers: with a TTL of 3600 seconds some users still reach the old server for up to 60 minutes; with 300 seconds, up to 5](../../images/bn-dns-ttl.svg)

## Step 2: the safe way to move
<!-- bite: 013aa4cf-44fd-4ccd-b395-d22fbaa8525a -->

The worst case is one full TTL, so the safe move goes like this:

1. **A day before**, lower the TTL to 300 (wait at least one old TTL for that change to spread).
2. **Move**: change the A record. Within 5 minutes, nearly everyone is on the new server.
3. **Keep the old server running** until its traffic stops, then switch it off.
4. **Raise the TTL back** once you're happy, so lookups are cached longer again.

Write this plan for your own domain (or an imaginary one): the times, the TTL values and when you'd switch the old server off.

**Done when** you've recorded the type and TTL of five `dig` answers, and written a move plan with a worst-case stale time you can justify from the TTL.

## DNS problems that look like backend bugs
<!-- bite: 96a06bc1-d8ec-4176-b6e4-7916d669bdc2 -->

1. **"It works for me but not for them."** Different resolvers, different cached answers. Ask several: `dig @1.1.1.1`, `dig @8.8.8.8`.
2. **Long-running processes keep old addresses.** Some HTTP clients and database drivers look a name up once, at start-up, and never again. After a database fails over to a new IP, the app keeps calling the dead one until it restarts. Check your client's DNS caching settings.
3. **Lookups that block.** In Node, `dns.lookup` (what `fetch` and `net.connect` use) runs on a small thread pool shared with file reads. Thousands of slow lookups can stall unrelated work. Cache or reuse connections.
4. **A CNAME at the bare domain.** You can't put a CNAME on `mamaput.example` itself, only on `www.mamaput.example`. DNS providers offer `ALIAS` records or "CNAME flattening" for this.
5. **Inside your own system**, names are how services find each other: in Kubernetes, `orders.default.svc.cluster.local` is a DNS name. That's service discovery, in System Design.

## Check your understanding
<!-- bite: 44f3b871-5714-4cd6-96d3-4c8b72f6a8f2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2afae0c9" -->
   You want `www.mamaput.example` to point at your hosting provider's name `mamaput.vercel.app`. Which record type?

   - [ ] A
   - [ ] MX
   - [x] CNAME
   - [ ] TXT

   <details><summary>Answer</summary>

   CNAME: it points a name at another name. A points at an IP address.

   </details>

2. <!-- q: exact id="45b1895b" answer="120" accept="120 minutes|2 hours|120 min" -->
   A record has a TTL of 7200 seconds. You change it at 09:00. In the worst case, for how many minutes can some users still reach the old address?

   <details><summary>Answer</summary>

   120 minutes. A resolver that cached the old answer just before 09:00 can keep it for one full TTL, 7200 s = 120 min.

   </details>

3. <!-- q: gap id="c04763e5" answers="resolver|recursive resolver;authoritative" -->
   Your laptop asks a recursive ___, which asks name servers in turn until it reaches the ___ name server that holds the domain's records.

   <details><summary>Answer</summary>

   Resolver, then authoritative.

   </details>

4. <!-- q: mcq id="70cb4728" -->
   Your database failed over to a new IP address and its DNS record was updated. New app servers connect fine, but old ones keep timing out until restarted. What's the likely cause?

   - [ ] the TTL is too short
   - [x] the old processes looked the name up once at start-up and kept the old address
   - [ ] the database's certificate expired
   - [ ] the MX record is missing

   <details><summary>Answer</summary>

   The client cached the address forever. Restarting forces a new lookup; the lasting fix is a client that respects TTLs or reconnects by name.

   </details>

5. <!-- q: open id="a31c22c4" -->
   Why do you lower a record's TTL a day before moving a server, instead of at the moment you move it?

   <details><summary>Answer</summary>

   Resolvers still hold the old answer with the old, long TTL. Lowering the TTL at the moment of the move doesn't reach them until their cached copy expires. Lowering it a day earlier (at least one old TTL earlier) means that by move time every cache holds the short TTL, so the change spreads in minutes.

   </details>

## Before moving on
<!-- bite: 43dadc0c-3f19-486f-889b-b9dd9d4cfa78 -->

You can now get bytes to the right server, by name, privately, in the right order. What you put in those bytes is the next question. In [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]] the same Mama Put menu is asked for three ways, and you'll count the bytes each one sends.

## Related
<!-- bite: b1df228b-d256-4f57-8f33-2dcc6c324950 -->

- [[networking/10-dns-in-depth/index|Networking: DNS in Depth]]: record types, DNSSEC, and how resolvers really work.
- [[networking/16-debugging-networks|Networking: Debugging Networks]]: `dig`, `curl` and `tcpdump`, layer by layer.

## About this lesson
<!-- bite: afd40171-b5dd-4b1d-8498-b0006ef7bcfe -->

- **Level:** beginner to intermediate. One lesson on DNS, in backend section 02.
- **Checked:** the 60- and 5-minute worst cases come from TTLs of 3600 s and 300 s, asserted by `scripts/diagrams/backend_networking.py`. `203.0.113.10` is from a block reserved for documentation, so it's never a real server. Some resolvers cap or stretch TTLs, so treat "one TTL" as the usual worst case, not a guarantee.
