---
id: 998b95b1-95d2-4aeb-a300-94be7f4eb544
---

# TLS 2: Certificates in Your Own Backend

**To serve HTTPS you need a certificate and its private key, and in production TLS usually ends at a load balancer in front of your app.**

## Before you start
<!-- bite: b77f48f5-fd43-4ad7-976a-6f8c33fe92b1 -->

You should have finished [[backend/02-networking-and-protocols/05-tls-1/index|TLS 1]]: you know what a certificate and a chain are. You need Node.js 23.6 or later, `openssl` and `curl`.

After this lesson you will be able to:

1. Make a self-signed certificate for `localhost` and serve HTTPS from Node.
2. Explain why a client refuses it, and how to make your test client trust it.
3. Say where TLS terminates in a typical production setup, and what that changes.
4. Set HSTS, renew certificates automatically, and know when to use mutual TLS.

## What serving HTTPS involves
<!-- bite: b520e316-f74d-45a0-91d2-677069d9f797 -->

A server doing TLS needs two files. The **certificate** is public: it's sent to every client. The **private key** is secret: it proves the certificate is yours. Lose control of the key and anyone can pretend to be you, so it's treated like a password (see [[backend/08-cross-cutting/03-configuration-and-secrets/index|Configuration and Secrets]]).

On your laptop you make your own certificate. In production a CA like Let's Encrypt issues one for free, and it expires every 90 days, so renewing it must be automatic.

## Where we stopped
<!-- bite: 35b63f06-c2d4-4df3-9532-4b4b8814d4dd -->

`wire/tiny-http.ts` and `wire/chunked.ts` speak plain HTTP on port 8080. TLS 1 showed what HTTPS adds. Now we serve it ourselves.

## Think of it like this
<!-- bite: 326bc7ad-1db9-4ab3-8dcd-6ba78cb8a6b2 -->

To prove the box is yours, you need a label signed by the teacher. On your own at home, nobody can sign one for you, so you sign it yourself: "This box is mine. Signed, me." Your little brother, who trusts you, accepts it. A stranger won't.

That's a self-signed certificate. It's fine for your own laptop, where you tell your own tools to trust it. It's useless on the internet, where nobody has agreed to trust you.

**Where the picture stops working.** In production you often don't even put the label on your own box. A guard at the school gate (the load balancer) holds the label and opens every box, then passes the notes inside the school by hand.

## Terms used in serving TLS
<!-- bite: 95ebd804-1b25-4454-8087-42309b99f1bb -->

1. **Private key**: This is the secret half of the key pair. It never leaves the server, never goes in git, never appears in logs.
2. **Self-signed certificate**: This is a certificate signed by its own key instead of a CA. Clients reject it unless told to trust it specifically.
3. **TLS termination**: This is the place where TLS is decrypted. Whatever comes after it sees plain HTTP.
4. **Reverse proxy**: This is a server in front of your app that receives client connections and forwards them, like nginx, Caddy or a cloud load balancer.
5. **HSTS (HTTP Strict Transport Security)**: This is a response header telling browsers "only ever use HTTPS for this site", so a later `http://` link can't be downgraded.
6. **ACME (Automatic Certificate Management Environment)**: This is the protocol Let's Encrypt uses to issue and renew certificates automatically. certbot and Caddy speak it.
7. **mTLS (mutual TLS)**: This is TLS where the client also presents a certificate, so both sides prove who they are. Common between your own services.

## Step 1: make a certificate
<!-- bite: c6d13085-9111-49a1-a602-371ccb276941 -->

In `wire/`:

```bash
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
  -keyout key.pem -out cert.pem -days 30 \
  -subj /CN=localhost -addext subjectAltName=DNS:localhost
echo "key.pem" >> .gitignore
```

`-x509` makes a certificate instead of a signing request, which is what "self-signed" means. `subjectAltName=DNS:localhost` is the name it's valid for: clients check this field, not `CN`. The second line keeps the private key out of git from the start.

## Step 2: serve HTTPS
<!-- bite: 20ce7efa-41f9-4375-8485-87cfc3dc2acf -->

Create `https-server.ts`:

