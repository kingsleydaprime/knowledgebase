---
id: 0f5b62c3-ccea-40b3-91dc-53b481afb871
---

# Authentication 2: Sessions and Cookies

**A session is the server remembering that this browser has logged in: at login it hands over a long random id in a cookie, keeps a record of it, and recognises the id on every request until logout or a time limit ends it.**

## What a session is
<!-- bite: 4233a3a0-8ab0-48a0-8393-0d9629c54fbc -->

Ada logs in once, with her password. After that, she taps "my orders" twenty times, and the server can't ask for her password twenty times. HTTP doesn't remember anything between requests, so something on each request has to say "this is Ada again".

A **session** is that something. At login the server makes a long random id, remembers "this id is Ada" in its store, and sends the id back in a cookie. The browser sends the cookie with every request, and the server looks the id up. Delete the record, and that id stops meaning anything, everywhere, at once.

## Before you start
<!-- bite: 25a11ffb-941a-4332-9bd8-0b9660a7f2b7 -->

You should have finished [[backend/07-auth/01-authentication-1/index|Authentication 1]]: you have `api/passwords.ts`, and `logIn` answers "welcome".

After this lesson you will be able to:

1. Explain what a session id is and why it must be long and random.
2. Store sessions so a leaked table can't be used to log in.
3. End sessions by logout, by time, and all at once.
4. Set a session cookie with the flags that protect it, and say what each one stops.

## Where we stopped
<!-- bite: 2c4941b7-2b41-4b6e-ada7-2060ed759039 -->

`logIn` says "welcome", and then forgets Ada at once. Today we add `api/sessions.ts`, which gives her a session at login and checks it on every request.

## Think of it like this
<!-- bite: dcfdb0ef-4364-4c74-baed-17e13bc20254 -->

At the members' club, once the doorman has checked Ada's secret word, he gives her a wristband with a long number on it and writes the number in his book next to her name. For the rest of the night she shows the wristband, not the word.

If wristbands were numbered 1, 2, 3, Bola could get wristband 1001 and draw herself a 1000. So the numbers are long and random: nobody can draw one that's in the book.

When Ada leaves, the doorman crosses her number out. If she's been sitting still for half an hour, he crosses it out anyway. And after a week, every wristband must be swapped for a new one, however busy its owner.

**Where the picture stops working.** A wristband is on a wrist. A cookie can be copied, by malware or by a script on the page, and a copy works exactly as well as the original. That's what the cookie's flags are for.

## Terms used in this lesson
<!-- bite: 23bce65a-6662-4953-820e-310c2cdded69 -->

1. **Session**: This is the server's record that a browser has logged in as someone, until it ends.
2. **Session id**: This is the long random value that names a session. The browser holds it; the server looks it up.
3. **Session store**: This is where the server keeps sessions: a table, or Redis. Every server must use the same one.
4. **Cookie**: This is a small named value the server asks the browser to keep and send back with every request to that site.
5. **Idle timeout**: This ends a session after a stretch with no requests.
6. **Absolute timeout**: This ends a session a fixed time after login, however busy it is.

## Why the id must be random
<!-- bite: 23bdece8-dd1b-4780-ab58-d0381a1fef2f -->

The session id is the only thing on the request that says "Ada". Whoever has it is Ada, as far as the server knows. So two rules follow.

Nobody may be able to guess one: 32 random bytes is 256 bits, more combinations than there are atoms in the observable universe. And nobody who reads the store may be able to use what's there, so the store keeps a hash of the id, the way the customers table keeps a hash of the password. Unlike a password, the id is random and long, so a fast hash is enough; there is nothing to guess.

## Step 1: the session store
<!-- bite: 99afa0b1-60ec-4863-9b40-c5b258aa85a2 -->

Create `api/sessions.ts`:

```ts
import { createHash, randomBytes } from "node:crypto";

// The first way, for comparison: the next number as the session id.
let next = 1000;
export const guessableId = () => String(next++);

export type Session = { customerId: number; createdAt: number; lastSeen: number };
export const IDLE_MS = 30 * 60_000;                 // ends after 30 minutes with no requests
export const ABSOLUTE_MS = 7 * 24 * 60 * 60_000;    // and 7 days after login, however busy
const sha = (s: string) => createHash("sha256").update(s).digest("hex");

// The careful way: 32 random bytes as the id, and the store keeps only a hash of it,
// so someone who reads the sessions table still can't use what they read.
export class Sessions {
  private byHash = new Map<string, Session>();

  start(customerId: number, now: number): string {
    const id = randomBytes(32).toString("base64url");
    this.byHash.set(sha(id), { customerId, createdAt: now, lastSeen: now });
    return id;
  }

  // Who this id belongs to, or null. A session past either limit is deleted on the spot.
  check(id: string | undefined, now: number): number | null {
    const s = id ? this.byHash.get(sha(id)) : undefined;
    if (!s) return null;
    if (now - s.lastSeen > IDLE_MS || now - s.createdAt > ABSOLUTE_MS) {
      this.byHash.delete(sha(id!));
      return null;
    }
    s.lastSeen = now;
    return s.customerId;
  }

  end(id: string) { this.byHash.delete(sha(id)); }
  endAllFor(customerId: number) {
    for (const [h, s] of this.byHash) if (s.customerId === customerId) this.byHash.delete(h);
  }
  storedKeys() { return [...this.byHash.keys()]; }
}

// The cookie that carries the id: page scripts can't read it, it only travels over HTTPS,
// and it isn't sent with requests that other sites start.
export const sessionCookie = (id: string) =>
  `sid=${id}; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=${ABSOLUTE_MS / 1000}`;
export const clearCookie = "sid=; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=0";

export function readCookie(header: string | undefined, name = "sid"): string | undefined {
  for (const part of (header ?? "").split(";")) {
    const [k, ...v] = part.trim().split("=");
    if (k === name) return v.join("=");
  }
}
```

