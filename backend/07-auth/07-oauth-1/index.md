---
id: 5cb6fa2c-1527-4497-8ef3-9cae0dcf9260
---

# OAuth 1: Signing In With a Provider

**"Continue with Google" is OAuth with OpenID Connect on top: your app sends the browser to the provider, the provider checks who the person is and sends back a one-time code, and your server swaps that code, server to server, for a signed ID token saying who logged in.**

## What OAuth is
<!-- bite: 65792fb3-8410-4ae5-993a-1f4a84549f05 -->

Many of Mama Put's customers don't want another password. They want to tap "Continue with Google" and be done. That means letting someone else, the **provider**, check who they are, and trusting what it says.

**OAuth 2.0** was built for a slightly different job: letting a person give an app limited access to their data on another service, without giving the app their password. **OpenID Connect** (OIDC) adds the piece for logging in: an **ID token**, signed by the provider, that says "this is person 1001, their email is …". This lesson runs the whole flow on one machine, against a pretend provider called Naija ID, and breaks it four ways.

## Before you start
<!-- bite: 381806e1-74d4-4bf9-a1a9-301e563e894d -->

You should have finished [[backend/07-auth/03-authentication-3/index|Authentication 3]] (signed tokens) and [[backend/07-auth/06-authorization-2/index|Authorization 2]].

After this lesson you will be able to:

1. Walk through the authorization code flow, saying who sends what to whom.
2. Explain what `state`, PKCE and the nonce each stop, and show it.
3. Check an ID token's signature, issuer, audience, expiry and nonce.
4. Say what single sign-on is and how it relates to this.

## Where we stopped
<!-- bite: bddcb562-89f3-4377-8b77-e85ac8d35562 -->

Customers log in with a password and get a session. Today we add `api/oauth.ts`: a fake provider, and Mama Put's side of signing in with it.

## Think of it like this
<!-- bite: 7c0ef0f9-8238-424c-9f8e-71564f6136c4 -->

Ada wants to join the Mama Put club without making up another secret word. She says, "Ask the Naija ID office, they know me."

So the doorman gives Ada a sealed envelope with a random number on it, and sends her to the Naija ID office. Naija ID checks her face, and gives her a claim ticket. Ada brings the ticket back. The doorman checks the ticket came with *his* envelope's number, then phones Naija ID himself and swaps the ticket for a letter, signed by Naija ID, saying "this is Ada, member 1001".

The ticket alone is worth nothing to someone who steals it: the swap needs a secret the doorman kept and Naija ID was shown a fingerprint of.

**Where the picture stops working.** Ada carries everything between the two offices in her browser, and anything in a browser can be seen, copied or planted by someone else. Every check in this lesson exists because of that.

## Terms used in this lesson
<!-- bite: bccef22e-b8fb-404b-9fe0-e9369e4b80b0 -->

1. **Provider**: This is the service that checks who someone is, such as Google, Apple or our Naija ID.
2. **Authorization code**: This is a one-time, short-lived code the provider gives the browser, which your server swaps for tokens.
3. **State**: This is a random value your server makes at the start and checks at the end, so a callback it didn't start is refused.
4. **PKCE (proof key for code exchange)**: This is a random **verifier** your server keeps and a hash of it, the **challenge**, sent at the start. The code can only be swapped with the verifier.
5. **ID token**: This is a signed token from the provider saying who logged in, for which app, and when.
6. **Nonce**: This is a random value sent at the start that the provider copies into the ID token, so a token from a different login is refused.
7. **Claims**: `iss` is the issuer (who made the token), `aud` the audience (which app it's for), `sub` the subject (the person's permanent id at the provider).

## The flow, end to end
<!-- bite: bd54d8d3-fab5-466e-9dd9-a8f9b25c1c0b -->

Three parties: the browser, Mama Put's server and Naija ID. Follow the arrows:

