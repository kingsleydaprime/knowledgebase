---
id: 73bec3e7-a2ef-4496-8c21-d634126ac982
---

# Breaking It: Accounts 2, Sessions That Should End

**A session is only as safe as the moments it should stop working: a page opened while signed out, the back button after logging out, a copied cookie after logout, a password change, a deleted account; each must end access straight away, and a signed token that the server can't take back ends none of them.**

## What can go wrong with sessions
<!-- bite: 1ab3d013-872e-4f3a-b8c2-c6aa7a4b9033 -->

[[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]] got customers logged in safely. A login creates a **session**: proof, carried in a cookie, that this browser is Ada. Everything a session can still do after it should have ended is a way in.

Five moments matter. **Signed out**: a protected page requested with no session must not show anything. **Back button after logout**: the browser may show the account page from its own cache. **After logout**: a copy of the cookie (from a shared computer, a stolen laptop, malware) must stop working. **After a password change**: other devices' sessions should end, because the old password may have leaked. **After deleting the account**: nothing should work. This lesson tests all five against two ways of keeping sessions: a **signed token** the server doesn't store, and **stored sessions** in a table.

## Before you start
<!-- bite: 80f78e60-ed8a-4bdb-99f7-f1a3c5afff79 -->

You should have finished [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|Breaking It: Accounts 1]].

After this lesson you will be able to:

1. Answer signed-out requests correctly for browsers and for API clients.
2. Stop the back button showing a private page after logout.
3. Explain why a signed token can't be logged out, and when stored sessions are needed.
4. End sessions on password change and account deletion, and test it.

## Where we stopped
<!-- bite: fb5be00f-b179-4360-b6fd-0150b27001e3 -->

`accounts.ts` checks passwords and issues reset links. Today `sessions.sql` adds a `sessions` table that cascades from customers, and `sessions.ts` is an accounts API that can keep sessions either way, with `/login`, `/account`, `/logout`, `/password` and `DELETE /account`.

## Think of it like this
<!-- bite: 06eb67c2-5d96-462d-9a95-b221814f1278 -->

Ada has a wristband that lets her into the members' room. When she leaves, the doorman should cut it off. With the first kind of wristband, the doorman can't: it's a printed band that says "Ada, valid until Sunday", and anyone wearing a copy gets in until Sunday. With the second kind, the doorman keeps a list, and crossing Ada off the list stops every copy at once.

When Ada changes her secret word, the doorman crosses off all her other wristbands. When she cancels her membership, all of them.

And the members' room has a window. After Ada leaves, anyone walking past can still see the last thing on her table, unless she draws the curtain: the page the browser kept.

**Where the picture stops working.** The doorman checking a list for every visitor takes time. Stored sessions cost a database lookup per request, which a cache can make cheap.

## Terms used in this lesson
<!-- bite: 0536f940-f819-43f9-a770-011bab6f68d9 -->

1. **Session**: This is the server's record that a browser has logged in, referred to by a cookie.
2. **Signed token**: This is a token holding the customer id and an expiry, with a signature so it can't be forged, such as a JWT. The server stores nothing.
3. **Stored session**: This is a random id whose meaning lives in a server-side table, so deleting the row ends the session.
4. **Revocation**: This is ending a session before it would expire.
5. **`Cache-Control: no-store`**: This is a header telling the browser not to keep a copy of the page at all.

## Step 1: tables
<!-- bite: 967de22e-0417-4721-aaeb-594a70df64f3 -->

Create `sessions.sql`:

```sql
CREATE TABLE customers (id bigserial PRIMARY KEY, email text NOT NULL UNIQUE, address text NOT NULL);
-- Sessions kept in the database: logging out deletes one, and deleting the customer deletes them all.
CREATE TABLE sessions (
  id          text PRIMARY KEY,
  customer_id bigint NOT NULL REFERENCES customers ON DELETE CASCADE,
  expires_at  timestamptz NOT NULL
);
INSERT INTO customers (email, address) VALUES ('ada@mamaput.example', '12 Herbert Macaulay Way');
```