The store is a `Map` here so the lab runs with nothing installed. In production it's a table or Redis, because every copy of the API has to see the same sessions; a `Map` in one server's memory is invisible to the other three.

**Done when** `api/sessions.ts` exists.

## How a request uses it
<!-- bite: 8568e539-6b66-4d64-9a6f-945e7b31b2da -->

At login, `start` makes the id and the response sets the cookie. On every later request, the API reads the cookie, calls `check`, and either knows the customer or answers 401. Logout calls `end` and sends `clearCookie`.

![A session from login to logout: POST /login checks the password and answers Set-Cookie sid; GET /orders sends the cookie and the server looks up the hash of the id to find customer 7; POST /logout deletes the record and clears the cookie; the same cookie afterwards gets 401](../../images/bau-session-flow.svg)

## Step 2: a guessable id
<!-- bite: 54c10d65-8847-4a74-9ea6-c78383e2354f -->

Ada logs in and gets id 1000 from the counter. Bola logs in a moment later and gets 1001. Predict what Bola does next.

<details><summary>What you should see</summary>

She subtracts one and sends `sid=1000`: she is Ada. Any id made from a counter, a timestamp, or the customer's id with a hash of the date, can be worked out by someone who sees a few. Only randomness from `randomBytes` can't.

</details>

**Done when** the test showed Bola's guess landing on Ada's id.

## Step 3: a random id, and a leaked store
<!-- bite: ece5b819-3686-41a4-aff6-ff63d75e2ba2 -->

Start a session for Ada and print the cookie value and the key the store keeps. Then try logging in with the stored key.

<details><summary>What you should see</summary>

The cookie value is 43 characters of base64url, 256 bits. The stored key is a 64-character hex hash, and sending it as a cookie gets `null`: the hash of a hash is not in the store. A copy of the sessions table, from a backup or a debugging dump, logs nobody in.

</details>

**Done when** the stored key failed to log in.

## Step 4: when a session ends
<!-- bite: 19febacd-ddff-4cdd-a1ed-65fa4a882f32 -->

Leave one session quiet for 29 minutes, then 30 more. Use another every 20 minutes for 8 days.

<details><summary>What you should see</summary>

The quiet session answers at 29 minutes and is gone after a further 30: idle timeout. The busy one answers up to exactly day 7.00, and is refused at its next request, at day 7.01: absolute timeout. Without the absolute limit, a stolen cookie kept busy by a script would work forever.

Then the test logs Ada out on her phone (only that session ends; her laptop still works) and changes her password, which calls `endAllFor`: her laptop and tablet end too, and Bola is untouched. A password change ends every session because the reason for changing it is often that someone else has it.

</details>

![Two sessions over 8 days: a quiet one ends 30 minutes after its last request; a busy one with a request every 20 minutes keeps going until it is refused at the 7-day absolute limit](../../images/bau-timeouts.svg)

**Done when** the busy session was refused just after day 7.

## The cookie's four protections
<!-- bite: 0e18b940-34f4-4d5f-a55a-95d389966fa2 -->

The cookie carries the id, so the cookie is what gets attacked. Each flag in `sessionCookie` stops one attack:

1. **`HttpOnly`**: scripts on the page can't read it. A script injected through a comment box (cross-site scripting) can't send Ada's id to its owner.
2. **`Secure`**: it only travels over HTTPS, never in plain text on café Wi-Fi.
3. **`SameSite=Lax`**: when another site makes Ada's browser post to Mama Put, the cookie isn't sent, so the forged request arrives logged out. [[backend/08-cross-cutting/06-security-headers-and-cors-2/index|Security Headers and CORS 2]] showed this stopping a forged order.
4. **`Max-Age`**: the browser drops it after 7 days, matching the absolute timeout.

**Done when** you can say which flag stops which attack.

## Step 5: reading it back
<!-- bite: 5ba7d28b-05e0-442e-be17-c9e667f586fe -->

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py authentication-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

The last test prints the `Set-Cookie` line and reads `sid` out of `theme=dark; sid=abc=; lang=yo`. Predict: why does `readCookie` join the rest of the parts back with `=`?