1. Ada taps "Continue with Naija ID". Mama Put makes `state`, a PKCE verifier and a nonce, keeps them in a short-lived cookie, and redirects the browser to Naija ID with `state`, the nonce and the verifier's hash.
2. Ada logs in at Naija ID and presses "Allow". Naija ID redirects the browser back to Mama Put's registered address with a `code` and the same `state`.
3. Mama Put checks `state` against the cookie, then calls Naija ID's token endpoint **directly**, with the code, its client secret and the verifier.
4. Naija ID checks all three and returns a signed ID token. Mama Put checks the token and starts a normal session.

The code passes through the browser; the ID token never does. That's why the swap happens server to server.

![The authorization code flow: the browser goes to the provider with state, nonce and code challenge; returns to Mama Put's callback with a code and state; Mama Put's server posts the code, client secret and verifier to the token endpoint and gets back a signed ID token](../../images/bau-oauth-flow.svg)

## Step 1: both sides
<!-- bite: 01c19e69-6be6-4602-8fcb-edb048c7bcce -->

Create `api/oauth.ts`:

```ts
import { createHash, generateKeyPairSync, randomBytes, sign, verify, type KeyObject } from "node:crypto";

const b64 = (o: object) => Buffer.from(JSON.stringify(o)).toString("base64url");
const unb64 = (s: string) => JSON.parse(Buffer.from(s, "base64url").toString());
const s256 = (v: string) => createHash("sha256").update(v).digest("base64url");
const random = () => randomBytes(32).toString("base64url");

export type Person = { sub: string; email: string; email_verified: boolean };

// ---- A pretend provider, "Naija ID", so the whole flow runs on one machine.
// In real life `authorize` is the provider's login page and `token` is an HTTPS POST to its token endpoint.
export class FakeProvider {
  readonly issuer = "https://id.naija.example";
  private keys = generateKeyPairSync("ed25519");
  readonly publicKey = this.keys.publicKey;
  private clients = new Map<string, { secret: string; redirectUris: string[] }>();
  private codes = new Map<string, { clientId: string; redirectUri: string; challenge: string; nonce: string; person: Person; used: boolean; exp: number }>();

  register(clientId: string, secret: string, redirectUris: string[]) { this.clients.set(clientId, { secret, redirectUris }); }

  // The person has logged in at the provider and pressed "Allow": send the browser back with a one-time code.
  authorize(url: URL, person: Person, now: number): string {
    const p = url.searchParams, c = this.clients.get(p.get("client_id") ?? "");
    const redirectUri = p.get("redirect_uri") ?? "";
    if (!c || !c.redirectUris.includes(redirectUri)) return "error: redirect_uri is not registered for this app";
    const code = random();
    this.codes.set(code, { clientId: p.get("client_id")!, redirectUri, challenge: p.get("code_challenge") ?? "",
                           nonce: p.get("nonce") ?? "", person, used: false, exp: now + 60_000 });
    const back = new URL(redirectUri);
    back.searchParams.set("code", code);
    back.searchParams.set("state", p.get("state") ?? "");
    return back.toString();
  }

  // The token endpoint: a code works once, within a minute, only with the secret and the verifier that match it.
  token(form: URLSearchParams, now: number): { id_token: string } | { error: string } {
    const row = this.codes.get(form.get("code") ?? ""), c = this.clients.get(form.get("client_id") ?? "");
    if (!row || row.used || row.exp <= now) return { error: "invalid_grant" };
    row.used = true;
    if (!c || c.secret !== form.get("client_secret") || row.clientId !== form.get("client_id")) return { error: "invalid_client" };
    if (row.redirectUri !== form.get("redirect_uri") || row.challenge !== s256(form.get("code_verifier") ?? "")) return { error: "invalid_grant" };
    const iat = Math.floor(now / 1000);
    const head = b64({ alg: "EdDSA", typ: "JWT" });
    const body = b64({ iss: this.issuer, aud: row.clientId, ...row.person, nonce: row.nonce, iat, exp: iat + 300 });
    return { id_token: `${head}.${body}.${sign(null, Buffer.from(`${head}.${body}`), this.keys.privateKey).toString("base64url")}` };
  }
}

// ---- Mama Put's side.
export type Client = { clientId: string; clientSecret: string; redirectUri: string; authUrl: string; issuer: string; publicKey: KeyObject };
export type Pending = { state: string; verifier: string; nonce: string };

// 1. Send the browser to the provider. `pending` goes in a short-lived HttpOnly cookie until the browser comes back.
export function startLogin(cfg: Client): { url: URL; pending: Pending } {
  const pending = { state: random(), verifier: random(), nonce: random() };
  const url = new URL(cfg.authUrl);
  const params = { response_type: "code", client_id: cfg.clientId, redirect_uri: cfg.redirectUri, scope: "openid email",
                   state: pending.state, nonce: pending.nonce, code_challenge: s256(pending.verifier), code_challenge_method: "S256" };
  for (const [k, v] of Object.entries(params)) url.searchParams.set(k, v);
  return { url, pending };
}

// 3. An ID token is believed only if the provider signed it, for this app, recently, in answer to this login.
export function checkIdToken(cfg: Client, idToken: string, nonce: string, now: number): Person | string {
  const [head, body, sig] = idToken.split(".");
  if (unb64(head).alg !== "EdDSA" || !verify(null, Buffer.from(`${head}.${body}`), cfg.publicKey, Buffer.from(sig, "base64url")))
    return "bad signature";
  const c = unb64(body);
  if (c.iss !== cfg.issuer) return "wrong issuer";
  if (c.aud !== cfg.clientId) return "made for another app";
  if (c.exp <= Math.floor(now / 1000)) return "expired";
  if (c.nonce !== nonce) return "not from this login";
  return { sub: c.sub, email: c.email, email_verified: c.email_verified === true };
}

// 2. The browser comes back with a code: check state, swap the code server to server, check the ID token.
export function finishLogin(cfg: Client, provider: FakeProvider, callback: string, pending: Pending | undefined, now: number) {
  const p = new URL(callback).searchParams;
  if (!pending || p.get("state") !== pending.state) return "state doesn't match";
  const res = provider.token(new URLSearchParams({
    grant_type: "authorization_code", code: p.get("code") ?? "", redirect_uri: cfg.redirectUri,
    client_id: cfg.clientId, client_secret: cfg.clientSecret, code_verifier: pending.verifier,
  }), now);
  return "error" in res ? res.error : checkIdToken(cfg, res.id_token, pending.nonce, now);
}
```

