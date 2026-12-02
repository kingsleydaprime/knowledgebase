---
id: f09eb36e-6fa4-4f01-93b7-fcbd4dd394ff
---

# Security Headers and CORS 2: CORS and CSRF

**CORS (cross-origin resource sharing) is how a server tells the browser which other websites' pages may read its responses; it protects your customers' data from other sites they have open, not your server from requests. CSRF (cross-site request forgery) is a different attack, where another site makes the customer's browser send a request with their cookie, and it needs its own defences.**

## What CORS is
<!-- bite: 9317bf23-65cb-44de-9a11-8fb667d8cefb -->

Mama Put's web app lives at `https://app.mamaput.example`, and its API at `https://api.mamaput.example`. To a browser those are different **origins** (an origin is the scheme, host and port together), and by default a page from one origin may *send* requests to another but may not *read* the answers. That rule is the **same-origin policy**, and it's what stops a page on any site you visit reading your bank balance from your bank's API with your cookies.

**CORS is how the API opts out of that rule** for origins it trusts: "pages from `app.mamaput.example` may read my answers". Everyone gets CORS wrong at least once, usually by thinking it protects the server.

## Before you start
<!-- bite: 3c8981eb-deb0-4754-b631-07d41facaf53 -->

You should have finished [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS 1]].

After this lesson you will be able to:

1. Say what CORS protects and what it doesn't.
2. Allow your own web app with an allowlist, and say why reflecting `Origin` is a hole.
3. Explain the preflight request, and why "it works in Postman but not the browser".
4. Stop CSRF with `SameSite` cookies and a token.

## Where we stopped
<!-- bite: 3a4adcb5-ef29-460b-8993-5c94fd1eb3ab -->

`api/headers.ts` adds the security headers. Today `api/cors.ts` answers the browser's CORS questions for Mama Put's web app, and `api/csrf.ts` protects the session cookie.

## Think of it like this
<!-- bite: 6b027d55-5d19-4da3-870c-1b6b95de13fa -->

Ada keeps her Mama Put wallet card in her bag. Any shop she walks into can hand her a note to take to Mama Put: "please send me Ada's balance". She delivers it, and Mama Put answers, but the answer goes into a sealed envelope that only Mama Put's own staff may open. CORS is the list on the envelope of who may open it.

CSRF is a different trick. A shop gives Ada a note saying "please order 10 plates of jollof for delivery to the shop", and because she carries her card, Mama Put sees the card and accepts. The shop never needs to read the answer; the damage is the order.

**Where the picture stops working.** Ada would read a note before delivering it. A browser doesn't: it sends the request first and only then decides whether the page may see the answer.

## Terms used in this lesson
<!-- bite: 2c58a673-7575-4b2b-b6cb-add29bb6e8a9 -->

1. **Origin**: This is scheme, host and port together: `https://app.mamaput.example` and `https://api.mamaput.example` are two origins.
2. **Same-origin policy**: This is the browser rule that a page may read responses only from its own origin unless the other origin allows it.
3. **Preflight**: This is an `OPTIONS` request the browser sends before some cross-origin requests, asking "may I send this?"
4. **CSRF (cross-site request forgery)**: This is another site making the customer's browser send a request to yours, with their cookie attached.
5. **SameSite**: This is a cookie setting that tells the browser not to attach the cookie to requests started by other sites.

## CORS: what it is and isn't
<!-- bite: 98a1a181-08f1-4ba6-badb-4c201383cba4 -->

Two things people get wrong:

1. **A CORS error is the browser's decision, not your server's.** The request often reached your server and ran; the browser then refused to let the *page* read the answer.
2. **So CORS isn't access control.** curl, Postman and other servers ignore it completely. Protect data with authentication; `Access-Control-Allow-Origin: *` on a public, signed-out menu is fine.
## Preflights and cookies
<!-- bite: 4f2c0fdd-60ed-47c8-9a1b-73eb44bc60fb -->

**The preflight** is the one place CORS blocks a request itself. For anything beyond a plain form post (a `PATCH`, a JSON body, a custom header), the browser first sends `OPTIONS` asking permission, and only sends the real request if allowed. Postman doesn't preflight, which is why "it works in Postman but not the browser".

`Allow-Origin: *` can't be combined with `Allow-Credentials: true`; browsers refuse it on purpose. To allow cookies you must name a specific origin, checked against a list.

