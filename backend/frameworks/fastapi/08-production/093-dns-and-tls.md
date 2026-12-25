---
id: 18329dec-9df6-4cb9-8672-ffd08b487a38
---

# DNS and TLS: A Name and a Padlock

**DNS is the internet's phone book: names (`api.mamaput.example`) mapped to addresses, in records that resolvers cache for a TTL.**

## Before you start
<!-- bite: 32096283-34d3-4be5-a7ec-42eb467322c2 -->

You should have the gateway from [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]] (the thing Caddy will front), and the server/Compose shape from [[backend/frameworks/fastapi/08-production/087-production-config-and-docker-3|Production Config and Docker 3]].

After this lesson you will be able to:

1. Write the DNS records for the API (A/AAAA/CAA) and for email (SPF/DKIM/DMARC).
2. Move servers safely by lowering TTL *before* the move.
3. Get and renew a Let's Encrypt certificate automatically via Caddy's ACME HTTP-01, with a staging CA while setting up and an expiry alert.

## What DNS and TLS are
<!-- bite: 6bd0a36b-9f83-4936-833a-239ade87cb9b -->

Mama Put runs on a server nobody can type. So how does `api.mamaput.example` find it, how does the padlock appear and renew itself, and how do the emails notifications sends get believed? **TLS is the encryption and identity layer for HTTPS: a certificate, signed by an authority browsers trust, proves "this server really is that name", and encrypts everything after.** ACME is the protocol by which a server proves control of a name and receives such a certificate automatically.

This is a standalone lesson between the CI lessons (it sits here on purpose: deployment needs the name and padlock before the server lesson uses them).

## Where we stopped
<!-- bite: 5f278d8c-92a7-4ef1-81c2-9aafaa0db410 -->

Production Config and Docker 3 left the gateway published on `127.0.0.1:8080` — reachable only from the server itself. Phones need a name they can type and a padlock they trust, notifications' emails need to not land in spam, and neither happens by accident.

## Think of it like this
<!-- bite: 8f16b9a1-e025-4eb8-a592-b26abbbcb23b -->

DNS is the painted sign on Mama's gate plus the keke driver's memory of where shops are: locals remember for a while (that's the TTL), strangers ask fresh. TLS is the tamper seal on the sealed bag *and* the driver's licence in one: the seal proves nobody opened it en route, the licence proves the driver works for the shop whose name is on the bag.

**Where the picture stops working.** A painted sign doesn't expire. Certificates do — 90 days — which is fine precisely because renewal is automated: Caddy re-proves control of the name long before expiry, every time, without a human remembering.

## Terms used in this lesson
<!-- bite: 8d722a10-143d-4921-a87a-4fee487dcbb1 -->

1. **TTL (time to live)**: This is how long resolvers may cache a DNS answer before asking again. Lower it *before* a move, raise it after.
2. **ACME**: This is the protocol (Let's Encrypt's) by which a server proves it controls a name — HTTP-01 serves a token over port 80 — and receives a certificate.
3. **CAA record**: This is a DNS record listing which certificate authorities may issue for your domain.
4. **SPF / DKIM / DMARC**: These are the three email-trust records: who may send as you, how messages are signed, and what receivers should do when checks fail.
5. **Staging CA**: This is Let's Encrypt's test authority: untrusted by browsers, generous with limits, for rehearsing issuance.

## Step 1: the records
<!-- bite: 19197948-b56a-4b01-ba9f-9b0d4ca945c4 -->

(`mamaput.example` is a name reserved for examples; use your own domain wherever it appears.)

Register the domain with a registrar (a `.ng` name through a NiRA-accredited registrar works the same way), and either use its DNS service or move the DNS to a provider like Cloudflare. If you use Cloudflare, leave the record **DNS only** (grey cloud). Its proxy (orange cloud) would end TLS at Cloudflare and put another hop in front of Caddy, which changes our `TRUST_PROXY_HOPS` count from Production Config 1 (gateway 1, API 2 — a third hop nobody configured).

The web records:

1. **A** `api` → the server's IPv4 address. **AAAA** `api` → its IPv6 address, if it has one. Many Nigerian mobile networks give phones IPv6 now; with an AAAA record they reach you directly. (And if the AAAA points somewhere the server doesn't answer, certificate validation can fail — only publish addresses that actually serve.)
2. **CAA** `@` → `0 issue "letsencrypt.org"`. Only Let's Encrypt may issue certificates for your domain. If someone tricks another authority into it, that authority must refuse.