The provider signs ID tokens with a private key and publishes the public one, so anyone can check a signature but only the provider can make one. Real providers publish their public keys at a JWKS (JSON web key set) address; here the test hands the key over.

**Done when** `api/oauth.ts` exists.

## Step 2: the whole flow
<!-- bite: f7667eee-d3e8-4292-8b30-3fd57424091d -->

Run the first test. It prints the URL the browser is sent to, the callback it comes back with, and what `finishLogin` returns.

<details><summary>What you should see</summary>

A URL to `id.naija.example/authorize` carrying `client_id`, `redirect_uri`, `state`, `nonce` and `code_challenge`; a callback to `mamaput.example/auth/callback?code=…&state=…`; and Ada: `{"sub":"naija|1001","email":"ada@gmail.example","email_verified":true}`. Mama Put now finds or creates the customer for `naija|1001` and starts a session, exactly as after a password login.

</details>

**Done when** `finishLogin` returned Ada.

## Step 3: state stops login CSRF
<!-- bite: e9c1dbce-fc29-4f72-bcdc-e0036ee552de -->

Tunde starts a login with his own Naija ID account and stops at the callback, without opening it. He sends that link to Ada. Ada's browser opens it. Predict: what happens without the `state` check, and with it?

<details><summary>What you should see</summary>

