---
id: ceee6dd2-af3e-46b1-b071-32042e85b402
---

# Authentication 4: API Keys for Machine Callers

**An API key is a long random secret given to a program, not a person, which it sends with every request; the server stores only a hash of it, limits what it may do, and can rotate or revoke it without anyone typing a password.**

## What an API key is
<!-- bite: 8ff45c48-47d8-44dd-b7b1-1832585b07ea -->

Buka Express, a restaurant chain, wants its tills to send orders straight into Mama Put. A till can't type a password or click "Log in with Google". It needs one secret, set once in its config, that it sends on every request: an **API key**.

A key identifies a calling program, here "Buka Express", rather than a person, and it doesn't expire by itself. That makes it simple, and it makes a leaked key dangerous: it keeps working until someone notices. Everything in this lesson is about limiting that damage.

## Before you start
<!-- bite: f9e4acea-ad5a-4c09-af79-14c30d116fac -->

You should have finished [[backend/07-auth/03-authentication-3/index|Authentication 3]]: you have `api/tokens.ts`, and you know why a token that can't be taken back is a risk.

After this lesson you will be able to:

1. Make API keys that can be found if leaked and can't be used if the database leaks.
2. Tell 401 from 403 for a key, and limit a key to what it needs.
3. Rotate a key without breaking the caller, and revoke one at once.
4. Say when a key is the right tool and when OAuth's client credentials are better.

## Where we stopped
<!-- bite: 74c3e6a8-6995-40e6-a285-be3ac5dc002c -->

People log in with passwords and get sessions or tokens. Today we add `api/apikeys.ts`, so partner programs can call the API too.

## Think of it like this
<!-- bite: a3542c54-e881-4b92-b32f-3289f9125714 -->

Buka Express sends a delivery van to Mama Put's back door every morning. The van doesn't have a member's wristband; it has a key to the back door, cut just for Buka Express.

Mama Put doesn't keep a copy of the key, only a mould that tells whether a key fits. The key has "Buka" stamped on it, so if it's found in the street, everyone knows whose it is. It only opens the back door, not the office. And when Buka Express gets a new key, the old one keeps working until tomorrow, so the van isn't locked out halfway through the morning.

**Where the picture stops working.** A metal key is hard to copy by looking at it. An API key is text: one screenshot, one log line, one commit to a public repository, and it's copied perfectly.

## Terms used in this lesson
<!-- bite: 23a13926-384d-4cf4-af48-135c968b5ffa -->

1. **API key**: This is a long random secret that identifies a calling program, sent with every request.
2. **Scope**: This is one thing a key is allowed to do, such as `orders:write`. A key holds a list of them.
3. **Rotation**: This is replacing a key with a new one, with a short overlap so the caller can switch.
4. **Revocation**: This is making a key stop working at once.
5. **Secret scanning**: This is a service, such as GitHub's, that searches public code for strings shaped like known keys and tells the key's issuer.
6. **Client credentials**: This is OAuth's version of a key: a program swaps its id and secret for a short-lived token.

## A key's three parts
<!-- bite: 5f688c98-eafd-486e-83b9-7d5df3fa1205 -->

The key we'll make looks like `mp_live_3f9a1c27_` followed by 43 random characters. Each part has a job:

1. **`mp_live_`**: says whose key it is and that it's for production. Someone who finds it in a log knows what it is, and secret scanners can recognise it.
2. **`3f9a1c27`**: the key's id. It finds the row without searching every hash, and it can be shown in a dashboard safely.
3. **The rest**: 32 random bytes, the actual secret.

The database stores the id and a SHA-256 hash of the whole key. Passwords needed a slow hash because people choose guessable ones; 256 random bits can't be guessed, so a fast hash is enough.

![An API key split into its three parts: the prefix mp_live_ that says whose it is, the 8-character id that finds the row, and 43 characters of secret; the database row holds the id, owner, scopes and a hash, never the key](../../images/bau-api-key.svg)

## Step 1: keys
<!-- bite: a6798ff6-7eec-4647-b281-76104a84835e -->

Create `api/apikeys.ts`:

```ts
import { createHash, randomBytes, timingSafeEqual } from "node:crypto";

export type KeyRow = {
  id: string; owner: string; scopes: string[]; hash: string;
  createdAt: number; expiresAt: number | null; lastUsed: number | null;
};
const sha = (s: string) => Buffer.from(createHash("sha256").update(s).digest("hex"));

// A key looks like mp_live_3f9a1c27_<43 random characters>. The prefix says whose key it is
// to anyone who finds it (and to secret scanners); the id finds the row; only a hash of the key is kept.
export function createKey(rows: Map<string, KeyRow>, owner: string, scopes: string[], now: number) {
  const id = randomBytes(4).toString("hex");
  const key = `mp_live_${id}_${randomBytes(32).toString("base64url")}`;
  rows.set(id, { id, owner, scopes, hash: sha(key).toString(), createdAt: now, expiresAt: null, lastUsed: null });
  return key;   // shown to the partner once; never stored, never shown again
}

export type Check = { ok: true; owner: string } | { ok: false; status: 401 | 403; reason: string };

export function checkKey(rows: Map<string, KeyRow>, header: string | undefined, scope: string, now: number): Check {
  const key = header?.startsWith("Bearer ") ? header.slice(7) : "";
  const row = rows.get(key.split("_")[2] ?? "");
  if (!row || !timingSafeEqual(sha(key), Buffer.from(row.hash))) return { ok: false, status: 401, reason: "unknown key" };
  if (row.expiresAt !== null && now >= row.expiresAt) return { ok: false, status: 401, reason: "key expired" };
  if (!row.scopes.includes(scope)) return { ok: false, status: 403, reason: `key lacks ${scope}` };
  row.lastUsed = now;
  return { ok: true, owner: row.owner };
}

// Rotating: the new key works at once, and the old one keeps working for a day, so the partner can switch over.
export function rotate(rows: Map<string, KeyRow>, oldId: string, now: number, overlapMs = 24 * 3600_000) {
  const old = rows.get(oldId)!;
  old.expiresAt = now + overlapMs;
  return createKey(rows, old.owner, old.scopes, now);
}

export const revoke = (rows: Map<string, KeyRow>, id: string, now: number) => { rows.get(id)!.expiresAt = now; };
```

**Done when** `api/apikeys.ts` exists.

## Step 2: shown once
<!-- bite: d4a4caa8-5edb-4abf-b665-9011a26d9c4e -->

Make a key for Buka Express with the scope `orders:write`. Print the key, then the stored row.

<details><summary>What you should see</summary>

A 60-character key starting `mp_live_`, and a row with the id, the owner, the scopes, a hash, and no secret anywhere in it. This is why dashboards say "copy this now, you won't see it again": the server truly can't show it again. If Buka Express loses it, the answer is a new key, not a lookup.

</details>

**Done when** the row held no part of the secret.

## Step 3: 401 or 403
<!-- bite: df380e52-1f4d-4e98-b321-ddc302a1058f -->

Call `checkKey` four ways: no header, the key with one character changed, the right key asking for `menu:write`, and the right key asking for `orders:write`.

<details><summary>What you should see</summary>

401, 401, 403, then ok. **401** means "I don't know who you are": no key, a wrong key, an expired one. **403** means "I know who you are, and you may not do this": Buka Express is real, but its key can only write orders, not change Mama Put's menu.

Scopes are the principle of least privilege for programs: a till that only posts orders gets a key that only posts orders, so a till that's hacked can't do anything else. The successful call also sets `lastUsed`, which tells you later which keys are dead and safe to delete.

</details>

**Done when** you got 401, 401, 403, 200.

## Step 4: rotate and revoke
<!-- bite: 6faa13f0-50b4-4f94-be05-f82787f150e6 -->

Rotate Buka Express's key at hour 1. Check both keys at hour 2 and at hour 26. Then revoke a key and check it straight away.

<details><summary>What you should see</summary>

At hour 2 both work; at hour 26 only the new one does. The 24-hour overlap lets Buka Express deploy the new key to all its tills without a moment where orders fail. Revoking is for when the key has leaked: no overlap, refused at once, `401 key expired`.

</details>