`ON DELETE CASCADE` means deleting a customer deletes their sessions in the same statement.

**Done when** `sessions.sql` exists.

## Step 2: the accounts API
<!-- bite: 9c684d12-4a2c-4bb2-ad75-e591a4c54de8 -->

Create `sessions.ts`:

```ts
import { createHmac, randomBytes } from "node:crypto";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import type pg from "pg";

const SECRET = "lab-only-secret";
const sign = (body: string) => createHmac("sha256", SECRET).update(body).digest("base64url");

// Two ways to remember who's logged in.
//   "signed": a token holding the customer id and an expiry, signed so it can't be forged. Nothing is stored,
//             so nothing can be taken back: logging out only asks the browser to forget it.
//   "stored": a random session id, kept in the sessions table. Logging out, changing the password or deleting
//             the account deletes rows, and the id stops working at once.
export function accountsApi(db: pg.Pool, mode: "signed" | "stored", o: { noStore: boolean }) {
  async function whoIs(req: IncomingMessage): Promise<number | null> {
    const token = (req.headers.cookie ?? "").match(/session=([^;]+)/)?.[1];
    if (!token) return null;
    if (mode === "signed") {
      const [body, sig] = token.split(".");
      const [id, exp] = Buffer.from(body, "base64url").toString().split(":");
      return sig === sign(body) && Number(exp) > Date.now() ? Number(id) : null;
    }
    const { rows } = await db.query("SELECT customer_id FROM sessions WHERE id = $1 AND expires_at > now()", [token]);
    return rows[0] ? Number(rows[0].customer_id) : null;
  }
  async function startSession(customer: number) {
    if (mode === "signed") {
      const body = Buffer.from(`${customer}:${Date.now() + 7 * 86_400_000}`).toString("base64url");
      return `${body}.${sign(body)}`;
    }
    const id = randomBytes(24).toString("base64url");
    await db.query("INSERT INTO sessions VALUES ($1, $2, now() + interval '7 days')", [id, customer]);
    return id;
  }

  return createServer(async (req, res: ServerResponse) => {
    const send = (status: number, body: object, headers: Record<string, string> = {}) => {
      res.writeHead(status, { "content-type": "application/json", ...headers });
      res.end(JSON.stringify(body));
    };
    if (req.url === "/login" && req.method === "POST") {
      const token = await startSession(1);
      return send(200, { ok: true }, { "set-cookie": `session=${token}; HttpOnly; Secure; SameSite=Lax; Path=/` });
    }
    const who = await whoIs(req);
    if (!who) {
      // A browser asking for a page is sent to log in; an API call gets 401. Neither gets the page.
      if ((req.headers.accept ?? "").includes("text/html")) return send(302, {}, { location: `/login?next=${encodeURIComponent(req.url!)}` });
      return send(401, { error: "log in first" });
    }
    const token = (req.headers.cookie ?? "").match(/session=([^;]+)/)![1];
    const clear = { "set-cookie": "session=; Max-Age=0; Path=/" };
    if (req.url === "/logout" && req.method === "POST") {
      if (mode === "stored") await db.query("DELETE FROM sessions WHERE id = $1", [token]);
      return send(200, { ok: true }, clear);
    }
    if (req.url === "/password" && req.method === "POST") {
      // A new password ends every other session: if the old one leaked, its sessions shouldn't outlive it.
      if (mode === "stored") await db.query("DELETE FROM sessions WHERE customer_id = $1 AND id <> $2", [who, token]);
      return send(200, { ok: true });
    }
    if (req.url === "/account" && req.method === "DELETE") {
      await db.query("DELETE FROM customers WHERE id = $1", [who]);
      return send(200, { ok: true }, clear);
    }
    const { rows } = await db.query("SELECT email, address FROM customers WHERE id = $1", [who]);
    if (!rows[0]) return send(401, { error: "log in first" });
    // no-store: the browser must not keep this page, so the back button after logout can't show it again.
    return send(200, rows[0], o.noStore ? { "cache-control": "no-store" } : {});
  });
}
```

