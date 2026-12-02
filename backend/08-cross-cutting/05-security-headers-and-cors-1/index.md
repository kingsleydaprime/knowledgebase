---
id: c36b2a35-a341-4ed8-94c5-45cdc78e96d1
---

# Security Headers and CORS 1: Headers and a Content Security Policy

**Security headers are short lines a backend adds to its responses that tell the browser to switch off common attacks; most take one line each, and the strongest, a Content Security Policy, stops injected scripts running even when a bug lets them into the page.**

## What security headers are
<!-- bite: 5ceeb2c1-e625-4939-9c27-15578de68eb3 -->

A browser does a lot on its own: it guesses what kind of file it was sent, lets other sites show your pages inside theirs, and runs any `<script>` it finds in the HTML. Mostly that's helpful. For an attacker, each one is a way in.

**Security headers** are how the server tells the browser to stop. They're response headers like any other, so they cost nothing to send, and once a page has them, whole kinds of attack stop working for every customer, whatever bugs the page has.

Mama Put's API also serves a small web page: the menu, and an order tracker for customers without the app. That page is what these headers protect.

## Before you start
<!-- bite: d1c2b733-f9cb-4ada-b3b6-c0f9eee8d673 -->

You should have finished [[backend/08-cross-cutting/04-error-handling/index|Error Handling]], and seen HTTPS from the server's side in [[backend/02-networking-and-protocols/06-tls-2/index|TLS 2]].

After this lesson you will be able to:

1. Name the five headers every page should send and what each one stops.
2. Write a Content Security Policy with a nonce.
3. Explain why `'unsafe-inline'` undoes most of a policy.
4. Roll a policy out without breaking the live site.

## Where we stopped
<!-- bite: 66bc6483-3f95-4646-aff1-da80f0d36f69 -->

Errors leave through `handle` in `api/errors.ts`. Today `api/headers.ts` adds the security headers to every response, with a fresh nonce for each page.

## Think of it like this
<!-- bite: 9e3e9da8-cfaf-4394-aef0-997d91870e42 -->

Mama Put's restaurant puts signs on the door: "Card payments only on this till", "Staff only past this point", "No outside food". The signs don't lock anything, but the security guard (the browser) reads them and enforces them for everyone who walks in.

The strongest sign says: "Only waiters wearing today's badge may serve food." Today's badge is a new colour every morning. If someone sneaks in an apron and starts handing out plates, the guard stops them, because they don't have today's badge.

**Where the picture stops working.** The guard only reads signs on the door you came in by. Every response needs its own headers; a page served without them has no guard at all.

## Terms used in this lesson
<!-- bite: 63e96586-abdd-4dc2-8a98-91b40d52f8f3 -->

1. **Response header**: This is a `Name: value` line the server sends before the body, such as `Content-Type: text/html`.
2. **XSS (cross-site scripting)**: This is an attacker getting their script to run in your page, for example through a review that contains `<script>`. It runs as your site, with your customer's session.
3. **CSP (Content Security Policy)**: This is a header listing where scripts, styles and images may come from. The browser refuses everything else.
4. **Nonce**: This is a random value, new for every response, written in the policy and on each of the page's own `<script>` tags. Injected scripts don't know it.
5. **Clickjacking**: This is another site showing your page invisibly inside its own, so a customer's click lands on your button.

## The headers
<!-- bite: 9753105e-97cd-48f6-85d1-8862592beac8 -->

Five headers, and what each stops:

1. **`Strict-Transport-Security`**: "only ever use HTTPS for this site, for a year". Stops an attacker on café Wi-Fi quietly downgrading the connection to plain HTTP.
2. **`Content-Security-Policy`**: where scripts and other content may come from. The strongest defence against XSS.
3. **`X-Content-Type-Options: nosniff`**: "believe my `Content-Type`". Stops the browser deciding an uploaded "image" is really a script.
4. **`Referrer-Policy`**: send only the site name, not the full address, to other sites. Stops tokens in URLs leaking to them.
5. **`Permissions-Policy`**: switch off camera, microphone and location unless needed.

Plus `frame-ancestors 'none'` inside the policy, which stops clickjacking (older sites send `X-Frame-Options: DENY`), and `Cache-Control: no-store` on signed-in pages, so a shared computer's back button doesn't show the last customer's orders.

## Step 1: headers.ts
<!-- bite: 5da580e3-7684-4d16-890b-3b365170b078 -->

Create `api/headers.ts`:

```ts
import type http from "node:http";
import { randomBytes } from "node:crypto";

// The headers every response gets; each switches off a kind of attack in the browser. Returns this response's
// nonce: the page puts it on its own <script> tags, and a script without it doesn't run.
export function securityHeaders(res: http.ServerResponse, signedIn: boolean): string {
  const nonce = randomBytes(16).toString("base64");
  res.setHeader("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  res.setHeader("Content-Security-Policy",
    `default-src 'self'; script-src 'self' 'nonce-${nonce}'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`);
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Referrer-Policy", "strict-origin-when-cross-origin");
  res.setHeader("Permissions-Policy", "camera=(), microphone=(), geolocation=()");
  if (signedIn) res.setHeader("Cache-Control", "no-store");
  return nonce;
}

export const EXPECTED = ["strict-transport-security", "content-security-policy", "x-content-type-options", "referrer-policy", "permissions-policy"];
export const missing = (headers: Headers) => EXPECTED.filter((h) => !headers.has(h));

// A small part of what a browser does with a policy: may this <script> run? Enough to compare policies in the lab.
export type Script = { inline: boolean; src?: string; nonce?: string };
export function scriptAllowed(policy: string | undefined, s: Script, pageOrigin: string): boolean {
  if (!policy) return true;
  const directives = new Map(policy.split(";").map((d) => d.trim().split(/\s+/)).filter((p) => p[0]).map(([name, ...v]) => [name, v]));
  const list = directives.get("script-src") ?? directives.get("default-src");
  if (!list) return true;
  if (s.nonce && list.includes(`'nonce-${s.nonce}'`)) return true;
  const usesNonce = list.some((v) => v.startsWith("'nonce-"));
  if (s.inline) return list.includes("'unsafe-inline'") && !usesNonce;     // a nonce in the policy turns 'unsafe-inline' off
  const origin = new URL(s.src!, pageOrigin).origin;
  return (list.includes("'self'") && origin === pageOrigin) || list.includes(origin);
}
```

1. **`securityHeaders`** sets all five on a response and returns that response's nonce.
2. **`missing`** lists which of the five a response lacks: a check you can run against any URL.
3. **`scriptAllowed`** is a small piece of what a browser does with a policy, so the lab can compare policies without a browser.

**Done when** `api/headers.ts` exists.

## Step 2: before and after
<!-- bite: 7df904f4-84c1-41b5-9fd1-57936f00c923 -->

Fetch a page from a plain server and from one that calls `securityHeaders`. Load the careful page twice.

<details><summary>What you should see</summary>

The plain server is missing all 5 headers; the careful one, none. The two page loads have different nonces, so a nonce seen in one page is useless for the next. The signed-in page also has `Cache-Control: no-store`. In a framework you'd use Helmet (Node), the framework's own middleware, or set them once at the reverse proxy, as long as every response gets them, error pages included.

</details>

**Done when** the careful server was missing none.

## CSP is the one worth effort
<!-- bite: 2b49740e-25b2-4671-9e0f-09d0ce14e122 -->

A Content Security Policy is the difference between an XSS *bug* and an XSS *incident*. Even when a review with `<script>` slips past your output encoding, the browser won't run it, because it isn't on the list.

```text
Content-Security-Policy:
  default-src 'self';
  script-src 'self' 'nonce-{random, new for each response}';
  object-src 'none';
  base-uri 'none';
  frame-ancestors 'none'
```

**The trap is `'unsafe-inline'`.** Inline scripts and `onclick=` handlers break under a strict policy, so "just make it work" policies add `'unsafe-inline'`, which lets every inline script run, the attacker's too. The fix is the nonce: the page's own scripts carry `nonce="…"`, and anything else is refused. That means moving `onclick=` handlers into script files, real work, which is why so many sites have a weak policy.

## Step 3: three policies, three scripts
<!-- bite: 0f5b0315-f829-462e-a714-ed4889f0542d -->

The page has its own inline script with the nonce. An attacker has got two scripts in: an inline `<script>` in a review, and `<script src="https://evil.example/steal.js">`. Check each against no policy, `script-src 'self' 'unsafe-inline'`, and the nonce policy.

<details><summary>What you should see</summary>

| Policy | Page's own script | Injected inline | From evil.example |
|---|---|---|---|
| none | runs | runs | runs |
| `'unsafe-inline'` | runs | **runs** | blocked |
| nonce | runs | blocked | blocked |

`'unsafe-inline'` stops scripts from other sites, but the injected inline script runs, and an inline script can do all the damage on its own: read the page, send the customer's details anywhere. Only the nonce policy blocks both. Browsers ignore `'unsafe-inline'` when the same list has a nonce, so you can keep it for very old browsers without weakening the policy for new ones.

</details>

