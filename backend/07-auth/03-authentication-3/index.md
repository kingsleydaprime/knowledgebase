---
id: 93556df5-a4b4-4932-8e22-56a8ff22d81f
---

# Authentication 3: Signed Tokens

**A signed token carries the customer's identity inside it, sealed with a signature only the server can make, so any server can check it without looking anything up; the price is that a token can't be taken back before it expires.**

## What a signed token is
<!-- bite: e1621671-f3d3-47e0-b7a2-7f451dfda547 -->

A session id means nothing by itself: the server has to look it up. A **signed token** is the opposite. It says, in plain readable JSON, "this is customer 7, a customer, until 09:15", and it carries a **signature** made from that text and a secret key only the server has. Any server with the key can check the signature and believe the text, without asking a store.

The common format is the **JWT** (JSON web token): three base64url parts joined by dots, `header.payload.signature`. This lesson builds one with Node's `node:crypto`, so nothing about it is hidden, then breaks it in the three ways real systems have.

## Before you start
<!-- bite: 3f0407bf-b829-4919-a72a-a990d27cae56 -->

You should have finished [[backend/07-auth/02-authentication-2/index|Authentication 2]]: you have `api/sessions.ts`, and you know why a session ends at logout.

After this lesson you will be able to:

1. Build and check a signed token, and say what each of its three parts is.
2. Explain why a token's payload is readable by anyone.
3. Stop the `alg: none` forgery by choosing the algorithm on the server.
4. Pair short access tokens with refresh tokens that rotate, and catch a stolen one.

## Where we stopped
<!-- bite: 20446f9b-8912-4b3a-8858-ff7583c2ca70 -->

Ada logs in and gets a session cookie. That works well for Mama Put's website. But the delivery riders' app talks to four services, and each one looking up a shared session store on every request is slow. Today we add `api/tokens.ts`.

## Think of it like this
<!-- bite: 43e89996-80f2-4a2c-873b-fd5bea1c91f2 -->

Instead of writing Ada's wristband number in a book, the doorman writes on the wristband itself: "Ada, member, until 9:15", and stamps it with a stamp only he owns. Any doorman at any branch who knows the stamp can let Ada in without phoning head office.

Anyone can read the writing, so nothing secret goes on it. If Bola rubs out "member" and writes "manager", the stamp no longer matches the words, and she's turned away.

The catch: if Ada loses the wristband, nobody can cancel it. Whoever finds it gets in until 9:15. So the wristbands are made to last only 15 minutes, and Ada carries a second ticket, kept at the front desk's list, that she swaps for a new wristband when hers runs out.

**Where the picture stops working.** A real stamp is hard to copy. A token's signature is just text: what protects it is that nobody can make a new valid one without the key, and that the checker never lets the token say "I don't need a stamp".

## Terms used in this lesson
<!-- bite: 5729f0f6-0886-46b8-b659-f3190ed8b66b -->