1. **`whoIs`** checks a signed token's signature and expiry, or looks the stored session up, including its expiry.
2. **Signed out**, a request asking for `text/html` is redirected to log in with the page it wanted; any other gets `401`.
3. **The cookie** is `HttpOnly` (scripts can't read it), `Secure` (HTTPS only) and `SameSite=Lax` (not sent on most cross-site requests).
4. **Logout, password change and deletion** delete stored sessions. In `signed` mode they can't.

**Done when** `sessions.ts` exists.

## Step 3: signed out
<!-- bite: b8215121-7053-4cf4-acf0-63f69ae12965 -->

Request `/account` with no cookie, as an API call and as a browser.

<details><summary>What you should see</summary>

The API: `401`. The browser: `302` to `/login?next=%2Faccount`, so after logging in it comes back. Neither shows the address. The common bug is a page that renders with empty data, or a single-page app that loads the page shell and shows `undefined`, so test every protected route signed out, not just the ones you remember.

</details>

**Done when** neither answer showed the page.

## Step 4: the back button
<!-- bite: 9cc3bd73-6540-4102-8053-8e31bd49419c -->

Log in, fetch `/account`, and look at its `Cache-Control` header, in the first version and the fixed one.

<details><summary>What you should see</summary>

The first version: no header, so a browser may keep the page and show it again when someone presses back after logout, on a shared computer. The fixed one: `no-store`, so it doesn't. Put `no-store` on every response that holds private data, including API responses; it's the server's job, because the browser can't know which pages are private.

</details>

**Done when** the account page said `no-store`.

## Step 5: a cookie copied before logout
<!-- bite: e842b817-4b06-4754-887d-db7084a49556 -->

Log in, log out, then use the same cookie again, in `signed` and in `stored` mode.

<details><summary>What you should see</summary>

Signed: `200`, the address, for up to the week the token was valid. Logout cleared the browser's copy and nothing else; the server had no list to cross it off. Stored: `401`, because the session row is gone. If you use signed tokens such as JWTs, keep them short-lived (minutes) and pair them with a stored refresh token that can be revoked, or keep a denylist of logged-out token ids until they expire, which is a stored session by another name.

</details>

![The same cookie after logout: a signed token still works until it expires, because nothing on the server records the logout; a stored session is deleted and stops at once](../../images/bt-logout.svg)

**Done when** the stored session stopped working at once.

## Step 6: password change and deletion
<!-- bite: 953365ad-b8b1-4c0f-a313-d504ba1cc73d -->

Log in on a "phone" and a "laptop". Change the password from the laptop, then try both. Then delete the account from the laptop.

<details><summary>What you should see</summary>

After the new password: the phone's session `401`, the laptop's `200`. After deletion: the laptop `401`, and no session rows left, removed by the cascade. If someone had stolen the phone's session, changing the password just threw them out, which is what a customer expects when they "change their password because something's wrong". Deleting the account also has to reach data beyond sessions, such as orders, which [[backend/15-testing-and-hardening/11-breaking-it-operations/index|Breaking It: Operations]] comes back to.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py breaking-it-accounts-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** no sessions were left after deletion.

## Step 7: your turn
<!-- bite: 46687037-db0b-424b-b602-216ff5fa7395 -->

On your own, without the lab: Mama Put's staff can suspend a customer who's abusing refunds. Write the tests that prove a suspended customer loses access everywhere, including on devices that are already logged in, and decide what the customer sees.

<details><summary>What you should see</summary>

Tests: a customer logged in on two devices is suspended, and both devices' next request is refused (stored sessions deleted, or `whoIs` also checks a `suspended` flag on every request); a new login is refused with a clear message; a reset link issued before the suspension no longer works; a long-lived refresh token can't mint a new access token; the API and the browser both get the refusal, not a blank page; and the customer's existing orders still show to staff. What the customer sees: a page saying the account is suspended and how to appeal, not "wrong email or password", since they need to know what happened and the staff have decided to tell them.

</details>

**Done when** every way in has a test.

## Check your understanding
<!-- bite: 08560acd-a8e4-47e9-837e-9f4fd5f8bfb9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="40a0f868" -->
   Why can't a signed token, such as a JWT, be logged out on the server?

   - [ ] JWTs can't expire
   - [x] the server stores nothing about it, so there's nothing to delete; it stays valid until its expiry wherever a copy exists
   - [ ] the signature changes at logout
   - [ ] browsers keep it

   <details><summary>Answer</summary>

   A signed token proves itself. Ending it early needs server-side state: a stored session, a refresh token to revoke, or a denylist.

   </details>

2. <!-- q: exact id="a36984f6" answer="401" -->
   An API client requests a protected endpoint with no session. What status should it get?

   <details><summary>Answer</summary>

   `401 Unauthorized`: not logged in. A browser asking for a page can be redirected to log in instead.

   </details>

3. <!-- q: mcq id="142512e0" -->
   What does `Cache-Control: no-store` on the account page prevent?

   - [ ] the page loading slowly
   - [x] the browser keeping a copy that the back button could show after logout, on a shared computer
   - [ ] the server caching the database query
   - [ ] the cookie being stolen

   <details><summary>Answer</summary>

   Without it, the browser may show its saved copy of a private page to the next person at the keyboard.

   </details>

4. <!-- q: mcq id="fc548c05" -->
   A customer changes their password because they think their account was used by someone else. What should happen to their other sessions?

   - [ ] nothing
   - [x] they should end, except the one that made the change
   - [ ] all of them, including the current one
   - [ ] they should be asked to log in again tomorrow

   <details><summary>Answer</summary>

   If someone else had a session, the password change should throw them out. Keeping the current session avoids logging out the person who just proved they know the new password.

   </details>

5. <!-- q: open id="2ca23e7b" -->
   Mama Put uses JWTs that last 30 days and are never stored. Security asks: "if a customer reports a stolen phone, how quickly can we cut it off?" Answer honestly, then describe a design that can cut it off within a minute.

   <details><summary>Answer</summary>

   Honestly: not until the token expires, up to 30 days, short of changing the signing key, which logs out every customer at once. A better design: short-lived access tokens (5 to 15 minutes) that services check without a lookup, plus a refresh token stored server-side, tied to the device, and used to get new access tokens. Revoking the phone deletes its refresh token, so within one access-token lifetime it's cut off. For "within a minute", either make access tokens last a minute, or keep a small denylist of revoked token ids in Redis that every service checks, entries kept until the token's expiry. Both bring back the server-side state the 30-day JWT was meant to avoid, and that state is what makes revocation possible.

   </details>

## Before moving on
<!-- bite: 794af43e-c76b-479f-9134-16a319d18a4f -->

Accounts are covered. [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]] turns to what customers type and upload: empty forms, text far too long, a "photo" that isn't one, a file too big to accept, broken links, and empty lists.

## Related
<!-- bite: 8ea20c80-9ce2-4365-b727-f2e874b868dd -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: sessions and tokens.
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]]: more headers that protect users.
- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: where tokens are checked once.

## About this lesson
<!-- bite: 7444eeda-8dd9-458c-8ee8-aed6bf6dabc0 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on breaking accounts, backend section 15.
- **Checked (once run):** the lab runs the accounts API in the test process against a throwaway PostgreSQL with `pg` 8.23.1 and asserts: signed out, `/account` gives `401` to an API call and `302` to `/login?next=%2Faccount` to a browser; the account page has no `Cache-Control` in the first version and `no-store` in the fixed one; after logout, the same cookie gives `200` with signed tokens and `401` with stored sessions; after a password change from the laptop, the phone gets `401` and the laptop `200`, and after deleting the account the laptop gets `401` with no session rows left. Step 7 is the learner's own and isn't in the lab.