![Three scripts under three policies: with no policy all three run; with 'unsafe-inline' the injected inline script still runs; with a nonce only the page's own script runs](../../images/bx-csp.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py security-headers-and-cors-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** only the nonce policy blocked both injected scripts.

## Rolling a policy out
<!-- bite: d838135f-2cbe-40e0-b27e-d4ee48217f8d -->

Turning on a strict policy you've guessed at breaks the live site: a payment widget's script, a font, an analytics tag. So:

1. **Send it as `Content-Security-Policy-Report-Only`** first, with a `report-to` address. The browser runs everything, but reports what the policy *would* have blocked.
2. **Read the reports for a week or two**, fix the page or widen the policy for what's legitimate.
3. **Switch to `Content-Security-Policy`** when the reports are only attacks and browser extensions.

## Your turn
<!-- bite: 312ef1ed-69b3-45d6-a5eb-3f997fc3b8ed -->

On your own, without the lab: Mama Put's page loads a payment widget from `https://js.payments.example`, fonts from Google Fonts, and has `onclick="addToCart(7)"` on each dish. Write the policy, and list what has to change in the page.

<details><summary>What you should see</summary>

```text
default-src 'self';
script-src 'self' 'nonce-…' https://js.payments.example;
style-src 'self' https://fonts.googleapis.com;
font-src https://fonts.gstatic.com;
frame-src https://js.payments.example;
object-src 'none'; base-uri 'none'; frame-ancestors 'none'
```

The `onclick` attributes have to go: inline event handlers can't carry a nonce, so move them into the page's script (`button.addEventListener("click", …)`, with the dish id in a `data-dish="7"` attribute). The widget probably shows its card form in a frame, hence `frame-src`. Roll it out as Report-Only first, because widgets often load more than their documentation says.

</details>

**Done when** your policy has no `'unsafe-inline'` in `script-src`.

## Check your understanding
<!-- bite: dee638a2-d546-4d9f-9a4f-c91a1cc74af4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5a711186" -->
   A review on the menu page contains `<script>sendCookies()</script>`, and the output encoding missed it. Which header stops it running?

   - [ ] `X-Content-Type-Options: nosniff`
   - [x] a `Content-Security-Policy` with a nonce in `script-src`
   - [ ] `Strict-Transport-Security`
   - [ ] `Referrer-Policy`

   <details><summary>Answer</summary>

   The injected script has no nonce, so the browser refuses it. The other headers stop different attacks.

   </details>

2. <!-- q: mcq id="5ef2c8a2" -->
   Why must the nonce be new for every response?

   - [ ] browsers cache old nonces
   - [x] an attacker who has seen one page's nonce could put it on their injected script
   - [ ] the policy header has a length limit
   - [ ] it makes pages load faster

   <details><summary>Answer</summary>

   A fixed nonce is a password printed in every page. A new one each time is useless once seen.

   </details>

3. <!-- q: mcq id="5ab56d60" -->
   A policy is `script-src 'self' 'unsafe-inline'`. Which injected script still runs?

   - [ ] `<script src="https://evil.example/x.js">`
   - [x] `<script>stealData()</script>` written into the page
   - [ ] neither
   - [ ] both

   <details><summary>Answer</summary>

   `'unsafe-inline'` allows every inline script, the attacker's included; only scripts from other sites are blocked.

   </details>

4. <!-- q: exact id="565fead2" answer="31536000" -->
   `Strict-Transport-Security: max-age=…` should tell browsers to use HTTPS for a year. What number of seconds goes in `max-age` (365 days)?

   <details><summary>Answer</summary>

   $365 \times 24 \times 60 \times 60 = 31{,}536{,}000$.

   </details>

5. <!-- q: open id="48e8c687" -->
   Your team turns on a strict Content Security Policy on Friday afternoon, and on Saturday customers can't pay. Explain what probably happened, and how you'd roll it out instead.

   <details><summary>Answer</summary>

   The policy didn't list the payment provider's script or frame, so the browser blocked the payment widget, and nobody noticed in testing because it was guessed, not measured. Instead: send the policy as `Content-Security-Policy-Report-Only` with a reporting address, so nothing is blocked but violations are reported; watch the reports for a week or two; add the payment provider's script and frame addresses and fix the page's own inline scripts; then switch to enforcing, on a weekday, with someone watching the reports.

   </details>

## Before moving on
<!-- bite: 2e1148b2-b4be-4667-ab2d-b4141d289ad1 -->

These headers protect your own pages. But Mama Put's web app at `app.mamaput.example` calls the API at `api.mamaput.example`, a different origin, and the browser has rules about that too. [[backend/08-cross-cutting/06-security-headers-and-cors-2/index|Security Headers and CORS 2]] covers CORS, what it does and doesn't protect, and the attack it's often confused with.

## Related
<!-- bite: d7437276-fc42-4ef0-af75-be7b498711c0 -->

- [[cybersecurity/04-web-security/04-security-headers-and-same-origin-policy/index|Security headers and the same-origin policy]]: the attacks behind each header.
- [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]]: `no-store` against the back button.
- [[backend/frameworks/cross-language-recipes|Cross-language recipes]]: setting headers in six stacks.

## About this lesson
<!-- bite: ab3bea01-70ea-4b10-a107-904f482667a5 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 08, part 1 of 2 on security headers and CORS.
- **Checked (once run):** the lab asserts: a plain server is missing all 5 headers and one using `securityHeaders` is missing none, with a different nonce on two loads and `no-store` when signed in; `scriptAllowed` gives runs/runs/runs with no policy, runs/runs/blocked with `'unsafe-inline'`, and runs/blocked/blocked with the nonce policy. `scriptAllowed` models only `script-src` and `default-src`, not all of CSP.
- **History:** rewritten to the course standard on 2026-12-01 from the first half of the August 2026 note "Security Headers and CORS".