1. **Signed token**: This is a token that carries its own claims and a signature over them.
2. **Claims**: These are the facts inside the token: `sub` (subject, who it's about), `role`, `iat` (issued at) and `exp` (expires), times in whole seconds since 1970.
3. **Signature**: This is a value computed from the header, the payload and a secret key. Change one character of either and it no longer matches.
4. **HMAC (hash-based message authentication code)**: This is the signature method here: a hash mixed with a secret key. `HS256` in the header means HMAC with SHA-256.
5. **Access token**: This is a short-lived token sent with every request, here for 15 minutes.
6. **Refresh token**: This is a long-lived, stored token used only to get a new access token.

## Step 1: tokens by hand
<!-- bite: 29530432-d357-4219-9979-771dba24aa40 -->

Create `api/tokens.ts`:

```ts
import { createHash, createHmac, randomBytes, timingSafeEqual } from "node:crypto";

export type Claims = { sub: string; role: string; iat: number; exp: number };
const b64 = (o: object) => Buffer.from(JSON.stringify(o)).toString("base64url");
const unb64 = (s: string) => JSON.parse(Buffer.from(s, "base64url").toString());
const mac = (data: string, key: string) => createHmac("sha256", key).update(data).digest("base64url");
const secs = (ms: number) => Math.floor(ms / 1000);

// A token is three parts: header.payload.signature. The signature covers the first two.
export function issue(sub: string, role: string, key: string, now: number, ttlSec = 15 * 60): string {
  const head = b64({ alg: "HS256", typ: "JWT" });
  const body = b64({ sub, role, iat: secs(now), exp: secs(now) + ttlSec });
  return `${head}.${body}.${mac(`${head}.${body}`, key)}`;
}

// Anyone can read a token: the payload is only encoded, not encrypted.
export const peek = (token: string) => unb64(token.split(".")[1]);

// The trusting verifier lets the token say how it was signed, including "not at all".
export function verifyTrusting(token: string, key: string): Claims | null {
  const [head, body, sig] = token.split(".");
  if (unb64(head).alg === "none") return unb64(body);
  return mac(`${head}.${body}`, key) === sig ? unb64(body) : null;
}

// The careful verifier: it decides the algorithm, compares in constant time, and checks expiry.
export function verify(token: string, key: string, now: number): Claims | null {
  try {
    const [head, body, sig, extra] = token.split(".");
    if (extra !== undefined || unb64(head).alg !== "HS256") return null;
    const want = Buffer.from(mac(`${head}.${body}`, key)), got = Buffer.from(sig ?? "");
    if (got.length !== want.length || !timingSafeEqual(got, want)) return null;
    const c: Claims = unb64(body);
    return typeof c.exp === "number" && c.exp > secs(now) ? c : null;
  } catch {
    return null;   // not base64url, not JSON: not a token
  }
}

// Refresh tokens: long-lived, random, stored as hashes, and each one works once.
// A refresh token used a second time was copied, so every token in its family is ended.
type Row = { sub: string; family: string; used: boolean; exp: number };
const sha = (s: string) => createHash("sha256").update(s).digest("hex");

export class RefreshTokens {
  private rows = new Map<string, Row>();
  issue(sub: string, now: number, family = randomBytes(8).toString("hex")): string {
    const token = randomBytes(32).toString("base64url");
    this.rows.set(sha(token), { sub, family, used: false, exp: now + 30 * 24 * 3600_000 });
    return token;
  }
  use(token: string, now: number): { sub: string; next: string } | "reused" | null {
    const row = this.rows.get(sha(token));
    if (!row || row.exp <= now) return null;
    if (row.used) {
      for (const [h, r] of this.rows) if (r.family === row.family) this.rows.delete(h);
      return "reused";
    }
    row.used = true;
    return { sub: row.sub, next: this.issue(row.sub, now, row.family) };
  }
}
```

In a real API you'd use a library such as `jose` and never write `verify` yourself. We write it once so you can see what the library must do, and what to check it's set to do.

**Done when** `api/tokens.ts` exists.

## Seeing the three parts
<!-- bite: f8467050-2c8b-43c9-927d-a01dce104c6e -->

![A JWT split into its three parts: the header says alg HS256 and typ JWT; the payload says sub 7, role customer, iat and exp; the signature is HMAC-SHA256 of the first two parts with the server's key. The first two parts are only base64url-encoded, so anyone can read them](../../images/bau-jwt-parts.svg)

## Step 2: reading and tampering
<!-- bite: 4fa3a9cb-e172-42a6-b320-65d5b48dc044 -->

Issue a token for Ada and call `peek` on it, with no key. Then swap the payload for one that says `"role": "admin"`, keep the old signature, and verify it.

<details><summary>What you should see</summary>

`peek` prints `{"sub":"7","role":"customer","iat":…,"exp":…}`: anyone holding the token can read it, so never put anything private in one, such as an address or a phone number. The forged admin token is refused: the signature was made over the old payload, and nobody can make one over the new payload without the key. A token signed with another key is refused too.

</details>

**Done when** the forged admin token was refused.

## Step 3: alg none
<!-- bite: 34b8fc34-21f5-4942-a17c-8f534cef4a46 -->

The header says which algorithm signed the token. The JWT standard includes `none`, meaning "not signed". Make a token with header `{"alg":"none"}`, payload `"role": "admin"`, and an empty signature. Predict what each verifier does.

<details><summary>What you should see</summary>

`verifyTrusting` returns the admin claims: it let the token decide how to check the token. `verify` refuses, because it only accepts `HS256`, chosen by the server. Real libraries have shipped with exactly this bug, and a close cousin: a server that accepts both HMAC and public-key tokens can be fed an HMAC token signed with its own public key. The rule for both: **the server picks the algorithm; the header doesn't**. With a library, that means always passing the allowed algorithms, such as `algorithms: ["HS256"]`.

</details>

**Done when** the careful verifier refused the unsigned token.

## Step 4: a token can't be taken back
<!-- bite: 64396b56-83ac-41ff-91a3-0c351fc1123c -->

Issue a token at 09:00, then "log out" at 09:01. Check the token at minutes 2, 14 and 15.

<details><summary>What you should see</summary>

Accepted, accepted, refused. Logging out deleted nothing, because there was nothing stored to delete: the token is valid until `exp`, whoever holds it. That's the price of not looking anything up. It's why access tokens are short (15 minutes, not 30 days), and why a server that must cut someone off at once, such as a fired employee or a stolen phone, needs either a short list of revoked token ids it does look up, or sessions.

</details>

![The same logout at minute 1 for a session and for a token: the session is refused from minute 2; the token is still accepted at minutes 2 and 14 and refused only at minute 15 when it expires](../../images/bau-revoke.svg)

**Done when** the token was still accepted at minute 14.

## Step 5: refresh tokens that rotate
<!-- bite: 318b2442-5f8a-47db-a9a3-19c0aee1e3f0 -->

A 15-minute token means Ada would log in every 15 minutes. Instead, at login she gets two: the access token, and a **refresh token** that's random, stored as a hash like a session, and lasts 30 days. When the access token expires, the app sends the refresh token and gets a new pair. Each refresh token works once.

Ada refreshes with `r1` and gets `r2`. Then a thief who copied `r1` earlier tries it. What should happen to Ada's `r2`?

<details><summary>What you should see</summary>

The thief gets `reused`, and Ada's `r2` is then refused too. The server can't tell which of the two is the thief, only that a used token came back, so it ends the whole family and both must log in again. Ada can; the thief can't, without her password.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py authentication-3/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** replaying `r1` ended `r2`.

## Sessions or tokens
<!-- bite: b36d1280-3189-4317-9049-b3ecc28ad203 -->

Both work. The choice is a lookup on every request against being able to cut someone off at once.

1. **A website talking to its own API**: sessions. One store lookup is cheap, logout really logs out, and the cookie's flags protect the id.
2. **Services calling each other, or one login used by many APIs**: short signed tokens, checked without a call to the login service, with refresh tokens for the long part.
3. **Where to keep a token in a browser**: in an `HttpOnly` cookie, not `localStorage`, where any injected script can read it.

![Sessions and tokens compared: sessions need a store lookup on every request and end at once on logout; tokens are checked with the key alone and keep working until they expire; each lists where it fits](../../images/bau-sessions-vs-tokens.svg)

## Your turn
<!-- bite: 3c528ff4-7ba4-476d-a5d2-6de6d066a6d2 -->

On your own, without the lab: Mama Put fires a support agent at 14:00. Their access token was issued at 13:55 and lasts 15 minutes; their refresh token lasts 30 days. List everything that has to happen so they can do nothing after 14:00, and say how long each part takes to take effect.

<details><summary>What you should see</summary>

Delete (or mark revoked) every refresh token for that user: from 14:00, they can't get a new access token. The access token still works until 14:10 on its own. To close those 10 minutes, keep a small "revoked until" record, such as `user 31: tokens issued before 14:00 are refused`, checked on every request; it's a lookup, but on a tiny table that's only needed until the longest access token has expired, here 15 minutes. Also mark the account disabled, so a new login fails. Afterwards, an admin token should never be the only thing protecting admin actions: re-check the role in the database for anything that matters, such as refunds.

</details>

**Done when** your plan leaves no window, or says exactly how long the window is.

## Check your understanding
<!-- bite: 5389853f-a973-4958-a91d-728909242f02 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2b8f5d17" -->
   A signed token's payload says `"role": "customer"`. Who can read it?

   - [ ] only the server, because it's signed
   - [x] anyone who has the token, because the payload is only encoded
   - [ ] only the browser that logged in
   - [ ] nobody, because it's hashed

   <details><summary>Answer</summary>

   Signing proves the text wasn't changed; it doesn't hide it. Base64url is an encoding anyone can undo.

   </details>

2. <!-- q: mcq id="e61c3a09" -->
   A verifier reads the token's header to decide how to check the signature. An attacker sends a token with `"alg": "none"` and an empty signature. What is the fix?

   - [ ] reject tokens with empty signatures only
   - [x] have the server decide which algorithm it accepts, and refuse everything else
   - [ ] encrypt the header
   - [ ] make tokens expire sooner

   <details><summary>Answer</summary>

   The header is written by whoever made the token, so it can't be trusted to say how to check the token. Pin the algorithm on the server.

   </details>

3. <!-- q: exact id="4d90e7b2" answer="12" -->
   An access token is issued at 10:00:00 and lasts 15 minutes. The customer logs out at 10:03:00. For how many more whole minutes does the token still work?

   <details><summary>Answer</summary>

   12. Logging out deletes nothing for a token; it works until 10:15:00, which is 12 minutes after 10:03:00.

   </details>

4. <!-- q: mcq id="a3f70c58" -->
   Refresh token `r5` is used and replaced by `r6`. Later, `r5` arrives again. What should the server do?

   - [ ] issue a new pair, since `r5` was valid once
   - [ ] refuse `r5` but keep `r6` working
   - [x] refuse it and end every token in that family, including `r6`
   - [ ] ignore it

   <details><summary>Answer</summary>

   A used refresh token coming back means it was copied. The server can't tell which holder is genuine, so it ends the family and makes the real user log in again.

   </details>

5. <!-- q: open id="58c2e1d4" -->
   A teammate says "JWTs are more secure than sessions because they're signed." Explain what's wrong with that, and give one thing sessions do better.

   <details><summary>Answer</summary>

   Signing isn't extra security over a session; it's a way of avoiding a lookup. A random session id can't be forged either. Tokens are readable, so they can leak data; they need the algorithm pinned or they can be forged; and they can't be revoked before they expire. Sessions end the moment you delete them, at logout, on a password change, or when someone is fired. Tokens are a good choice when avoiding the lookup matters, between services, not because they're safer.

   </details>

## Before moving on
<!-- bite: fbc6edd3-99e2-4162-a5b1-d80a9df6c595 -->

Customers log in with passwords and get sessions or tokens. But some callers aren't people: a partner restaurant's till that posts orders, a delivery company's server. [[backend/07-auth/04-authentication-4/index|Authentication 4]] gives them API keys.

## Related
<!-- bite: f6840a07-4f1f-41ac-96ea-7b5f57bae468 -->

- [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]]: a signed token surviving logout, tested.
- [[cybersecurity/14-api-security/02-authentication-for-apis|API authentication]]: the full list of JWT pitfalls.
- [[backend/frameworks/cross-language-recipes|Cross-language recipes]]: verifying a token with the algorithm pinned, in six languages.

## About this lesson
<!-- bite: 0e58f8a0-b873-4139-aa4b-4774ec211fc6 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 07, the third of four lessons on authentication.
- **Checked (once run):** the lab asserts: a token has three parts and `peek` reads `sub`, `role`, `iat` and `exp` with no key; a payload changed to admin, or a token signed with another key, is refused; an `alg: none` admin token is accepted by `verifyTrusting` and refused by `verify`; a token issued at 09:00 is accepted at minute 14 and refused at minute 15, and garbage is refused; replaying a used refresh token returns `reused` and ends the next one. The library-bug history is from published advisories, not from the lab.
- **History:** written on 2026-12-01 from the "Token-based authentication (JWT)", "Choosing between session-based and token-based" and "Gotchas" parts of the August 2026 note "Authentication Flows".