With it: `state doesn't match`, because the state in Tunde's link is the one from Tunde's browser, not the one in Ada's cookie. Without it, Ada's browser would be logged into **Tunde's** Mama Put account; she'd add her card, save her address, and Tunde would see all of it. That's login CSRF. And with no pending login cookie at all, the callback is refused too.

</details>

**Done when** Tunde's link was refused in Ada's browser.

## Step 4: PKCE, and one use per code
<!-- bite: 524af4f9-555f-4721-b12f-a450e5309d17 -->

A thief gets Ada's code: from a log line, a browser extension, or a malicious app registered for the same link on her phone. The thief builds their own callback with the stolen code. Then, separately, a code that worked once is tried again.

<details><summary>What you should see</summary>

The thief gets `invalid_grant`: they have the code but not Ada's verifier, and Naija ID checks the verifier against the challenge it was given at the start. The code that already worked gets `invalid_grant` the second time. A code is a one-minute, one-use ticket that only its own login can redeem.

</details>

![PKCE: at the start Mama Put keeps a random verifier and sends only its SHA-256 hash, the challenge; at the token endpoint it sends the verifier and the provider checks its hash equals the challenge; a thief with only the code has no verifier and is refused](../../images/bau-pkce.svg)

**Done when** the stolen code was refused.

## Step 5: exact addresses, and the token's claims
<!-- bite: d13cef97-cb7d-4565-be1c-4eb5ad69a926 -->

Start a login whose `redirect_uri` has a trailing slash. Then take an ID token Naija ID made for another app, Chop Chop, and give it to Mama Put's `checkIdToken`; and give it to Chop Chop five minutes later.

<details><summary>What you should see</summary>

The trailing slash: `error: redirect_uri is not registered`. Providers compare redirect addresses as exact strings, so `/callback` and `/callback/` are different; if they didn't, an attacker could have the code sent somewhere nearby that they control.

Chop Chop's token at Mama Put: `made for another app`. If Chop Chop is malicious, it has ID tokens for all its users; without the `aud` check, it could log in to Mama Put as any of them. Five minutes later at Chop Chop itself: `expired`.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py oauth-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** both the slash and the other app's token were refused.

## Single sign-on
<!-- bite: 0099edee-485b-4c97-bd6f-6bbbfcdaa637 -->

**Single sign-on** (SSO) is this flow used inside one company: one login service that every internal app sends people to, so staff log in once a day and every app trusts the same ID tokens. Mama Put's kitchen dashboard, support tool and finance reports would each be a client of one company provider. Big companies often use SAML (security assertion markup language) for the same job, an older XML-based standard. The idea is the same: one place checks who you are, and each app checks the signed answer.

## Your turn
<!-- bite: 13004bdb-b76e-4e1f-b119-217487d0fe23 -->

On your own, without the lab: Mama Put's mobile app wants "Continue with Naija ID" too. It can't keep a client secret, because anything in an app can be read out of it. Which of the checks in this lesson still protect the login, and which part has to change?

<details><summary>What you should see</summary>

The client secret can't protect anything in a mobile app, so the app is registered as a **public client**, with no secret. PKCE becomes the thing that stops a stolen code: the verifier is made fresh on the phone for each login and never leaves it until the swap. `state` and the nonce still work the same way. The redirect goes to an address the app owns (a claimed HTTPS link, not a custom scheme any app could register). After the swap, the app sends the ID token to Mama Put's API, which checks it with `checkIdToken`, including `aud`, before starting a session for the app.

</details>

**Done when** your answer doesn't rely on a secret inside the app.