![A browser on app.mamaput.example sends OPTIONS to the API asking to PATCH; the API answers 204 allowing that origin and PATCH for a day; the browser then sends the PATCH with the cookie and lets the page read the answer](../../images/bx-preflight.svg)

## Step 1: cors.ts
<!-- bite: 0f9079df-1a88-400b-8885-203aa099e51a -->

Create `api/cors.ts`:

```ts
import type http from "node:http";

// CORS for an API used by Mama Put's own web apps. Pages from origins on the list may read responses sent with
// the customer's cookies; every other origin gets no CORS headers, so the browser won't let its page read anything.
// Returns true when it has answered the request itself (a preflight).
export function cors(allowed: string[]) {
  return (req: http.IncomingMessage, res: http.ServerResponse): boolean => {
    const origin = req.headers.origin;
    res.setHeader("Vary", "Origin");                    // the answer depends on Origin, so caches must keep them apart
    const trusted = origin !== undefined && allowed.includes(origin);
    if (trusted) {
      res.setHeader("Access-Control-Allow-Origin", origin);
      res.setHeader("Access-Control-Allow-Credentials", "true");
    }
    if (req.method === "OPTIONS" && req.headers["access-control-request-method"]) {
      if (trusted) {
        res.setHeader("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE");
        res.setHeader("Access-Control-Allow-Headers", "Content-Type, X-CSRF-Token");
        res.setHeader("Access-Control-Max-Age", "86400");   // the browser may skip the preflight for a day
      }
      res.writeHead(204).end();
      return true;
    }
    return false;
  };
}

// The common mistake: echo back whatever Origin was sent, with credentials. Every site becomes "trusted".
export function corsReflecting(req: http.IncomingMessage, res: http.ServerResponse): boolean {
  if (req.headers.origin) {
    res.setHeader("Access-Control-Allow-Origin", req.headers.origin);
    res.setHeader("Access-Control-Allow-Credentials", "true");
  }
  return false;
}

// What the browser decides afterwards: may the page at `origin` read this response, which was sent with cookies?
export const pageMayRead = (headers: Headers, origin: string) =>
  headers.get("access-control-allow-origin") === origin && headers.get("access-control-allow-credentials") === "true";
```

1. **The allowlist** is exact origins, with scheme. Not "ends with `mamaput.example`": `evilmamaput.example` ends with that too.
2. **`Vary: Origin`** stops a cache handing one origin's answer to another.
3. **`Access-Control-Max-Age`** saves a preflight before every request.
4. **`corsReflecting`** is the mistake, kept for the lab.

**Done when** `api/cors.ts` exists.

## Step 2: the preflight
<!-- bite: 8f2028e3-0d11-4d53-ba8c-4dc019055674 -->

Send a preflight for `PATCH /orders/7` from `https://app.mamaput.example` and from `https://free-jollof.example`.

<details><summary>What you should see</summary>

The app's origin gets 204 with its own origin echoed in `Access-Control-Allow-Origin`, the allowed methods, and a max age of 86,400 seconds, a day. free-jollof's gets 204 with no CORS headers at all, so the browser never sends the `PATCH`. That's where CORS really blocks something: requests that need a preflight.

</details>

**Done when** only the app's origin was allowed.

## Step 3: a request that runs anyway
<!-- bite: ee0fc583-37b0-4e40-a694-35a78772fc48 -->

From free-jollof's page, a hidden form posts to `/orders` with Ada's cookie. A plain form post needs no preflight.

<details><summary>What you should see</summary>

The server placed the order: `ordersPlaced` is 1. The browser then refuses to let free-jollof's page read the answer, so the attacker sees a CORS error in their console, and Ada has an order she didn't make. CORS didn't stop it, because it was never meant to. This is CSRF, and it needs the defences below.

</details>

**Done when** you've seen an order placed and the answer unreadable.

## Step 4: reflecting Origin
<!-- bite: a93ea156-5e87-4873-95a3-c139a4f64464 -->

Swap in `corsReflecting` and have free-jollof's page fetch `/me` with Ada's cookie.

<details><summary>What you should see</summary>

The page may read the answer: Ada's wallet, her name, her orders. Reflecting `Origin` with credentials tells the browser every site is trusted, which turns the same-origin policy off for your API. It turns up because it makes the CORS errors go away during development. Check against a list, always.

</details>

**Done when** you've seen the reflecting server leak to free-jollof.

## CSRF: a different problem
<!-- bite: 9b027794-6b54-4b03-8839-b127b57d4ebd -->

