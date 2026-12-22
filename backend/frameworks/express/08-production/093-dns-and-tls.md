---
id: 131f531c-c319-4eff-9bd0-c09f0814928f
---

# DNS and TLS: A Name and a Padlock

**DNS is the internet's address book: it turns a name like `api.mamaput.example` into the server's address, and every answer may be kept for as long as its TTL says.**

## Before you start
<!-- bite: fdc78185-cb4d-4234-a947-dca7904642f3 -->

You should have the pipeline and images from [[backend/frameworks/express/08-production/092-ci-and-deployment-1|CI and Deployment 1]], the gateway copies from [[backend/frameworks/express/08-production/089-scaling-out-2|Scaling Out 2]], helmet from [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1]], and the email channel from [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]]. A server with a public address helps, but every step can be read first.

The ideas are taught in the core's [[backend/02-networking-and-protocols/07-dns/index|DNS for Backend Engineers]], [[backend/02-networking-and-protocols/05-tls-1/index|TLS 1]] and [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]], and Caddy in DevOps's [[devops/02-networking-and-web/02-web-servers-and-proxies|Web Servers & Proxies]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Point a name at a server with the right DNS records, and check them with `dig`.
2. Move a name to a new server without customers going to the old one for an hour.
3. Add the records that let mail servers trust Mama Put's receipts.
4. Get, renew and check an HTTPS certificate with Caddy, and know what can stop it.

## What DNS and TLS are
<!-- bite: 6eccedd6-3991-45a5-bd42-7b3be3749af6 -->

The pipeline builds and checks every change, and the images are ready. But the phone app still says `http://localhost:8080`. Customers need a name they can type, which leads to your server and nobody else's, behind a padlock their phone trusts. And Ada's receipts keep landing in spam. What does it take for `api.mamaput.example` to lead to Mama Put, safely, and for Mama Put's emails to be believed? **TLS is what puts the padlock on a connection: it proves the server really owns the name, with a certificate signed by an authority the phone trusts, and then encrypts everything sent.**

The two work together. A certificate authority will only sign a certificate for `api.mamaput.example` once your server proves it controls that name, and it checks that through DNS and a request to the server.

## Where we stopped
<!-- bite: fc2c1688-36fa-41b7-aadd-5c3769266ff8 -->

Locally, the gateway is on `127.0.0.1:8080`. In the next lesson, Caddy runs on a server in front of two gateway copies. In between, the server needs a name, the name needs records, and Caddy needs a certificate. (`mamaput.example` is a name reserved for examples; use your own domain wherever it appears.)

## Think of it like this
<!-- bite: 7c071205-f385-4a8a-96a0-fb9324fe35c8 -->

DNS is like the phone book at a bus park: you look up "Mama Put" and get a number. People copy the number onto paper and keep it for a while; if Mama changes her number, anyone with an old copy calls the old one until they look again. TLS is Mama's trading licence on the wall, stamped by the local government: anyone can see the stamp, and nobody else can make one with her name on it.

**Where the picture stops working.** A licence on a wall can be photocopied. A TLS certificate comes with a private key that never leaves the server, and every connection proves the server has it.

## Terms used in this lesson
<!-- bite: 9fced6b4-24ee-4aad-b2a7-b0586ba0a586 -->

1. **Record**: This is one entry in a domain's DNS: a type (A, AAAA, TXT and so on), a name, a value and a TTL.
2. **TTL (time to live)**: This is how many seconds a resolver may keep a record's answer before asking again.
3. **Certificate authority (CA)**: This is an organisation phones and browsers trust to sign certificates. Let's Encrypt is a free one.
4. **ACME**: This is the protocol Caddy uses to ask Let's Encrypt for certificates and prove it controls the name.
5. **SPF, DKIM and DMARC**: These are DNS records that tell mail servers who may send email for your domain, how to check a message really came from you, and what to do when a check fails.

## Step 1: the records
<!-- bite: 5fdafad5-bf40-4a41-9229-64a89b4790c3 -->

Register the domain with a registrar (a `.ng` name through a NiRA-accredited registrar works the same way), and either use its DNS service or move the DNS to a provider like Cloudflare. If you use Cloudflare, leave the record **DNS only** (grey cloud). Its proxy (orange cloud) would end TLS at Cloudflare and put another hop in front of Caddy, which changes Security 1's `trust proxy` count.

![Mama Put's DNS records: A and AAAA send api.mamaput.example to the server's addresses; CAA lets only Let's Encrypt issue certificates; three TXT records (SPF, DKIM, DMARC) let mail servers trust the receipts notifications sends](../../../images/ex-dns-records.svg)

The web records:

1. **A** `api` → the server's IPv4 address. **AAAA** `api` → its IPv6 address, if it has one. Many Nigerian mobile networks give phones IPv6 now; with an AAAA record they reach you directly.
2. **CAA** `@` → `0 issue "letsencrypt.org"`. Only Let's Encrypt may issue certificates for your domain. If someone tricks another authority into it, that authority must refuse.

TTL: leave the default (often 3,600 seconds, an hour) for records that rarely change.

Check from your own terminal, then from a public resolver, which shows what the rest of the internet sees:

```bash
dig +short api.mamaput.example A
dig +short api.mamaput.example AAAA @1.1.1.1
dig +short mamaput.example CAA
dig +trace api.mamaput.example        # every step, from the root servers down to yours
```

## Step 2: moving to a new server
<!-- bite: a4b06e60-14e3-43d2-ac5b-786f919cfeab -->

One day Mama Put moves to a bigger server. You change the A record, and for up to an hour, everyone whose resolver kept the old answer still goes to the old server. The trick is to lower the TTL **before** the move:

![Moving api to a new server: lower the TTL from 3,600 s to 300 s a day before, so every resolver's copy of the long TTL has expired; change the address; for at most 300 s some phones still use the old server, which keeps running until the old address stops getting traffic](../../../images/ex-ttl-move.svg)

1. **A day before**, set the TTL to 300. Anyone holding the old answer, with its 3,600-second TTL, will have asked again within the hour.
2. **On the day**, change the address. For at most 300 seconds, some phones still reach the old server.
3. **Keep the old server running**, serving as normal, until its access log goes quiet, then turn it off and set the TTL back to 3,600.

Both servers talk to the same database during the switch, which is fine: they're just two more copies.

## Step 3: email people believe
<!-- bite: 1ca1a763-4bd3-4a41-8419-2cc2182d7127 -->

Notifications sends receipts and reset links by email (Splitting Out a Microservice 4 and Breaking It on Purpose 1). Gmail, Yahoo and Outlook check every message against three records, and since 2024 the big ones refuse or spam-folder bulk mail without them:

1. **SPF** (a TXT record at `@`): `v=spf1 include:<your email provider> -all`. The provider's servers may send as `@mamaput.example`; nothing else may.
2. **DKIM** (a TXT record at `<selector>._domainkey`, given to you by the provider): a public key. The provider signs each message with the private key; mail servers check the signature, so they know the message wasn't changed or forged.
3. **DMARC** (a TXT record at `_dmarc`): what to do when SPF and DKIM fail, and where to send reports. Start with `v=DMARC1; p=none; rua=mailto:dmarc@mamaput.example`, read the reports for two weeks to be sure nothing real fails, then move to `p=quarantine`.

The scenario from Breaking It 2 ("check signup, payment and reset emails") now has a manual twin: send a receipt to a Gmail address and open **Show original**. It should say `SPF: PASS`, `DKIM: PASS`, `DMARC: PASS`.

## Step 4: how Caddy gets a certificate
<!-- bite: 95892828-6331-40d0-9481-b9f3d461c0eb -->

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

## Step 5: renewal
<!-- bite: 18583fad-6ebb-49f5-8d31-2e5f6d460749 -->

Caddy renews by itself, long before the end:

![Caddy's certificate for api.mamaput.example: issued 14 December 2026, valid 90 days to 14 March 2027; Caddy renews when a third of its life is left, on 12 February, so a failed renewal has 30 days of retries before anything expires](../../../images/ex-cert-renewal.svg)

Renewing with a third of the life left means a renewal that fails (port 80 blocked by a new firewall rule, a DNS mistake) has **30 days** of retries before customers see an error. Let's Encrypt is shortening certificate lifetimes over the next few years; with Caddy, nothing changes on your side.

Thirty days of warning is only useful if someone hears it. A blackbox check in Prometheus watches the certificate from outside (`probe_ssl_earliest_cert_expiry`), and an alert fires when fewer than 14 days are left: by then, renewal has been failing for two weeks.

## Step 6: the Caddyfile
<!-- bite: f8b2d9ec-bc35-41b5-aa73-788348e5443c -->

`ops/Caddyfile`, which CI and Deployment 2 deploys:

```text
{
	email ops@mamaput.example
}

api.mamaput.example {
	reverse_proxy gateway:8080 gateway-2:8080 {
		lb_policy least_conn
		health_uri /health/ready
		health_interval 2s
		lb_try_duration 2s
	}
	encode zstd gzip
}
```

1. **Two gateway copies**, chosen by fewest connections and checked every 2 seconds, the same ideas as the gateway's own choice of API copy (Scaling Out 1).
2. **`lb_try_duration 2s`**: if Caddy can't connect to one gateway, it tries the other for up to 2 seconds. A request that has already reached a gateway is never sent twice.
3. **HTTP to HTTPS** happens by itself: Caddy answers port 80 with a redirect, except for ACME's challenge path.
4. **HSTS** is already there: helmet (Security 1) sends `Strict-Transport-Security` on every answer, and phones now act on it, refusing plain HTTP for this name for a year.

Inside the server, Caddy reaches the gateways over plain HTTP on Docker's own network, which never leaves the machine. Traffic between machines is another matter; it comes back with Kubernetes.

## Step 7: checking the padlock
<!-- bite: 7b302488-43bb-4ec9-b812-ffc3a7110586 -->

```bash
curl -sSI https://api.mamaput.example/v2/menu | head -5          # 200, and the HSTS header
curl -sSI http://api.mamaput.example/v2/menu | head -3           # 308 to https
echo | openssl s_client -connect api.mamaput.example:443 -servername api.mamaput.example 2>/dev/null \
  | openssl x509 -noout -issuer -dates -ext subjectAltName
```

The last one shows who signed the certificate (Let's Encrypt), when it expires, and the names it covers. Caddy only offers TLS 1.2 and 1.3, so old, broken versions are refused. For a fuller report, run the name through an online TLS test such as Qualys SSL Labs.

## Your project so far
<!-- bite: 4797b4dc-89dd-4bf2-a32d-2078fdd601c5 -->

```text
mama-put/
├── ops/
│   ├── Caddyfile                        ← NEW: email, two gateways, least_conn, 2 s checks, compression
│   ├── prometheus.yml                   ← + blackbox probe of https://api.mamaput.example
│   └── rules/alerts.yml                 ← certificate expires in under 14 days
└── RUNBOOK.md                           ← moving servers: TTL down a day before; DNS records listed
```

Plus, outside the repository: the A, AAAA, CAA, SPF, DKIM and DMARC records at your DNS provider. List them in `RUNBOOK.md`, because nobody remembers DNS settings two years later.

## Common mistakes
<!-- bite: 2602cd33-3c7d-47d4-be40-f6e58386217c -->

1. **Changing an A record with a long TTL on the day of a move.** Lower it a day before.
2. **Blocking port 80** because "we only serve HTTPS". Let's Encrypt checks on port 80, and renewals quietly fail.
3. **An AAAA record for an address the server doesn't answer on.** Some phones, and Let's Encrypt, try IPv6 first and fail.
4. **Sending email without SPF, DKIM and DMARC.** Receipts and reset links land in spam, or nowhere.
5. **Testing certificates against the real service.** Use staging until it works, or hit the limits and wait a week.

## Check your understanding
<!-- bite: 1db8a865-92e6-4bb5-880d-578d254709d4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8fad05a7" -->
   An A record has a TTL of 7,200 seconds. You'll move to a new server on Friday at 10:00 and want everyone off the old address within 5 minutes of the change. When must the TTL be lowered to 300 at the latest?

   - [x] Friday at 08:00
   - [ ] Friday at 09:55
   - [ ] Friday at 10:00
   - [ ] Thursday at 10:00 is the only safe time

   <details><summary>Answer</summary>

   Friday at 08:00. Anyone who asked just before the change got the old answer with its 7,200-second (2-hour) TTL, and may keep it for two hours. Lowering it at 08:00 means every copy of the long TTL has expired by 10:00. Earlier, like the day before, is also fine and gives more room for mistakes.

   </details>

2. <!-- q: mcq id="50533ee1" -->
   A new firewall rule closes port 80 on the server. HTTPS on 443 still works. What breaks, and when?

   - [x] Certificate renewal, which starts failing at the next renewal and leads to an expired certificate about 30 days later
   - [ ] Nothing: Let's Encrypt uses port 443
   - [ ] HTTPS stops at once
   - [ ] Only the HTTP to HTTPS redirect, nothing else

   <details><summary>Answer</summary>

   Renewal. The HTTP-01 challenge is checked on port 80, so each renewal attempt fails. Caddy starts renewing when 30 days are left, so customers see an expired certificate about 30 days after the first failed attempt, unless an alert gets someone's attention first. The redirect from HTTP breaks too.

   </details>

3. <!-- q: exact id="b931836a" answer="2027-05-15" accept="15 May 2027|May 15 2027" -->
   Caddy gets a 90-day certificate on 16 March 2027 and starts renewing when a third of its life is left. On what date does renewal start? (Answer as YYYY-MM-DD.)

   <details><summary>Answer</summary>

   2027-05-15. The certificate expires 90 days after 16 March, on 14 June 2027. A third of 90 days is 30, so renewal starts 30 days before 14 June: 15 May 2027.

   </details>

4. <!-- q: open id="c2f92473" -->
   Why use Cloudflare's "DNS only" setting for `api` instead of its proxy, in this setup?

   <details><summary>Answer</summary>

   The proxy would end TLS at Cloudflare and put another hop in front of Caddy. Caddy couldn't use the HTTP-01 challenge the same way, the gateway's and API's `trust proxy` counts from Security 1 would be wrong (rate limits would see Cloudflare's addresses), and the certificate customers see would be Cloudflare's, not yours. It can be done, but it's a different setup with its own rules.

   </details>

5. <!-- q: mcq id="0d57d40e" -->
   Ada's receipt arrives in Gmail with `SPF: PASS`, `DKIM: FAIL`, `DMARC: PASS`. What's the most likely cause?

   - [x] The DKIM record doesn't match the key the provider signs with, for example a wrong selector or a mistyped key
   - [ ] The SPF record is missing
   - [ ] The certificate on `api.mamaput.example` has expired
   - [ ] The A record points at the wrong server

   <details><summary>Answer</summary>

   A DKIM record problem. The signature couldn't be checked against the public key at `<selector>._domainkey`. DMARC passes because SPF passed and lines up with the sender's domain, but fix DKIM too: forwarded mail breaks SPF, and then DKIM is all that's left.

   </details>

## Practice
<!-- bite: cb7de9fa-aa28-44ed-9557-6e0ec2664181 -->

1. Add the A, AAAA (if your server has IPv6) and CAA records, and check them with `dig` against two public resolvers.
2. Add SPF, DKIM and DMARC (`p=none`) from your email provider's instructions, send a receipt to a Gmail address, and read **Show original**.
3. Start Caddy with the staging CA, check the certificate's issuer says "(STAGING)", then remove the line and restart.
4. Add the blackbox probe and the 14-day certificate alert.
5. Write the DNS records and the server-move steps in `RUNBOOK.md`.

**Done when** `dig` shows your records from a public resolver; `curl -sSI https://api.mamaput.example/v2/menu` answers 200 with an HSTS header and `http://` answers with a redirect; the certificate's issuer is Let's Encrypt, not staging; a receipt shows SPF, DKIM and DMARC as PASS; and Prometheus shows the certificate's expiry date.

## Before moving on
<!-- bite: 0e1113f0-77a2-4a71-a362-7ed109c8ddeb -->

Mama Put has a name, records that send phones to the right server and keep impostors from getting certificates, email that mail servers believe, a certificate that renews itself with 30 days to spare, and an alert if it doesn't.

Now to put the whole system behind that name: a production Compose file with the gateways, the API copies and the replica, and a deploy that replaces them one at a time.

**Next:** [[backend/frameworks/express/08-production/094-ci-and-deployment-2|CI and Deployment 2: A Server and a Deploy]]. The production Compose file, Caddy on the server, and a deploy that checks itself and rolls back.

## Related
<!-- bite: e3d532cf-0a54-4dee-b8d5-fbd274e325a6 -->

- [[backend/02-networking-and-protocols/07-dns/index|DNS for Backend Engineers]] in the core: records, TTLs and resolvers
- [[backend/02-networking-and-protocols/05-tls-1/index|TLS 1]] in the core: what HTTPS promises, and the handshake
- [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]] in the core: certificates in your own backend
- [[devops/02-networking-and-web/02-web-servers-and-proxies|Web Servers & Proxies]] in DevOps: Caddy and friends
- [[backend/frameworks/express/08-production/092-ci-and-deployment-1|Previous: CI and Deployment 1]]

## About this lesson
<!-- bite: 742570d5-9488-41e2-bce0-68644c6f7de8 -->

**Level:** Advanced. CI and Deployment 1, DNS and TLS, between parts 1 and 2 of CI and deployment, in [[backend/frameworks/express/index|Express]]. Covers A, AAAA and CAA records, "DNS only" versus a proxying CDN, checking with `dig` and `+trace`, lowering the TTL before a server move, SPF, DKIM and DMARC for notifications' email (starting DMARC at `p=none`), ACME HTTP-01 and why port 80 and the records must be right, Let's Encrypt's staging service and limits, renewal with a third of the lifetime left (30 days of retries in the asserted example) and a 14-day expiry alert, the Caddyfile with two gateway copies (`least_conn`, 2-second checks, `lb_try_duration`), HSTS from helmet, and checking the certificate with `curl` and `openssl`. Added on 2026-12-10 as one of the missing Mama Put steps. Not run yet (see the subject's live-run list).