TTL: leave the default (often 3,600 seconds, an hour) for records that rarely change.

Check from your own terminal, then from a public resolver, which shows what the rest of the internet sees:

```bash
dig +short api.mamaput.example A
dig +short api.mamaput.example AAAA @1.1.1.1
dig +short mamaput.example CAA
dig +trace api.mamaput.example        # every step, from the root servers down to yours
```

## Step 2: moving to a new server — TTL down first
<!-- bite: b8c35f1c-160b-4cf5-9b82-c6f81bf0b430 -->

One day Mama Put moves to a bigger server. All DNS TTLs are 3,600 (1 hour) today, and a move is planned for 10:00 tomorrow. Lower the TTL **before** the move:

![Moving api to a new server: lower the TTL from 3,600 s to 300 s a day before, so every resolver's copy of the long TTL has expired by the move; change the address; for at most 300 s some phones still use the old server, which keeps serving until its log goes quiet; then TTL back to 3,600](../../../images/fa-ttl-move.svg)

1. **A day before** (by 10:00 today for a 10:00 move, if the TTL were 7,200: 10:00 − 7,200 s = 08:00 — the diagram's quiz arithmetic), set the TTL to 300. Anyone holding the old answer, with its long TTL, will have asked again within the hour.
2. **On the day**, change the address. For at most 300 seconds, some phones still reach the old server.
3. **Keep the old server running**, serving as normal, until its access log goes quiet, then turn it off and set the TTL back to 3,600.

Both servers talk to the same database during the switch, which is fine: they're just two more copies (Scaling Out 1's roll, across machines).

## Step 3: email people believe
<!-- bite: 59d05265-1dbc-4a48-82d3-e606908bdb33 -->

Notifications sends receipts and reset links by email (Splitting Out 4 and Breaking It 1). Gmail, Yahoo and Outlook check every message against three records, and since 2024 the big ones refuse or spam-folder bulk mail without them:

1. **SPF** (a TXT record at `@`): `v=spf1 include:<your email provider> -all`. The provider's servers may send as `@mamaput.example`; nothing else may.
2. **DKIM** (a TXT record at `<selector>._domainkey`, given to you by the provider): a public key. The provider signs each message with the private key; mail servers check the signature, so they know the message wasn't changed or forged.
3. **DMARC** (a TXT record at `_dmarc`): what to do when SPF and DKIM fail, and where to send reports. Start with `v=DMARC1; p=none; rua=mailto:dmarc@mamaput.example`, read the reports for two weeks to be sure nothing real fails, then move to `p=quarantine`.

The scenario from Breaking It 2 ("check signup, payment and reset emails") now has a manual twin: send a receipt to a Gmail address and open **Show original**. It should say `SPF: PASS`, `DKIM: PASS`, `DMARC: PASS` — on this subject's stack the messages come from notifications' channels (Splitting Out 4), so the records are notifications' to own.

## Step 4: how Caddy gets a certificate
<!-- bite: f8bc0500-9705-403c-b4fd-1dbe6e3bde3a -->

When Caddy starts with a site called `api.mamaput.example`, it asks Let's Encrypt for a certificate using ACME's **HTTP-01** challenge:

1. Let's Encrypt gives Caddy a random token.
2. Caddy serves it at `http://api.mamaput.example/.well-known/acme-challenge/<token>`.
3. Let's Encrypt looks up the name in DNS, connects to that address **on port 80**, and checks the token.
4. It signs a certificate for 90 days. Caddy keeps it, and the private key, in its `caddy_data` volume.

So three things must be true before it works: the A (and AAAA) record points at this server, port 80 is open in the firewall, and the CAA record allows Let's Encrypt. If the AAAA record points at an IPv6 address the server doesn't really answer on, validation can fail even though IPv4 is fine.

Let's Encrypt limits how many certificates you can get (for example, a handful of identical ones a week). While you're setting up and restarting a lot, point Caddy at its **staging** service, whose certificates phones don't trust but whose limits are generous, and remove that line once everything works:

```text
{
    email ops@mamaput.example
    # acme_ca https://acme-staging-v02.api.letsencrypt.org/directory
}
```

The `email` is where Let's Encrypt writes if something is wrong with your certificates.

## Step 5: renewal — a third of the life left
<!-- bite: 35414774-e1fd-4e2e-be5b-803c90ed13ff -->

![Caddy's certificate for api.mamaput.example: issued 14 December 2026, valid 90 days to 14 March 2027; Caddy renews when a third of its life is left, on 12 February (90 - 30 = 60 days in, 30 days of retries left), so a failed renewal has 30 days before anything expires](../../../images/fa-ttl-move.svg)

Renewing with a third of the life left means a renewal that fails (port 80 blocked by a new firewall rule, a DNS mistake) has **30 days** of retries before customers see an error. Let's Encrypt is shortening certificate lifetimes over the next few years; with Caddy, nothing changes on your side.

Thirty days of warning is only useful if someone hears it. A blackbox check in Prometheus watches the certificate from outside (`probe_ssl_earliest_cert_expiry`), and an alert fires when fewer than 14 days are left: by then, renewal has been failing for two weeks.

## Step 6: the Caddyfile
<!-- bite: 5afb1df5-2bd0-4a83-b19a-2f63dd9e2369 -->

`ops/Caddyfile`, which CI and Deployment 2 deploys:

```text
{
    email ops@mamaput.example
}

api.mamaput.example {
    reverse_proxy gateway:8080 gateway-2:8080 {
        lb_policy least_conn
        health_uri /readyz
        health_interval 2s
        lb_try_duration 2s
    }
    encode zstd gzip
}
```

1. **Two gateway copies**, chosen by fewest connections and checked every 2 seconds against the gateway's `/readyz`, the same ideas as the gateway's own choice of API copy (Scaling Out 1). Note the probe path is this stack's `/readyz` (Production Config 1), not a framework default.
2. **`lb_try_duration 2s`**: if Caddy can't connect to one gateway, it tries the other for up to 2 seconds. A request that has already reached a gateway is never sent twice.
3. **HTTP to HTTPS** happens by itself: Caddy answers port 80 with a redirect, except for ACME's challenge path.
4. **HSTS** is already there: the gateway's security headers (batch 10) send `Strict-Transport-Security` on every answer, and phones now act on it, refusing plain HTTP for this name for a year. Hop count consequence, stated once: with Caddy in front, `TRUST_PROXY_HOPS` is 1 for the gateway and 2 for the API — the value Production Config 1's settings model carries per environment.

Inside the server, Caddy reaches the gateways over plain HTTP on Docker's own network, which never leaves the machine. Traffic between machines is another matter; it comes back with Kubernetes.

## Step 7: checking the padlock
<!-- bite: 06b552c3-fa49-41e2-b82d-8d20b75255aa -->

```bash
curl -sSI https://api.mamaput.example/v2/menu | head -5          # 200, and the HSTS header
curl -sSI http://api.mamaput.example/v2/menu | head -3           # 308 to https
echo | openssl s_client -connect api.mamaput.example:443 -servername api.mamaput.example 2>/dev/null \
  | openssl x509 -noout -issuer -dates -ext subjectAltName
```

The last one shows who signed the certificate (Let's Encrypt), when it expires, and the names it covers. Caddy only offers TLS 1.2 and 1.3, so old, broken versions are refused. For a fuller report, run the name through an online TLS test such as Qualys SSL Labs.

## The Python in this lesson
<!-- bite: 7973859b-e6a1-453e-84df-55e3717b31c9 -->

No new Python runs in production here — the work is DNS records and one Caddyfile — and that absence is itself the lesson: TLS termination lives in the proxy, so the apps stay plain HTTP internally with hop-counted forwarded headers. Two honest touchpoints with this codebase:

1. **`TRUST_PROXY_HOPS` in `Settings`**: the value from Production Config 1 that Security 2's client-IP logic consumes; Caddy's arrival is what moves it 0 → 1 (gateway) / 2 (API), per environment.
2. **Health paths Caddy probes**: `/readyz` is this stack's readiness route from Production Config 1 — the same endpoint Compose healthchecks and Kubernetes probes use, one definition of ready everywhere.

## Your project so far
<!-- bite: dea4c918-5397-4828-b5b8-5239c0040bec -->

```text
mama-put/
└── ops/
    ├── Caddyfile          ← NEW: site block, two gateways, least_conn, /readyz every 2 s
    └── prometheus.yml     ← gains the blackbox cert-expiry probe (alert < 14 days)
    (DNS at the registrar/Cloudflare: A/AAAA api, CAA, SPF/DKIM/DMARC; grey-cloud DNS-only)
```

Only the new files are shown. The Caddy service itself arrives in CI and Deployment 2's Compose override.

## Common mistakes
<!-- bite: 5d420b2f-2aa8-4fc4-910b-811c5255994f -->

1. **Moving servers at TTL 3,600.** An hour of split traffic to two servers with different data. Lower to 300 a day before; keep the old server up until its log quiets.
2. **Orange-cloud proxying.** Cloudflare would terminate TLS and add a hop nobody counted. DNS-only (grey cloud); Caddy owns TLS.
3. **AAAA pointing nowhere.** Validation and real clients fail on the address the server doesn't answer. Only publish serving addresses.
4. **Burning Let's Encrypt rate limits in dev.** Staging CA while setting up; real CA once it works.
5. **Email without SPF/DKIM/DMARC.** Receipts and resets land in spam or get refused. Three records, verified with "Show original".
6. **No expiry alert.** Renewal usually just works — until a firewall change silently breaks HTTP-01 for two weeks. Probe from outside, alert under 14 days.

## Check your understanding
<!-- bite: 2c8f4aa3-f043-4114-b316-b0c4e2bd51d1 -->

Try each one before you open the answer.

1. <!-- q: exact id="4fce9cdd" answer="3600" -->
   A move is planned and current TTL is 3,600 s. How many seconds before the move is the *outermost* safe moment to lower TTL to 300 (so every cached copy has expired)?

   <details><summary>Answer</summary>

   3,600 seconds (one hour) before — by the move, every resolver holding the long TTL has re-asked. The lesson's habit is a day early for margin; at most 300 s of stale pointing remains after the flip.

   </details>

2. <!-- q: exact id="99bfb0a5" answer="2027-02-12" -->
   Certificate issued 14 Dec 2026, 90-day life, Caddy renews with 30 days left. On what date does renewal begin? (Expiry 14 Mar 2027.)

   <details><summary>Answer</summary>

   12 February 2027 (14 Mar − 30 days; equivalently 60 days after issue, the two-thirds mark). A failed renewal then has 30 days of retries before expiry.

   </details>

3. <!-- q: open id="62607b62" -->
   Why DNS-only (grey cloud) instead of Cloudflare's proxy for api.mamaput.example?

   <details><summary>Answer</summary>

   The proxy would terminate TLS at Cloudflare and insert an uncounted hop in front of Caddy, breaking the `TRUST_PROXY_HOPS` arithmetic (gateway 1, API 2) that client-IP rate limiting depends on. Grey-cloud keeps DNS as pure name→address, with Caddy owning TLS.

   </details>

4. <!-- q: mcq id="212431d4" -->
   A receipt shows `SPF: PASS` but `DMARC: FAIL`. What is most likely missing?

   - [x] DKIM alignment/signing — SPF passes on the envelope sender, but the domain-aligned signature DMARC needs isn't there
   - [ ] The A record
   - [ ] The CAA record
   - [ ] HTTPS on the API

   <details><summary>Answer</summary>

   DKIM. SPF authenticates the connecting server for the envelope-from; DMARC requires alignment with the visible From domain. Provider signing (DKIM) with the `<selector>._domainkey` record is what supplies it.

   </details>

5. <!-- q: gap id="c5033569" answers="trace|ttl" -->
   Certificate success depends on port 80 being reachable for HTTP-01 validation *and* on the DNS record's ___ being low enough before a move that stale answers clear quickly.

   <details><summary>Answer</summary>

   Its **TTL**. (And the second half of the same discipline: publishing only A/AAAA addresses the server actually answers on.)

   </details>

## Practice
<!-- bite: ac2a1d27-3b2f-42bc-adbc-4527f44ccb4e -->

1. Register the domain, publish A/AAAA/CAA + SPF/DKIM/DMARC (starting DMARC at `p=none`), and verify with `dig` from a public resolver.
2. Point Caddy at staging first, confirm issuance end-to-end, then flip to production CA; send a receipt to a Gmail address and read "Show original".
3. Rehearse the move: lower TTL to 300, flip A to a scratch address, watch stale resolvers clear within 300 s, restore TTL.

**Done when** `dig` from a public resolver shows the records; the padlock checks pass (200 + HSTS on https, 308 on http, issuer/dates via `openssl`); all three mail checks PASS; renewal is observed scheduled with 30 days left; and the expiry alert (forced by a locally-shortened probe target in staging) fires under 14 days.

## Before moving on
<!-- bite: e78f0f2b-5cc2-435a-ac37-1d6da852c88a -->

`api.mamaput.example` now resolves, encrypts, renews itself, and sends believed email — with moves planned by TTL arithmetic instead of hope.

Next: the server that name points at, assembled by the pipeline: production Compose with two gateways behind Caddy, and a deploy script that checks itself and rolls back when it shouldn't have shipped.

**Next:** [[backend/frameworks/fastapi/08-production/094-ci-and-deployment-2|CI and Deployment 2: A Server and a Deploy]]. Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back.

## Related
<!-- bite: f370fa46-1421-4b85-acaa-fbb5e391ee9d -->

- [[backend/frameworks/fastapi/08-production/092-ci-and-deployment-1|Previous: CI and Deployment 1]]
- [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]] — the service Caddy fronts, hop counts and all
- [[devops/minio-guide|MinIO]] — unrelated here, but the object store the move-to-two-servers story needs next

## About this lesson
<!-- bite: 11489ea5-cc29-4bfd-ae47-ff018042685c -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/093-dns-and-tls|DNS and TLS]] in FastAPI/gateway idiom, and not run. Adaptations pinned: DNS records (A/AAAA/CAA + SPF/DKIM/DMARC) published grey-cloud/DNS-only so `TRUST_PROXY_HOPS` stays honest (gateway 1, API 2 behind Caddy — the Production Config 1 setting, extended here); server move by TTL pre-lowering (3,600→300 a day ahead, ≤300 s stale tail, old server serving until quiet — dates asserted in-diagram from the shared model); Caddy ACME HTTP-01 with staging-CA rehearsal, 90-day certificates renewing at 30 days left (14 Dec 2026 → renew 12 Feb 2027 → expire 14 Mar 2027, asserted), blackbox expiry alert under 14 days; Caddyfile health-probes this stack's `/readyz` every 2 s across two gateways with `least_conn` (Scaling Out 1's ideas at the edge). Live-check risks: registrar/Cloudflare record semantics, Let's Encrypt rate limits and staging endpoints, IPv6 reachability of the chosen host, and Caddyfile directive spelling across versions.
- **Level:** Advanced. Lesson 93 on DNS and TLS, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers A/AAAA/CAA and SPF/DKIM/DMARC records, TTL-down-before-move arithmetic, Caddy ACME HTTP-01 issuance and renewal at a third of certificate life left, the two-gateway Caddyfile with readiness checks, and verifying the padlock.