Browsers attach cookies automatically, even to requests another site starts. That's the whole attack: free-jollof doesn't need to read anything, only to make the request. Use more than one defence:

1. **`SameSite` cookies.** `Lax`, the default in modern browsers, keeps the cookie off other sites' form posts but sends it when a link brings the customer to you. `Strict` keeps it off even those, so a customer following a link from WhatsApp arrives signed out.
2. **A CSRF token.** A random value per session, put in your own page and sent back in a header with every change. Other sites can't read your page, so they can't send it.
3. **Never change anything on a `GET`.** `GET /orders/7/cancel` can be triggered by an `<img>` tag on any page, and `SameSite=Lax` sends the cookie on links.

An API that takes `Authorization: Bearer …` instead of a cookie is safe from CSRF by design, because browsers never attach that header on their own.

## Step 5: csrf.ts
<!-- bite: 423358db-54f8-490c-8ee4-abb64e0c6185 -->

Create `api/csrf.ts`:

```ts
import { randomBytes, timingSafeEqual } from "node:crypto";

// The session cookie: scripts can't read it (HttpOnly), it only travels over HTTPS (Secure), and browsers
// don't attach it to other sites' form posts (SameSite=Lax).
export const sessionCookie = (id: string) => `session=${id}; HttpOnly; Secure; SameSite=Lax; Path=/`;

// A token per session that Mama Put's own page sends back in a header with every change. Another site can make
// the browser send the cookie, but it can't read Mama Put's page, so it can't learn the token.
export const newCsrfToken = () => randomBytes(32).toString("base64url");
export function csrfOk(method: string, sent: string | undefined, expected: string): boolean {
  if (["GET", "HEAD", "OPTIONS"].includes(method)) return true;       // which is why a GET must never change anything
  if (!sent) return false;
  const a = Buffer.from(sent), b = Buffer.from(expected);
  return a.length === b.length && timingSafeEqual(a, b);
}

// When a browser attaches a cookie, by its SameSite setting (simplified from the browsers' rules).
export function cookieSent(sameSite: "Strict" | "Lax" | "None", fromOtherSite: boolean, method: string, followingALink: boolean) {
  if (!fromOtherSite || sameSite === "None") return true;
  if (sameSite === "Strict") return false;
  return method === "GET" && followingALink;                          // Lax: only when a link brings the customer here
}
```

1. **`sessionCookie`** is the `Set-Cookie` value for a session.
2. **`csrfOk`** compares the token sent in the `X-CSRF-Token` header with the session's, in constant time.
3. **`cookieSent`** models the browser's `SameSite` rule, so the lab can compare the three settings.

**Done when** `api/csrf.ts` exists.

## Step 6: cookies and tokens
<!-- bite: 586942ef-2388-42c0-b4c8-6fa51b4ef028 -->

Check which requests carry Ada's cookie under each `SameSite` setting, then check three posts against `csrfOk`.

<details><summary>What you should see</summary>

| Request | Strict | Lax | None |
|---|---|---|---|
| free-jollof's hidden form posts to `/orders` | not sent | **not sent** | sent |
| a link in WhatsApp opens `/orders/7` | not sent | sent | sent |
| Mama Put's own page posts to `/orders` | sent | sent | sent |

The cookie line is `session=abc; HttpOnly; Secure; SameSite=Lax; Path=/`. A post with the cookie but no token, or a guessed token, is refused; only the page's own token passes. The token covers the browsers and cases `SameSite` doesn't, and the comparison takes the same time whatever the guess, so timing can't reveal it.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py security-headers-and-cors-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the forged post was refused and the page's own post passed.

## Your turn
<!-- bite: c0975a13-6d7d-4f6d-b5ee-b2f38ef659e6 -->

On your own, without the lab: Mama Put adds a staff dashboard at `https://staff.mamaput.example`, and a partner restaurant's site at `https://bukka.example` wants to show Mama Put's public menu. Write the CORS rules for each route group, and say which need CSRF protection.

<details><summary>What you should see</summary>