<details><summary>What you should see</summary>

`Set-Cookie: sid=abc; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=604800`, and `abc=` read back. A value can contain `=` itself (base64 padding does), so splitting on every `=` and keeping only the second part would cut it short.

</details>

**Done when** all five tests pass.

## Your turn
<!-- bite: c13814a8-aa0e-4955-b48f-1b8e36faacc7 -->

On your own, without the lab: Mama Put adds a "log out everywhere" button, and a page listing "your devices" (phone, Chrome on a laptop, last used 2 hours ago) with a "log out" next to each. Change the `Session` record and the store so both work.

<details><summary>What you should see</summary>

"Log out everywhere" is `endAllFor`, already there. The device list needs more on each record: a `userAgent` and maybe an approximate place, saved at `start`, and a public handle for each session that isn't the id itself (a short random `sessionRef`), because the page must never show the real ids. "Log out" on one row calls a new `endByRef(customerId, ref)`, which checks the session belongs to the customer asking. A `listFor(customerId)` returns refs, devices and `lastSeen`. The row for the current session should say "this device", which you know by comparing the request's own session with each row.

</details>

**Done when** your device list shows no session id.

## Check your understanding
<!-- bite: ec942fc0-2ac5-4bcb-9c16-0f292c6a4ea1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9c2a4d71" -->
   Why does the session store keep a hash of each session id rather than the id?

   - [ ] hashes take less space
   - [x] so a leaked copy of the store can't be used to log in as anyone
   - [ ] so the session expires on time
   - [ ] the cookie can only hold hashes

   <details><summary>Answer</summary>

   The id is what proves who you are, so a store full of ids is a store full of logins. A store of hashes isn't.

   </details>

2. <!-- q: mcq id="31f6b8e0" -->
   A session's idle timeout is 30 minutes and its absolute timeout is 7 days. Ada logs in on Monday at 09:00 and makes a request every 10 minutes, day and night. When is she first refused?

   - [ ] Monday at 09:30
   - [ ] never, because she's never idle
   - [x] just after the following Monday at 09:00
   - [ ] after 30 days

   <details><summary>Answer</summary>

   She's never idle for 30 minutes, so only the absolute limit applies: 7 days after login.

   </details>

3. <!-- q: gap id="d84e1a2c" answers="HttpOnly;Secure;SameSite" -->
   The ___ flag stops page scripts reading a cookie, the ___ flag keeps it off plain HTTP, and the ___ flag stops other sites' requests carrying it.

   <details><summary>Answer</summary>

   `HttpOnly`, `Secure`, `SameSite`.

   </details>

4. <!-- q: exact id="6fa0e93b" answer="43" -->
   A session id is 32 random bytes written in base64url without padding. Base64 writes every 3 bytes as 4 characters, and a final 2 bytes as 3 characters. How many characters long is the cookie value?

   <details><summary>Answer</summary>

   43. 32 bytes is 10 groups of 3 (30 bytes, 40 characters) and 2 left over (3 characters).

   </details>

5. <!-- q: open id="b5c7f210" -->
   Ada changes her password because she thinks someone saw her type it. Her sessions on two other devices stay logged in. Explain why that's a bug, and what the password change should do.

   <details><summary>Answer</summary>

   If someone learned the password, they may already have logged in with it, and their session is one of those "other devices". Changing the password stops new logins but leaves their session working until it times out, up to 7 days. The change should end every session Ada has (`endAllFor`), then start a fresh one for the device she changed it on, so she isn't logged out herself.

   </details>

## Before moving on
<!-- bite: 9924e876-c520-4094-a541-ead1f8820234 -->

Sessions need a store that every server checks on every request. There's another way, where the server checks a signature instead of looking anything up. [[backend/07-auth/03-authentication-3/index|Authentication 3]] builds signed tokens, and shows what you give up for that.

## Related
<!-- bite: c881b9c2-07bb-4f66-86e6-e5eec7c33ba3 -->

- [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]]: testing that logout, password changes and deleted accounts end sessions.
- [[backend/08-cross-cutting/06-security-headers-and-cors-2/index|Security Headers and CORS 2]]: `SameSite` and CSRF tokens against forged requests.
- [[backend/09-caching/index|09. Caching]]: Redis, where sessions usually live.

## About this lesson
<!-- bite: 65d68dd4-8401-4ec8-9aca-6932dbc38b80 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 07, the second of four lessons on authentication.
- **Checked (once run):** the lab asserts: Bola's id minus one is Ada's; the random id is 32 bytes and the stored key doesn't log in; a quiet session is alive at 29 minutes and refused 30 minutes later; a session used every 20 minutes is refused just past 7 days; logout ends one session, a password change ends all of Ada's and none of Bola's; the cookie has its four flags and `sid=abc=` reads back whole.
- **History:** written on 2026-12-01 from the "Session-based authentication" part of the August 2026 note "Authentication Flows".
