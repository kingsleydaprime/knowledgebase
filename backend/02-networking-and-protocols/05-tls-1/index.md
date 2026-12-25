---
id: b4faa6d1-2cc3-4112-b43a-f7464aaa2a4c
---

# TLS 1: What HTTPS Promises, and the Handshake

**TLS turns HTTP into HTTPS: it encrypts the connection and proves the server really owns the name you typed.**

## Before you start
<!-- bite: 93163571-bce3-47c6-9d7f-2d632616eb13 -->

You should have finished [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2]]. You need `openssl` and `curl` (both come with macOS and most Linux systems; on Windows use WSL or Git Bash).

After this lesson you will be able to:

1. Name the three things TLS gives you, and the things it doesn't.
2. Walk through the TLS 1.3 handshake, and count its round trips.
3. Explain how a certificate chain proves who a server is.
4. Read a real server's certificate with `openssl s_client`.

## What TLS is
<!-- bite: 71c3d3cb-0f41-4cd2-8735-e71bae22522c -->

So far Ada's order and her login token have crossed the network as plain text. Everyone between her phone and your server can read them: the café Wi-Fi, her network provider, any router on the way. They could also change them, turning `"qty":2` into `"qty":20`.

**TLS (Transport Layer Security)** sits between TCP and HTTP and closes both holes. HTTP doesn't change at all: the same request line, headers and body travel inside an encrypted tunnel. That's all HTTPS is: HTTP inside TLS, usually on port 443.

This lesson is the idea and the handshake. [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]] puts a certificate on your own server.

## Think of it like this
<!-- bite: 3dcecf95-4a12-4bf7-a2e7-e1e2adec2b52 -->

You want to pass a note to a friend across the class, but it goes through five other kids' hands. So you put it in a little box with a padlock. Your friend has the only key. The kids in between can carry the box but can't read the note, and if one forces the box open, your friend will see the broken lock.

But how do you know the box you're locking belongs to your friend and not to a joker who swapped it? The teacher, whom everyone trusts, has signed a label on your friend's box saying "this is Chidi's". That label is a certificate.

**Where the picture stops working.** In real TLS the two sides don't share a box in advance. They *build* a shared secret key out in the open, in a way that the kids watching still can't work out. Then everything is locked with that key.

## Terms used in TLS
<!-- bite: 04508a50-25f7-43be-92e7-0322220c72fa -->

1. **TLS (Transport Layer Security)**: This is the set of rules for an encrypted, tamper-proof connection. Its old name was **SSL (Secure Sockets Layer)**, which is why people still say "SSL certificate".
2. **Encryption**: This is scrambling data so only someone with the key can read it.
3. **Handshake**: This is the first few messages, where both sides agree how to encrypt, build a shared key and check the server's identity.
4. **Key share**: This is each side's public half of a key exchange (Diffie–Hellman). From both halves, each side works out the same secret, but an eavesdropper who saw both halves can't.

## More terms used in TLS
<!-- bite: caafddbb-d1c2-4f5d-8632-c03fd98d3377 -->

Four more, about proving who the server is:

5. **Certificate**: This is a file that says "this public key belongs to `mamaput.example`", signed by a CA. The server sends it during the handshake.
6. **CA (certificate authority)**: This is an organisation trusted to sign certificates, like Let's Encrypt or DigiCert. Phones and browsers ship with a list of trusted root CAs.
7. **Certificate chain**: This is the server's certificate, signed by an intermediate CA, whose certificate is signed by a root CA your device already trusts.
8. **SNI (Server Name Indication)**: This is the name the client puts in its first message, so a server hosting many sites knows which certificate to send.

## What TLS gives you, and what it doesn't
<!-- bite: a74d6575-02c4-49b3-ba76-a09ead3abb2a -->

TLS gives three promises:

1. **Confidentiality**: nobody in between can read the bytes.
2. **Integrity**: nobody in between can change them without both sides noticing.
3. **Authenticity**: the server has proved it owns the name. (The client can prove itself too, with mutual TLS, in TLS 2.)

What it does **not** give, and people get wrong:

1. **The padlock doesn't mean the site is honest.** `mamaput-payments.example` can get a valid certificate just as easily as `mamaput.example`. The padlock only says you're really talking to whoever owns that name.
2. **It doesn't protect the data once it arrives.** Ada's card number is encrypted on the wire and in plain text in your logs if you log request bodies. TLS ends at your server.
3. **It hides the content, not the fact of the connection.** An eavesdropper still sees which IP address you talk to, roughly how much, and usually the site name in the SNI.

## The TLS 1.3 handshake
<!-- bite: ea095e74-e20f-4ebb-895d-1bedee45c473 -->

Once the TCP handshake is done, TLS 1.3 needs one more round trip:

![The TLS 1.3 handshake: ClientHello with key share, then ServerHello with key share, certificate and Finished, then the client's Finished with the encrypted request](../../images/bn-tls13.svg)

## The handshake, message by message
<!-- bite: 9a0705b1-5103-4d0d-81eb-6cefeae57cd8 -->

Here are the four messages in the picture, in order:

1. **ClientHello**: the phone lists the ciphers it supports, says which site it wants (SNI), and *guesses* the key exchange the server will pick, sending its key share straight away.
2. **ServerHello**: the server picks, sends its own key share. Now both sides can work out the same secret. Everything from here on is encrypted.
3. In the same flight, the server sends its **certificate**, a **signature** proving it has the certificate's private key, and **Finished**.
4. The phone checks the certificate chain, sends its own **Finished**, and puts the first HTTP request right behind it.

## Counting the handshake's round trips
<!-- bite: 211d933d-de67-4502-ac4f-361816ee720e -->

Count the round trips to Ada's first answer at 80 ms each: TCP handshake 80, TLS 80, the request itself 80. **240 ms.** The older TLS 1.2 needed two round trips for its handshake, so 320 ms. That 80 ms on every new connection is why TLS 1.3 matters, and why keep-alive matters even more with HTTPS.

## How a certificate proves who you are
<!-- bite: aa15f2fe-3631-4b77-89a0-afe8fa06f0c0 -->

The server sends a chain, not just one certificate:

![Chain of trust: a root CA already in the phone signs an intermediate CA, which signs the mamaput.example certificate](../../images/bn-chain-of-trust.svg)

## What the phone checks
<!-- bite: 040ecc52-960e-46df-a8ef-7f80fcdaafc9 -->

When the chain arrives, the phone checks it from the bottom up:

1. Does the `mamaput.example` certificate name the site I asked for? Has it expired?
2. Is it signed by the intermediate? Is the intermediate's certificate signed by a root I already trust?
3. Did the server prove it holds the private key (the signature in the handshake)?

If any answer is no, the connection stops with an error like "certificate has expired" or "unable to get local issuer certificate". The second one usually means the server forgot to send the intermediate, a very common setup mistake.

## Step 1: read a real certificate
<!-- bite: 3ae4a833-eafe-41c8-8bb6-656231a7abff -->

Look at a real site's handshake:

```bash
openssl s_client -connect github.com:443 -servername github.com < /dev/null
```

Find these in the output and write them down:

1. The **certificate chain** near the top: `0 s:` is the site, `1 s:` the intermediate, with `i:` saying who signed each.
2. **`Protocol`** (it should say `TLSv1.3`) and **`Cipher`**.
3. **`Verify return code: 0 (ok)`**. That's the chain check passing.

Then see the dates:

```bash
openssl s_client -connect github.com:443 -servername github.com < /dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

## Step 2: see the cost
<!-- bite: c5d68de0-5cf9-44f5-b9d7-6e6e0e30bb45 -->

`curl` can time each stage of a request:

```bash
curl -o /dev/null -s -w 'tcp %{time_connect}s\ntls %{time_appconnect}s\ntotal %{time_total}s\n' https://github.com/
```

`time_connect` is when the TCP handshake finished. `time_appconnect` is when TLS finished. The gap between them is the TLS handshake on your connection. Run it three times and write down the gaps.

**Done when** you've written down the chain (who signed whom), the protocol version, the expiry date, and your measured TLS handshake time for one site.

## Check your understanding
<!-- bite: 9ea6624a-fc18-4dde-b87e-092582b36c3f -->

Try each one before you open the answer.

1. <!-- q: mcq id="776ca591" -->
   A phishing site `rnamaput.example` shows a valid padlock. What does the padlock prove?

   - [ ] the site belongs to Mama Put
   - [x] the connection is encrypted, and the server really owns the name `rnamaput.example`
   - [ ] the site has been checked for scams
   - [ ] the site will store your card number safely

   <details><summary>Answer</summary>

   Only that you're privately connected to whoever owns `rnamaput.example`. Anyone can get a certificate for a name they own.

   </details>

2. <!-- q: exact id="33f3ef53" answer="360" accept="360 ms|360ms" -->
   The round trip is 120 ms. On a brand-new connection, how many milliseconds from starting to connect until the first HTTPS response arrives, with TLS 1.3 (one round trip each for TCP, TLS and the request)?

   <details><summary>Answer</summary>

   360 ms: 120 for TCP, 120 for TLS 1.3, 120 for the request and its answer.

   </details>

3. <!-- q: gap id="b91115a8" answers="intermediate;root" -->
   A server's certificate is signed by an ___ CA, whose certificate is signed by a ___ CA that the phone already trusts.

   <details><summary>Answer</summary>

   Intermediate, then root.

   </details>

4. <!-- q: mcq id="31ba4c8c" -->
   Browsers connect fine, but your Go service calling the same API fails with "unable to get local issuer certificate". What's the most likely cause?

   - [ ] the certificate has expired
   - [x] the API server isn't sending its intermediate certificate
   - [ ] TLS 1.3 isn't supported
   - [ ] the API's DNS record is wrong

   <details><summary>Answer</summary>

   A missing intermediate. Browsers often cache intermediates or fetch them, so they hide the mistake; most server-side clients don't.

   </details>

5. <!-- q: open id="bccfcd3f" -->
   Your API uses HTTPS. Name one way a user's card number can still leak, and why TLS doesn't help.

   <details><summary>Answer</summary>

   For example, by logging request bodies, error reports that include the payload, or storing it unencrypted in the database. TLS only protects data on the wire between the client and wherever TLS ends; once your server decrypts it, it's plain text in your code.

   </details>

## Before moving on
<!-- bite: de74f9a0-97a2-4c67-bf72-11512112e861 -->

You've seen what a certificate is and how it's checked. In [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]] you'll make one, serve HTTPS from your own server, see a client refuse an untrusted certificate, and learn where TLS usually ends in production (hint: not in your app).

## Related
<!-- bite: 7cdc6690-9043-4e30-8a00-2287b372d784 -->

- [[networking/12-tls-and-transport-security/index|Networking: TLS and Transport Security]]: the key exchange, cipher suites and TLS versions in depth.
- [[cybersecurity/index|Cybersecurity]]: what attackers do when TLS is missing or misconfigured.

## About this lesson
<!-- bite: be210eb6-1445-4a8c-9416-8cb503a814d6 -->

- **Level:** intermediate. Part 1 of 2 on TLS, in backend section 02.
- **Checked:** the round-trip counts (240 ms for TLS 1.3 and 320 ms for TLS 1.2 at 80 ms) are asserted by `scripts/diagrams/backend_networking.py`. They ignore session resumption and 0-RTT, which make repeat connections cheaper. The commands were written for OpenSSL 3; output layout varies a little between versions.