![Rotating a key at hour 1: the old key works until hour 25 and the new key works from hour 1, so for 24 hours both work; a revoked key stops at the moment it is revoked](../../images/bau-rotation.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py authentication-4/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the old key was refused at hour 26 and the new one wasn't.

## Keys or client credentials
<!-- bite: 8a11f052-3e48-4f91-b926-676cc8444d95 -->

A key never expires by itself, so a leak lasts until someone notices. **Client credentials** fix that: the program has an id and a secret, swaps them at a token endpoint for an access token that lasts minutes, and sends the token instead. The secret crosses the wire once an hour, not on every request. Use it when you call a provider that offers it, or when many services must trust one login service.

For a single partner calling your API, a scoped, rotatable key is simpler and usually enough. Never put either in a mobile app or a web page: anything shipped to a phone can be read out of it.

**Done when** you can say which one you'd give Buka Express, and why.

## Your turn
<!-- bite: 15490982-a28d-4a21-b0cf-19e2745a6c40 -->

On your own, without the lab: Buka Express's developer pastes the key into a public GitHub repository at 09:00. GitHub's secret scanning spots the `mp_live_` prefix and tells Mama Put at 09:02. Write the steps Mama Put's server should take automatically, and what it should tell Buka Express.

<details><summary>What you should see</summary>

Find the row by the id in the key, revoke it at once (no overlap, because it's public), and create a new key with the same scopes. Look at what the key did between 09:00 and now: requests by that key id, from which addresses; anything unusual, such as orders from an address that isn't a Buka till, should be flagged. Tell Buka Express the key was revoked, where it was found, that a new key is waiting in their dashboard (shown once), and which recent requests looked odd. Because the old key can't be shown, nobody needs to send keys by email.

</details>

**Done when** your steps revoke the key without waiting for a person.

## Check your understanding
<!-- bite: 2c83b2b7-f00b-4e55-b4e3-4a68263f69b3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7e3b9a14" -->
   Why is a fast hash such as SHA-256 fine for storing API keys, when passwords need a slow one?

   - [ ] API keys are less important than passwords
   - [x] a key is 256 random bits, so there's nothing to guess; passwords are chosen by people and can be guessed
   - [ ] API keys are encrypted first
   - [ ] SHA-256 is slow enough already

   <details><summary>Answer</summary>

   Slow hashing only helps against guessing. A random 256-bit key has too many possibilities to try, however fast each try is.

   </details>

2. <!-- q: exact id="c09d4f62" answer="403" -->
   A key with scopes `orders:read` and `orders:write` calls `PUT /menu/jollof`, which needs `menu:write`. What status code should the API return?

   <details><summary>Answer</summary>

   403. The key is valid, so the API knows who's calling; the caller just isn't allowed to do this.

   </details>

3. <!-- q: mcq id="b14e6c80" -->
   What's the point of the `mp_live_` prefix on every key?

   - [ ] it makes the key harder to guess
   - [ ] the server needs it to check the hash
   - [x] anyone who finds the key, including secret scanners, can tell what it is and whose it is
   - [ ] it encrypts the key

   <details><summary>Answer</summary>

   A recognisable prefix lets leaks be found automatically. It adds nothing to the secret part, which is what keeps the key safe.

   </details>

4. <!-- q: exact id="f2a8d153" answer="19" -->
   A key is rotated at 06:00 on Monday with a 19-hour overlap, so the old key is refused from 01:00 on Tuesday. The old key is checked once an hour, on the hour, starting at 06:00 Monday. How many of those checks does it pass, counting the one at 06:00?

   <details><summary>Answer</summary>

   19. The checks at 06:00, 07:00 and so on up to 00:00 pass; that's one check for each of the 19 hours. The check at 01:00 Tuesday is refused.

   </details>

5. <!-- q: open id="e8c5b297" -->
   A developer puts Mama Put's API key in the delivery app so the app can call the orders API. Explain why that's a problem and what to do instead.

   <details><summary>Answer</summary>

   Everything in an app on a phone can be read by anyone who downloads it, so the key is effectively public: anyone can call the API as the app, with all its scopes. Keys are for servers that can keep a secret. The app should log the rider in (a session or short tokens tied to that rider), so each request carries the rider's own identity and can be limited and revoked per rider.

   </details>

## Before moving on
<!-- bite: 33552a1f-cc30-497d-af1f-95d9f6922237 -->

Every caller can now prove who it is: customers, riders, partners. That's authentication done. The next question is what each of them may do. [[backend/07-auth/05-authorization-1/index|Authorization 1]] starts with roles, and the most common bug in real APIs.

## Related
<!-- bite: bed15fb6-e43e-4cbb-aed5-c6ecaac41dc7 -->

- [[backend/08-cross-cutting/03-configuration-and-secrets/index|Configuration and Secrets]]: where a partner keeps the key, and what to do when one leaks.
- [[backend/03-api-engineering/07-rate-limiting-2/index|Rate Limiting 2]]: limiting each key, not just each address.
- [[devops/06-secret-management/index|Secret management]]: secret stores and rotation at scale.

## About this lesson
<!-- bite: a7c723f9-bcb7-4eb0-9d2c-67774fa74c31 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 07, the last of four lessons on authentication.
- **Checked (once run):** the lab asserts: the key matches `mp_live_` + 8 hex + `_` + 43 base64url characters and the stored row holds none of the secret; no header and a changed key get 401, the right key without the scope gets 403, the right key with it succeeds and sets `lastUsed`; after rotation at hour 1 both keys work at hour 2 and only the new one at hour 26; a revoked key is refused at once.
- **History:** written on 2026-12-01 from the "API keys" and "Single Sign-On" parts of the August 2026 note "Authentication Flows"; single sign-on itself is in [[backend/07-auth/07-oauth-1/index|OAuth 1]].