The public menu, `GET /menu`, signed out: `Access-Control-Allow-Origin: *` with no credentials, so bukka.example and anyone else may read it; there's nothing private in it and no cookie involved. Customer routes (`/me`, `/orders`): the allowlist `https://app.mamaput.example` with credentials. Staff routes (`/admin/…`): only `https://staff.mamaput.example`, with credentials, on a separate list so the customer app can't call them. Everything that changes something and uses a cookie needs the CSRF token and `SameSite=Lax` or `Strict` (for staff, `Strict` costs little, since staff don't arrive by links). The menu needs neither.

</details>

**Done when** the public menu uses `*` without credentials and nothing else does.

## Check your understanding
<!-- bite: 4987ee02-9946-4ec7-873e-490b81bbcb16 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8666aec2" -->
   What does CORS protect?

   - [ ] your server from requests by other websites
   - [x] your customers' data from being read by pages on other sites they have open
   - [ ] your API from curl and Postman
   - [ ] your cookies from being stolen

   <details><summary>Answer</summary>

   The browser enforces it for the customer's sake. Requests still reach your server, and non-browser clients ignore CORS entirely.

   </details>

2. <!-- q: mcq id="3f79520d" -->
   A developer sees a CORS error in the console after a form post to `/orders`. What do they know about the order?

   - [ ] it was definitely not placed
   - [x] it may well have been placed; the browser only refused to let the page read the answer
   - [ ] it was placed twice
   - [ ] the server returned 403

   <details><summary>Answer</summary>

   A plain form post needs no preflight, so it's sent and run. The CORS check happens on the answer.

   </details>

3. <!-- q: mcq id="f1ecb10a" -->
   Why can't an API answer `Access-Control-Allow-Origin: *` with `Access-Control-Allow-Credentials: true`?

   - [ ] it's too slow
   - [ ] `*` isn't valid in headers
   - [x] browsers refuse the pair on purpose, since it would let every site read signed-in responses
   - [ ] credentials need HTTPS

   <details><summary>Answer</summary>

   With cookies, the server must name the one origin it trusts, from a list it checks.

   </details>

4. <!-- q: mcq id="f8aff2fa" -->
   With `SameSite=Lax`, which request from another site carries Mama Put's session cookie?

   - [ ] a hidden form posting to `/orders`
   - [x] a link the customer taps that opens `/orders/7`
   - [ ] a `fetch` with `credentials: "include"`
   - [ ] none of them

   <details><summary>Answer</summary>

   Lax sends the cookie on top-level `GET` navigation, so links keep the customer signed in. That's also why `GET` must never change anything.

   </details>

5. <!-- q: open id="986aeafa" -->
   A teammate "fixes" CORS errors in development by echoing the request's `Origin` header back with `Allow-Credentials: true`, and it ships. Describe an attack, step by step.

   <details><summary>Answer</summary>

   An attacker sets up `free-jollof.example` and gets Ada to visit, for example with a promo link. Its script calls `fetch("https://api.mamaput.example/me", { credentials: "include" })`. Ada's browser attaches her session cookie; the API answers with her name, email, wallet and orders, and echoes `Access-Control-Allow-Origin: https://free-jollof.example` with credentials allowed, so the browser lets the attacker's script read it and send it to their server. It works for every signed-in customer who visits the page. The fix is an exact allowlist of Mama Put's own origins.

   </details>

## Before moving on
<!-- bite: a9d0c101-7323-43e6-ba92-9d5e6350ecce -->

The browser now protects Mama Put's pages and its customers' data. The last two lessons take on the riskiest input a backend accepts: whole files. [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads 1]] checks what a file really is before trusting it.

## Related
<!-- bite: 4949f050-960f-42c2-af1c-d5534d1cdbba -->

- [[backend/07-auth/index|Auth]]: cookies, sessions and bearer tokens.
- [[cybersecurity/04-web-security/04-security-headers-and-same-origin-policy/index|Security headers and the same-origin policy]]: the browser's side in depth.
- [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2]]: checking `Origin` on WebSockets, which CORS doesn't cover.

## About this lesson
<!-- bite: 5f87a0fb-f693-4bc7-a312-4ef35597a5ec -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 08, part 2 of 2 on security headers and CORS.
- **Checked (once run):** the lab asserts: a preflight from the app's origin is allowed and one from free-jollof.example gets no allow header; free-jollof's form post places an order the page may not read; with `corsReflecting`, free-jollof's page may read `/me`; `SameSite=Lax` keeps the cookie off another site's form post and sends it on a link, while `Strict` doesn't; `csrfOk` refuses a post without the token and accepts the page's token. `pageMayRead` and `cookieSent` model the browser's decisions in simplified form.
- **History:** written on 2026-12-01 from the second half of the August 2026 note "Security Headers and CORS".