## Check your understanding
<!-- bite: 36f98226-ab24-4b4c-b60f-40997fa21019 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b6e20d4f" -->
   Why does Mama Put's server swap the code for tokens itself, instead of letting the provider send the tokens to the browser?

   - [ ] browsers can't hold tokens
   - [x] so the tokens never pass through the browser, where they could be seen or stolen, and so the client secret and verifier can be checked
   - [ ] it's faster
   - [ ] the provider doesn't know the browser's address

   <details><summary>Answer</summary>

   The browser only ever holds a one-time code. The old implicit flow sent tokens straight to the browser and is no longer recommended.

   </details>

2. <!-- q: mcq id="47c9a1e3" -->
   A login callback arrives with a `state` that doesn't match the one in the browser's cookie. What's the right response?

   - [ ] continue, since the code is valid
   - [x] refuse the login
   - [ ] ask the provider whether the state is valid
   - [ ] retry with a new state

   <details><summary>Answer</summary>

   A state this browser didn't start means someone else started the login, which is how login CSRF puts you into an attacker's account.

   </details>

3. <!-- q: gap id="e2f85c71" answers="verifier;challenge" -->
   With PKCE, the app keeps a random ___ secret and sends only its hash, the ___, at the start of the login.

   <details><summary>Answer</summary>

   The verifier is shown only at the swap, so a stolen code is useless without it.

   </details>

4. <!-- q: mcq id="9d1a7b38" -->
   An ID token's signature checks out, it was issued by Naija ID 30 seconds ago, and its `aud` is `chop-chop`. Mama Put's client id is `mama-put`. What should Mama Put do?

   - [ ] accept it, because the signature is valid
   - [x] refuse it, because it was made for another app
   - [ ] accept it if the email is verified
   - [ ] ask Chop Chop

   <details><summary>Answer</summary>

   A valid signature only proves Naija ID made it. `aud` says for whom; a token for Chop Chop proves nothing to Mama Put.

   </details>

5. <!-- q: open id="1c58e6b0" -->
   A provider lets you register `https://mamaput.example/` and then accepts any redirect address starting with it. Explain how that could be used to steal a login.

   <details><summary>Answer</summary>

   An attacker starts a login with a redirect address under that prefix that they can influence, such as a page with an open redirect, or a page where user content can load their script, and sends the link to Ada. She logs in at the provider as normal, and her code is delivered to that page, where the attacker reads it from the address. Exact matching means the code can only ever go to the one callback the app registered.

   </details>

## Before moving on
<!-- bite: 460cf830-4da6-4ed5-bab5-3525d214acdf -->

That's the flow as the standard describes it, and it's the same everywhere. Real providers differ in a dozen small ways that each cost a day. [[backend/07-auth/08-oauth-2/index|OAuth 2]] goes through them.

## Related
<!-- bite: 8e9c9a47-5412-47f5-9900-a74ec19ed699 -->

- [[cybersecurity/14-api-security/02-authentication-for-apis|API authentication]]: OAuth and token storage from the attacker's side.
- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS tunnels]]: for providers that need an `https` callback while you develop.
- [[backend/frameworks/express/04-who-can-do-what/025-authentication-2|Express: authentication]] and [[backend/frameworks/net-http/04-who-can-do-what/024-authentication-1|net/http: authentication]]: the same flow in a framework.

## About this lesson
<!-- bite: 878bcdef-6aa6-4c40-a52a-a3d125c27f59 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** advanced. Backend section 07, the first of three lessons on OAuth.
- **Checked (once run):** the lab asserts: the full flow returns Ada's `sub`, email and `email_verified`; Tunde's callback in Ada's browser, and a callback with no pending login, are refused for state; a stolen code without the verifier and a reused code both get `invalid_grant`; a redirect address with a trailing slash is refused; a token for `chop-chop` is refused by Mama Put as "made for another app", and by Chop Chop after 301 seconds as "expired".
- **History:** written on 2026-12-01. The old note "OAuth Provider Integrations" (August 2026) kept its id here, with its "same everywhere" part; the OAuth and single sign-on parts of "Authentication Flows" moved here too. Its provider differences are in OAuth 2 and its account linking in OAuth 3.
