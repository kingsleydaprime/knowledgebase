---
id: 5f112f78-4c8a-49ed-9ec3-96de19adb9ee
---

# Security 1: Headers, CORS and Rate Limits

Everything so far assumed our own app was the one calling. Out on the internet, people guess passwords, flood servers and call APIs from other websites. So what does an Express API do to stand up to callers who are trying to break it?

## Before you start
<!-- bite: 20389142-13de-435d-9eec-22162266b198 -->

You should have authentication and authorization from [[backend/frameworks/express/04-who-can-do-what/028-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Add the security headers every API should send, with `helmet`.
2. Explain what CORS is (and isn't), and allow only Mama Put's own websites.
3. Rate-limit the whole API, and the login route much more strictly, behind a proxy.

## What security means for a backend
<!-- bite: 7743f8d8-2c08-472f-9776-c16a9c9760c8 -->

**Security, for a backend, means making sure the API still behaves correctly when the people calling it are trying to break it: guessing passwords, flooding it with requests, calling it from someone else's website, or sending "files" that are really attacks.** Everything so far assumed our own app was the caller. This lesson assumes the internet is.

This is part 1 of 2. Here we add security headers, CORS and rate limits. Part 2 adds size limits and timeouts, safe photo uploads, and the boring habits that matter most.

## Where we stopped
<!-- bite: 23f9a7b7-762a-4199-a805-98746435a45d -->

Authorization 2 ended with three attacks we haven't stopped:

1. **Password guessing.** Nothing stops someone trying 10,000 passwords against `ada@example.com`.
2. **Other websites calling our API.** A page on `evil.example` runs JavaScript in Ada's browser. Can it call our API as her?
3. **Uploads.** Mama wants a photo for each dish. A "photo" could be 2 GB, or an HTML page, or a program.

And a few we haven't even mentioned: requests that dribble in one byte a minute to hold connections open, and responses that let a browser guess what kind of content they are.

## Think of it like this
<!-- bite: 0dc2d07b-1f42-4843-88e5-5c67f99f0a9a -->

Mama Put's stand is now on a busy road, not in a quiet street. So she does what any sensible seller on a busy road does:

1. She puts up clear **signs**: "No smoking near the pots. Pay before you eat." (Security headers tell browsers the rules.)
2. She only takes **phone orders from numbers she knows**: her own shop's line and her sister's. (CORS.)
3. If one person asks for "just one more taste" fifty times, she stops serving them for a while. (Rate limiting.)
4. When a supplier brings a sack "of rice", she opens it and looks, and she doesn't accept sacks bigger than her store. (Upload checks.)
5. If someone stands at the counter for ten minutes saying nothing, she serves the next person. (Timeouts.)

**Where the picture stops working.** Mama can *see* a troublemaker. A server only sees requests, often thousands a second, and attackers rotate addresses. Each defence makes attacks slower and more expensive; none makes them impossible. That's why there are several, layered.

## Terms used in this lesson
<!-- bite: 6f8f5277-5960-43f5-880c-99a26303d75f -->

1. **Security header**: This is a response header that tells the browser how to treat our content safely, like "never guess this file's type" or "only ever talk to me over HTTPS".
2. **Origin**: This is a website's scheme, domain and port together, like `https://kitchen.mamaput.example`. Two pages have the same origin only if all three match.
3. **CORS**: This stands for **cross-origin resource sharing**. Browsers stop a page from one origin reading responses from another origin, unless that other server says it's allowed. CORS is how our server says so.
4. **Rate limiting**: This is capping how many requests one caller can make in a time window, and answering **429 Too Many Requests** past the cap.
5. **Brute force**: This is guessing, again and again, until something works, like trying passwords one after another.
6. **Reverse proxy**: This is a server in front of ours, like nginx or a cloud load balancer, that receives requests from the internet and passes them on. It changes who our app thinks the caller is.

## Step 1: security headers with helmet
<!-- bite: a42979d7-c698-4808-8481-ea236d083227 -->

```bash
npm install helmet cors express-rate-limit multer file-type
npm install --save-dev @types/cors @types/multer
```

In `app.ts`, near the very top, after `requestId`:

```ts
import helmet from "helmet";

app.disable("x-powered-by");
app.use(helmet());
```

Now compare the headers before and after:

```bash
curl -sI http://localhost:3000/v2/menu
```

You'll see a handful of new headers. The ones that matter most for an API:

1. **`X-Content-Type-Options: nosniff`**: "Don't guess what this is; believe my `Content-Type`." Without it, a browser might decide an uploaded "image" is really HTML and run it.
2. **`Strict-Transport-Security`**: "For the next year, only ever talk to me over HTTPS." After one visit, the browser refuses plain HTTP, so nobody on the café Wi-Fi can read tokens.
3. **`Content-Security-Policy`**: "Only run scripts and load things from these places." It matters most for HTML pages, like our Swagger docs.
4. **`X-Frame-Options` / `frame-ancestors`**: "Don't let other sites put me in a frame", which stops tricks where your page is hidden under someone else's button.

And `X-Powered-By: Express` is gone. It helped nobody but attackers looking for apps on a framework version with a known bug.

(If `/docs` shows a blank page after this, the Content Security Policy is blocking something Swagger UI needs. Give the docs route its own, looser `helmet({ contentSecurityPolicy: ... })`, or mount `/docs` before `helmet` and keep it behind the staff login. Don't turn the policy off for the whole API.)

## Step 2: CORS, and what it isn't
<!-- bite: 9e47b506-c45f-491b-835b-3912d9f29f20 -->

First, the most important sentence about CORS: **CORS is not a lock on your API.** It only affects JavaScript running in a **browser**. `curl`, a phone app, Postman and an attacker's script ignore it entirely. Every real protection, authentication, authorization and rate limits, must work without it.

So what *is* it for? Browsers have a rule called the **same-origin policy**: a page from `evil.example` can *send* requests to `api.mamaput.example`, but it can't *read* the responses, unless our server says that origin is allowed. That protects Ada: if she's logged in to a Mama Put website, a random site she visits can't quietly read her orders through her browser.

Mama Put's phone app isn't a browser, so it needs no CORS at all. But the kitchen has a web dashboard at `https://kitchen.mamaput.example`, and that one does:

```ts
import cors from "cors";

const ALLOWED_ORIGINS = ["https://kitchen.mamaput.example", "https://mamaput.example"];

app.use(
  cors({
    origin: (origin, callback) => {
      if (!origin || ALLOWED_ORIGINS.includes(origin)) callback(null, true);
      else callback(null, false);
    },
    methods: ["GET", "POST", "PATCH", "DELETE"],
    allowedHeaders: ["Authorization", "Content-Type", "Idempotency-Key", "Api-Version"],
    exposedHeaders: ["X-Request-Id", "Deprecation", "Sunset"],
    maxAge: 600,
  }),
);
```

1. **`origin`**: an allow-list. A request with no `Origin` header isn't from a browser page (it's `curl` or the phone app), so CORS doesn't apply and we let it through to the normal checks. A browser page from an origin not on the list gets no CORS headers, so its JavaScript can't read the answer.
2. **`allowedHeaders`**: the request headers a browser page may send. `Authorization` is needed for tokens, and `Idempotency-Key` for [[backend/frameworks/express/04-who-can-do-what/031-idempotency-1|Idempotency 1]].
3. **`exposedHeaders`**: by default, browser code can only read a few response headers. We let the dashboard read the request ID and the deprecation headers.
4. **`maxAge: 600`**: before a "non-simple" request (one with `Authorization`, say), the browser sends an `OPTIONS` **preflight** asking "may I?". `maxAge` lets it remember the answer for 10 minutes instead of asking every time.

Never write `origin: "*"` together with credentials. And move the origin list to config in [[backend/frameworks/express/08-production/084-production-config-and-docker-1|Production Config and Docker 1]], since staging and production have different websites.

## Seeing what CORS does
<!-- bite: 8c1eb7f3-e296-4779-939c-dda312fb48b0 -->

Three callers, one API. Only the browser pages are affected.

![What CORS does and doesn't do: a page on evil.example can send a request in Ada's browser, but the browser hides the answer unless our server lists that origin; a page on kitchen.mamaput.example is listed and can read it; the phone app and curl never ask about CORS, so only authentication decides for them](../../../images/ex-cors.svg)

## Step 3: rate limiting
<!-- bite: a59e0729-ef59-4167-8578-8a7676d8ae4a -->

Two limits, for two different dangers.

**A general limit for everything**, so one caller can't flood the API:

```ts
// src/shared/rate-limits.ts
import { rateLimit } from "express-rate-limit";
import type { Request, Response } from "express";

function tooMany(req: Request, res: Response) {
  res.status(429).type("application/problem+json").json({
    type: "https://mamaput.example/problems/too-many-requests",
    title: "Too many requests",
    status: 429,
    detail: "You're sending requests too quickly. Wait a little and try again.",
    code: "too-many-requests",
    requestId: res.locals.requestId,
  });
}

export const generalLimit = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 600,
  standardHeaders: "draft-8",
  legacyHeaders: false,
  handler: tooMany,
});
```

**A strict limit for logging in**, so password guessing becomes hopeless:

```ts
export const loginLimit = rateLimit({
  windowMs: 15 * 60 * 1000,
  limit: 5,
  standardHeaders: "draft-8",
  legacyHeaders: false,
  skipSuccessfulRequests: true,
  handler: tooMany,
});
```

```ts
app.use(generalLimit);                                   // in app.ts, early
router.post("/login", loginLimit, async (req, res) => { ... });  // in auth.routes.ts
```

Five failed logins per 15 minutes means an attacker gets 480 guesses a day, not millions. Against a 10-character password, that's nothing. `skipSuccessfulRequests` means a successful login doesn't count, so Ada isn't locked out by her own good logins.

With `standardHeaders: "draft-8"`, every response tells the client where it stands (a `RateLimit` header with how many are left and when the window resets), and a 429 says how long to wait. Well-behaved clients slow down by themselves.

These limits count per **IP address** by default. Two things about that:

1. **Behind a reverse proxy, every request seems to come from the proxy.** Then *everyone* shares one limit, and one busy minute locks out all customers. The proxy puts the real address in the `X-Forwarded-For` header, and you tell Express to trust exactly one proxy:

   ```ts
   app.set("trust proxy", 1);
   ```

   Exactly one, the number of proxies you really have. Set `true` and an attacker can send their own `X-Forwarded-For` with a fake address, giving them a fresh limit on every request.

2. **The counts live in this app's memory.** Run two copies of the app and each counts separately, so the real limit is double. Restart, and the counts reset. In [[backend/frameworks/express/05-what-real-products-need/044-caching-2|Caching with Redis 2]], with Redis running, the limiter gets a shared store.

For login, attackers spread guesses across many addresses, so per-address limits aren't enough by themselves. A good next step is a second limit keyed on the **email** being tried, so one account can't get 5 guesses from each of a thousand addresses. (The library's docs show how to write a key that combines both; newer versions warn if you use `req.ip` directly in a custom key, and offer a helper that handles IPv6 addresses correctly.)

## Seeing the two limits
<!-- bite: 5f894a57-ba27-4b6c-ad92-eaa0e81789fd -->

The two limits from this step, with the numbers Mama Put uses.

![Two rate limits: everything shares 600 requests per 15 minutes per caller, about 40 a minute; login allows 5 failed attempts per 15 minutes, so the sixth wrong password gets 429 Too Many Requests with RateLimit headers](../../../images/ex-login-limit.svg)

## The TypeScript in this lesson
<!-- bite: aeba8bcf-54e9-4b12-a233-d73d1aa19b77 -->

1. **`import { rateLimit } from "express-rate-limit"`** and **`import helmet from "helmet"`**: Some packages offer a named export (braces), some a default export (no braces). The package's docs tell you which.
2. **`origin: (origin, callback) => { ... }`**: Instead of a fixed value, `cors` accepts a function it calls for every request. You answer by calling `callback(error, allowed)`. This **callback style** is older than promises, and you'll still meet it in many packages.
3. **`callback(null, true)`**: In callback style, the first argument is an error (`null` means "no error") and the second is the answer.

## Your project so far
<!-- bite: d8ea16ca-fa26-4aa8-88e0-abade05cc036 -->

```text
mama-put-api/
├── package.json                  ← helmet, cors, express-rate-limit (multer and file-type for part 2)
└── src/
    ├── app.ts                    ← trust proxy, helmet, cors, generalLimit
    ├── auth/                     ← auth.routes.ts uses loginLimit on /login
    └── shared/
        └── rate-limits.ts        ← NEW: generalLimit, loginLimit, the 429 problem
```

Only the changed files are shown.

## Common mistakes
<!-- bite: 11196784-aa36-446c-bfa9-11253549e557 -->

1. **Thinking CORS protects the API.** It only stops browser pages reading responses. Everything else ignores it.
2. **`cors({ origin: "*" })` with credentials.** Either browsers refuse it, or you've let every site in.
3. **`trust proxy` set to `true`.** Attackers fake `X-Forwarded-For` and get unlimited fresh limits. Set the real number of proxies.
4. **Rate-limiting login like everything else.** Login needs a much stricter limit than reading the menu.

## Check your understanding
<!-- bite: 535351e9-03e1-4118-84f6-8a884dc5df21 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1ead330f" -->
   A phone app and `curl` both call `GET /v2/orders` with Ada's token. Does CORS affect either?

   - [x] No; CORS only applies to browser pages
   - [ ] Yes, both are blocked without Access-Control-Allow-Origin
   - [ ] Only curl is blocked
   - [ ] Only the phone app is blocked

   <details><summary>Answer</summary>

   CORS only applies to JavaScript in a browser page reading a response from another origin. Neither is a browser page, so only authentication and authorization apply.

   </details>

2. <!-- q: open id="af3fcd30" -->
   Why does `loginLimit` use `skipSuccessfulRequests: true`?

   <details><summary>Answer</summary>

   So only *failed* logins count towards the limit. A customer who logs in correctly several times (on two phones, say) isn't locked out, while an attacker guessing wrong burns through 5 attempts fast.

   </details>

3. <!-- q: open id="92e46e28" -->
   You deploy behind a load balancer and forget `trust proxy`. What do customers notice at lunchtime?

   <details><summary>Answer</summary>

   Every request seems to come from the load balancer's address, so all customers share one general limit, and at lunchtime everyone starts getting 429s together.

   </details>

4. <!-- q: exact id="ebae9d33" answer="40" -->
   The general limit is 600 requests per 15 minutes per caller. On average, how many requests a minute is that?

   <details><summary>Answer</summary>

   600 / 15 = 40.

   </details>

5. <!-- q: exact id="9a387cdc" answer="20" -->
   The login limit allows 5 failed attempts per 15 minutes. An attacker tries passwords non-stop for one hour against one account, from one address. At most how many guesses do they get?

   <details><summary>Answer</summary>

   5 per 15-minute window × 4 windows = 20 guesses an hour. A list of 10,000 likely passwords would take over 20 days.

   </details>

## Practice
<!-- bite: a66afbda-8654-4b9d-9e63-9f84c986e8ef -->

1. Add a second login limit keyed on the email address (10 failures per hour per email), so one account can't be guessed from many addresses.
2. From the browser console on any other website, run `fetch("http://localhost:3000/v2/menu").then(r => r.json())`.

**Done when** the sixth wrong password in 15 minutes gets 429 with a `RateLimit` header, the browser console shows a CORS error for the other website, and `curl -sI http://localhost:3000/v2/menu` shows `nosniff` and `Strict-Transport-Security`.

## Before moving on
<!-- bite: d1b1548b-bcdf-4a64-804d-bb2901dfaea9 -->

Browsers get headers that keep them safe, only Mama Put's own websites may read answers in a browser, and guessing passwords is now hopeless.

But nothing limits *how big* or *how slow* a request can be, and Mama wants dish photos, which means accepting files from strangers.

**Next:** [[backend/frameworks/express/04-who-can-do-what/030-security-2|Security 2: Limits, Uploads and the Boring Things]]. Size limits and timeouts, photo uploads checked by their real bytes, and the everyday habits that stop most attacks.

## Related
<!-- bite: b577f9b9-d029-43c7-a231-e63a48624e90 -->

- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]]: the ideas in any framework
- [[backend/frameworks/express/04-who-can-do-what/028-authorization-2|Previous: Authorization 2]]

## About this lesson
<!-- bite: 5ee8ef0c-7ec9-45b0-8e1c-1708c4cbbeff -->

**Level:** Intermediate → Advanced. Lesson 29, part 1 of 2 on security, in [[backend/frameworks/express/index|Express]]. Covers helmet's security headers, what CORS is and isn't (same-origin policy, allow-lists, preflights, exposed headers), general and login rate limits with standard `RateLimit` headers and a 429 problem, and `trust proxy`. Split from the single "Security" lesson on 2026-12-09.