```ts
import https from "node:https";
import fs from "node:fs";
import type { TLSSocket } from "node:tls";

export function startHttps(keyPath: string, certPath: string, port = 8443): https.Server {
  const options = {
    key: fs.readFileSync(keyPath), // private: never commit it, never log it
    cert: fs.readFileSync(certPath), // public: sent to every client
    minVersion: "TLSv1.2" as const, // refuse the old, broken versions
  };
  const server = https.createServer(options, (req, res) => {
    // Tell browsers: only ever use HTTPS for this site, for the next year.
    res.setHeader("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
    res.setHeader("Content-Type", "application/json");
    const tls = (req.socket as TLSSocket).getProtocol();
    res.end(JSON.stringify({ menu: ["jollof", "suya"], tls }));
  });
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startHttps("key.pem", "cert.pem").on("listening", () => console.log("https://localhost:8443"));
}
```

## Step 2: three choices in the server
<!-- bite: b5f0ac3d-ada8-43ee-a719-e5099755ead1 -->

The server makes three choices worth knowing:

1. `minVersion: "TLSv1.2"` refuses TLS 1.0 and 1.1, which have known weaknesses.
2. `Strict-Transport-Security` with a year's `max-age`. Once a browser has seen it, it won't use plain HTTP for your site for a year, even if a user types `http://`.
3. The answer includes `tls`, the version actually agreed, so you can see TLS 1.3 being used.

## Step 3: see a client refuse, then trust
<!-- bite: 17439910-b109-41e1-8e03-e055c7229310 -->

Run `node https-server.ts`, then:

```bash
curl https://localhost:8443/
curl --cacert cert.pem https://localhost:8443/
```

The first fails: `curl: (60) SSL certificate problem: self-signed certificate`. That's the client doing its job. The second tells curl "trust this one certificate", and you get `{"menu":["jollof","suya"],"tls":"TLSv1.3"}`.

## Never switch the check off
<!-- bite: 95ed3014-411a-4b8b-8bc3-c8a07fe7ca51 -->

Never "fix" the first error with `curl -k` or `rejectUnauthorized: false` in code. Those switch off the check that makes TLS worth having, and they have a way of surviving into production.

**Done when** the first `curl` fails with the self-signed error, the second returns `"tls":"TLSv1.3"`, and `git status` doesn't show `key.pem`.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py tls-2/typescript` makes a fresh certificate, checks that a trusting client gets TLS 1.3 and HSTS, checks that an untrusting one gets `DEPTH_ZERO_SELF_SIGNED_CERT`, and checks this page still shows the same code.

## Where TLS ends in production
<!-- bite: 0b828e6a-c7f4-4616-9c1c-f62575f99dda -->

You'll rarely run `https.createServer` in production. The usual shape is:

![TLS terminated at the load balancer: HTTPS from the phone on the public internet, then plain HTTP or mutual TLS to the app servers on the private network](../../images/bn-tls-termination.svg)

## What termination changes for your app
<!-- bite: 79208378-e473-4356-b2cb-aa81e29b4b0b -->

The load balancer holds the certificate, renews it, and handles HTTP/2 and HTTP/3. Your app servers get plain HTTP on a private network. That means:

1. **Your app can't see that the request was HTTPS** unless it's told. Proxies add `X-Forwarded-Proto: https` and `X-Forwarded-For: <the client's IP>`. In Express you set `app.set("trust proxy", 1)` so `req.secure` and `req.ip` read them. Without it, your rate limiter sees every user as the load balancer's IP, and "secure" cookies don't get set.
2. **Only trust those headers from your proxy.** If the app is reachable directly, anyone can send `X-Forwarded-For: 1.2.3.4` and dodge your rate limits.
3. **The private network isn't automatically safe.** In regulated systems (payments) or zero-trust setups, the hop from the load balancer to the app is encrypted too, often with mTLS, so each service proves who it is.

## Running certificates for real
<!-- bite: a41af52d-9ba9-4a60-b9a4-24214d5c6824 -->

1. **Automate renewal.** Let's Encrypt certificates last 90 days. Use certbot, Caddy (which does it automatically) or your cloud's certificate manager. A certificate that expired at 2 a.m. on a Saturday is one of the most common outages there is.
2. **Monitor expiry anyway.** Add an alert for "certificate expires in under 14 days". You'll meet alerts properly in Production Engineering.
3. **Send the full chain**, the intermediate as well as your certificate (TLS 1 showed what happens if you don't).
4. **Use mTLS between services** when you need to know *which* service is calling, not just that the call is encrypted. A service mesh (Linkerd, Istio) can do it for every service without code changes.

## Your project so far
<!-- bite: 02782e91-3fdd-4c05-b257-cfa9e3a8ee45 -->

```text
wire/
  ...the TCP and HTTP servers from lessons 01–04
  https-server.ts   HTTPS on port 8443 with TLS 1.2+, HSTS
  cert.pem          self-signed certificate for localhost
  key.pem           its private key (git-ignored)
```

## Check your understanding
<!-- bite: b7a51c57-a359-430e-8d9b-ce5ffeae7591 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fab837dd" -->
   Your Express app is behind a load balancer that terminates TLS. Without `trust proxy`, what does your rate limiter see as every user's IP address?

   - [ ] each user's real IP
   - [x] the load balancer's IP
   - [ ] `127.0.0.1`
   - [ ] nothing: requests fail

   <details><summary>Answer</summary>

   The load balancer's IP: it's the one that actually opened the TCP connection to your app. The real IP is in `X-Forwarded-For`, which the app must be told to trust.

   </details>

2. <!-- q: exact id="053373b5" answer="31536000" -->
   You want HSTS to last one year of 365 days. What number goes after `max-age=`, in seconds?

   <details><summary>Answer</summary>

   31536000: 365 × 24 × 60 × 60.

   </details>

3. <!-- q: gap id="51d2acf9" answers="private key|key;certificate|cert" -->
   Of the two files a TLS server needs, the ___ must stay secret, and the ___ is sent to every client.

   <details><summary>Answer</summary>

   The private key stays secret; the certificate is public.

   </details>

4. <!-- q: mcq id="64b77c35" -->
   A test fails with "self-signed certificate" when calling your local HTTPS server. Which fix is right?

   - [ ] set `rejectUnauthorized: false` in the HTTP client
   - [ ] run every `curl` with `-k`
   - [x] give the client your certificate to trust (`ca` in Node, `--cacert` in curl)
   - [ ] switch the server back to HTTP

   <details><summary>Answer</summary>

   Trust that one certificate. The other options turn off certificate checking altogether, so any server could pretend to be yours.

   </details>

5. <!-- q: open id="05b8e346" -->
   When would you use mutual TLS between two of your own services, rather than plain TLS?

   <details><summary>Answer</summary>

   When the receiving service needs to know which service is calling, not just that the connection is private. For example, the payments service only accepts calls from the orders service. With mTLS the caller presents its own certificate, so identity is checked by the connection itself rather than by a shared secret in a header.

   </details>

## Before moving on
<!-- bite: 57f672d8-92ac-4533-acc1-0843998542f9 -->

You've now got a server that's reachable, framed properly and encrypted. But Ada's phone found it by name, `mamaput.example`, not by IP address. In [[backend/02-networking-and-protocols/07-dns/index|DNS]] we see how that name turns into an address, and why a careless DNS change can send half your users to a server you've switched off.

## Related
<!-- bite: ef081367-05a8-4b8f-9494-c7e6568acca1 -->

- [[networking/12-tls-and-transport-security/index|Networking: TLS and Transport Security]]: the protocol in depth.
- [[devops/02-networking-and-web/03-local-https-tunnels|DevOps: Local HTTPS and Tunnels]]: mkcert and tunnels for testing on a phone.
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]]: HSTS alongside the other security headers.

## About this lesson
<!-- bite: e3d4a4ee-b2e6-46bc-bf64-26cfb3e826ad -->

- **Level:** intermediate. Part 2 of 2 on TLS, in backend section 02.
- **Checked:** the lab creates a certificate with the same `openssl` command as Step 1, then checks a trusting client negotiates `TLSv1.3` and gets the HSTS header, and that an untrusting one fails with `DEPTH_ZERO_SELF_SIGNED_CERT`. Let's Encrypt's 90-day lifetime is its long-standing default; it has announced shorter lifetimes, so check its current policy.
