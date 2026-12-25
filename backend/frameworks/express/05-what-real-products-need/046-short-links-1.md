---
id: cdb50934-cafa-4eae-919c-98bd87ee205d
---

# Short Links 1: Codes, Redirects and Safe Destinations

**A short link is a short address that your server answers by sending the browser somewhere else.**

## Before you start
<!-- bite: f83a61cd-4a9a-4f1a-8097-7878aa402c5e -->

You should have staff roles and `requirePermission` from [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Authorization 1]], validation from [[backend/frameworks/express/02-the-core-backend/008-validation-2|Input Validation 2]], and the cache from [[backend/frameworks/express/05-what-real-products-need/045-caching-2|Caching with Redis 2]].

After this lesson you will be able to:

1. Turn a database sequence into short codes that can never collide.
2. Allow links only to places you trust, so your short links can't be used for phishing.
3. Answer a short link with the right status: 302, 404 or 410.

## What a short link is
<!-- bite: 085207f2-ab32-4058-b272-43232fe12938 -->

Mama is printing 5,000 flyers for the December promo. The link to the promo page is 85 characters long, too long for an SMS and too ugly for paper. Can Mama Put make its own short links? **`mamaput.example/l/4c92` is stored next to a long address, and when someone opens it, the server answers "go there instead" with a redirect.** The short part, `4c92`, is the **code**. Nothing about the long address is in the code; the database remembers which goes with which.

This is part 1 of 2. Here we make codes, check where links may point, and redirect. Part 2 makes redirects fast for a link everyone is clicking at once, and counts the clicks without slowing anything down.

## Where we stopped
<!-- bite: fd5d6897-dff2-4efd-a719-77cd9ac86480 -->

Mama Put's pages have long addresses. The December promo is:

```text
https://mamaput.example/menu?dish=jollof&utm_source=flyer&utm_campaign=december-promo
```

That's 85 characters. An SMS holds 160, and Mama wants to say more than the link. On a flyer, nobody types it.

Caching with Redis 1 made the menu fast with a cache. The same ideas will make short links fast in part 2. First we need the links.

## Think of it like this
<!-- bite: 28c61ed1-edab-423c-b1b1-3b5798589b3b -->

Mama's shop has numbered lockers by the door. She keeps a book: locker 41 holds Ada's order, locker 42 holds Bayo's. A customer only needs to remember "42". The number is short because the book holds everything else.

Mama hands out locker numbers in order, so two customers never get the same one, and she never has to check.

**Where the picture stops working.** A locker holds something. A short link holds only an address, and the server sends you to it without looking at what's there. If anyone could put any address in, they could send Mama's customers anywhere, under Mama's name. Step 4 is about that.

## Terms used in this lesson
<!-- bite: 6d513aa9-be53-460b-bf4b-ae89236c3fbe -->

1. **Code**: This is the short part of a short link, such as `4c92`.
2. **Redirect**: This is an answer that tells the browser to go to another address. It has a 3xx status and a `Location` header.
3. **Base 62**: This is a way of writing numbers with 62 symbols: the digits, then `a` to `z`, then `A` to `Z`. It's how a big number becomes a short code.
4. **Sequence**: This is a Postgres counter that hands out the next number, never the same one twice, even to transactions running at the same moment.
5. **Open redirect**: This is a link on a trusted site that sends people anywhere the link's creator chose. Attackers love them, because the link looks trustworthy.

## Step 1: the numbers
<!-- bite: 8c6f3137-269e-4938-95b8-0cadacec6452 -->

A few rough sums decide the design before any code.

1. **Links**: Mama makes maybe 10,000 a month (flyers, SMS campaigns, one per rider sticker). That's 120,000 a year. At about 200 bytes a row, 24 MB. Nothing for Postgres.
2. **Codes**: with 62 symbols, 4 characters give $62^4 = 14{,}776{,}336$ codes, and 5 give $62^5 = 916{,}132{,}832$. Four characters last a very long time.
3. **Redirects**: about 100 a second at a busy lunchtime, and when a promo goes out by SMS, most of them are for **one** link.

So the table is small, the codes stay short, and the hard part is the redirect for one very popular link. That's part 2.

## Step 2: codes from a sequence
<!-- bite: 9f1bbd0c-17a5-4ee4-b3d5-f0526791ae4b -->

Two ways to make codes:

1. **Random**: pick 5 random characters. Simple, but two links can get the same code. With 100,000 links you'd expect about 5 clashes, out of 916 million possible codes. (That's the **birthday problem**: clashes grow with the *square* of the number of links.) So random codes need a unique index and a retry.
2. **From a sequence**: take the next number from a Postgres sequence and write it in base 62. Different numbers always give different codes. No clash is possible, so nothing to check.

We use the sequence. `src/links/base62.ts`:

```ts
const ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

export function toCode(n: bigint): string {
  let code = "";
  do {
    code = ALPHABET[Number(n % 62n)] + code;
    n /= 62n;
  } while (n > 0n);
  return code;
}

export function fromCode(code: string): bigint {
  let n = 0n;
  for (const ch of code) n = n * 62n + BigInt(ALPHABET.indexOf(ch));
  return n;
}
```

It's the same as writing a number in base 10, digit by digit from the right, with 62 digits instead of 10. `bigint` (the `n` after each number) keeps the arithmetic exact however large the id gets.

## Seeing base 62
<!-- bite: 84e53fb4-6c5c-4281-89e8-3723ff6381cd -->

A few ids from the sequence, and the codes they become.

![Codes from a sequence: id 238,328 (62 cubed) is 1000 in base 62, 238,329 is 1001 and 1,000,000 is 4c92; four characters last until 14,776,335 (ZZZZ), about 121 years at 10,000 links a month; no two ids give the same code](../../../images/ex-base62.svg)

## Step 3: the table
<!-- bite: 252ff367-b3aa-4ebc-b111-6ff10cdbb995 -->

`migrations/019_links.sql`:

```sql
-- Start at 62^3, so every code has at least 4 characters and the first links don't say "we have made 3".
CREATE SEQUENCE link_ids START 238328;

CREATE TABLE links (
  id          bigint      PRIMARY KEY,
  code        text        NOT NULL UNIQUE,
  url         text        NOT NULL CHECK (length(url) <= 2000),
  created_by  bigint      NOT NULL REFERENCES users (id),
  expires_at  timestamptz,                -- a promo can end on its own
  disabled_at timestamptz,                -- staff can switch a link off
  clicks      bigint      NOT NULL DEFAULT 0,
  created_at  timestamptz NOT NULL DEFAULT now()
);
```

`code` is unique even though the sequence already makes clashes impossible. It's cheap, and it guards against a future bug, such as someone changing the alphabet.

Sequential codes have one weakness: they can be guessed in order. Anyone who sees `4c92` can try `4c93`. For public flyer links, that's fine; they're meant to be seen. If links were private (a link to Ada's receipt, say), you would use long random codes, 10 or more characters, with the unique index, so nobody could walk through them.

## Step 4: safe destinations
<!-- bite: 513cb768-48cf-45a3-97ef-73a54e651d3c -->

A redirect sends people wherever the link says, with `mamaput.example` at the front. Picture a phishing message: "Your Mama Put order failed, pay again here: `mamaput.example/l/5xQ2`". It looks real, because it *is* Mama Put's site. It sends Ada to a fake Paystack page. That's an **open redirect**, and it's why short links must check their destinations.

Only staff can create links, but a staff account can be stolen. So links may only point to places Mama trusts, listed in config: `LINK_HOSTS=mamaput.example,www.mamaput.example`.

`src/links/links.schemas.ts`:

```ts
export const CreateLinkSchema = z.object({
  url: z.url().max(2000),
  expiresAt: z.iso.datetime({ offset: true }).optional(),
});
```

and in `links.service.ts`:

```ts
function checkDestination(url: string, allowedHosts: Set<string>) {
  const u = new URL(url);
  if (u.protocol !== "https:") throw ruleBroken("link-not-https", "Short links must go to an https address.");
  if (!allowedHosts.has(u.hostname)) throw ruleBroken("link-host-not-allowed", `Short links can only go to ${[...allowedHosts].join(", ")}.`);
  if (u.username || u.password) throw ruleBroken("link-has-login", "Short links can't carry a username or password.");
}
```

## Step 4: why exact host names
<!-- bite: ba93af1c-f5df-4f00-82f8-7d581d35f301 -->

Compare host names **exactly**, with a `Set`. The obvious shortcuts all let attackers through:

1. **`url.includes("mamaput.example")`** passes `https://evil.example/mamaput.example`.
2. **`hostname.endsWith("mamaput.example")`** passes `evilmamaput.example`. With a real ending like `.com`, anyone can buy such a name.
3. **`url.startsWith("https://mamaput.example")`** passes `https://mamaput.example.evil.example`.

`new URL()` does the hard part: it finds the real host name the browser will use. `https://mamaput.example@evil.example` has the host name `evil.example`, and the `Set` refuses it (the username check catches it too).

And only `https:`. A link to `javascript:alert(1)` or `data:...` runs code in the browser, under our site's name.

## Step 5: creating a link
<!-- bite: fd11e59f-d831-454e-beac-01048b1b2452 -->

The repository takes the next number, makes the code, and inserts both:

```ts
async create(input: { url: string; createdBy: string; expiresAt: Date | null }) {
  const { rows: [{ id }] } = await pool.query<{ id: string }>("SELECT nextval('link_ids')::text AS id");
  const code = toCode(BigInt(id));
  const { rows } = await pool.query<LinkRow>(
    `INSERT INTO links (id, code, url, created_by, expires_at) VALUES ($1, $2, $3, $4, $5) RETURNING *`,
    [id, code, input.url, input.createdBy, input.expiresAt],
  );
  return toLink(rows[0]);
},
```

A sequence never gives the same number twice, even if the `INSERT` then fails. A failed insert leaves a gap in the codes, which is harmless.

The routes, in `links.routes.ts`, behind a new policy action, `links:write`, for staff:

```ts
router.post("/links", requirePermission("links:write"), async (req, res) => {
  const body = validate(CreateLinkSchema, req.body);
  const link = await linksService.create(req.user!, body);
  res.status(201).json({ data: presentLink(link, publicUrl) });   // includes shortUrl: https://mamaput.example/l/4c92
});
router.post("/links/:code/disable", requirePermission("links:write"), async (req, res) => {
  res.json({ data: presentLink(await linksService.disable(req.params.code), publicUrl) });
});
```

and `GET /v2/links` lists them, newest first, with their clicks, using Pagination, Filtering, Searching, Sorting and Field Selection 2's cursor pages.

## Step 6: the redirect
<!-- bite: 45b9555c-f75e-4cfa-8bb7-1331778aeabd -->

The redirect is for people with browsers, holding a flyer. It's mounted in `app.ts` at `/l/:code`, **outside** `/v1` and `/v2`. A printed link lives for years; it can't move when the API gets a new version.

```ts
const CodeParams = z.object({ code: z.string().regex(/^[0-9a-zA-Z]{4,11}$/) });

app.get("/l/:code", async (req, res) => {
  const parsed = CodeParams.safeParse(req.params);
  if (!parsed.success) return res.status(404).type("html").send(notFoundPage);

  const found = await linksService.follow(parsed.data.code);    // one UPDATE ... clicks + 1 ... RETURNING
  res.set("Cache-Control", "no-store");
  switch (found.kind) {
    case "missing": return res.status(404).type("html").send(notFoundPage);
    case "ended":   return res.status(410).type("html").send(endedPage);   // "This promo has ended: see today's menu"
    case "ok":      return res.redirect(302, found.url);
  }
});
```

`follow` counts the click and reads the link in one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = $1
RETURNING url, expires_at, disabled_at
```

and the service decides `ended` from `disabled_at`, or from `expires_at` being in the past. A code of the wrong shape never reaches the database at all.

## Step 6: which status
<!-- bite: 778f8b54-57db-43a5-b3e3-a90eb282b723 -->

Every answer here is chosen on purpose.

1. **302 Found, not 301.** A `301 Moved Permanently` tells the browser to remember the redirect and skip us next time. Then we can't count the click, and we can't switch the link off: a browser that cached it keeps going to the old address. `302` asks every time. `Cache-Control: no-store` makes sure no proxy remembers it either.
2. **410 Gone for an ended link.** `404` says "there's no such thing". `410` says "there was, and it's gone on purpose". The page explains the promo ended and links to today's menu, which is kinder than a dead end.
3. **HTML, not JSON.** Everywhere else, errors are Errors and Structured Responses 1's problem details. These answers go to a person holding a phone, so they get a small page.

## Seeing the answers
<!-- bite: 3768947d-24a0-4490-97a4-3d2e3c473eb8 -->

Every answer `GET /l/:code` can give.

![GET /l/:code: a code of the wrong shape or one we never made is 404; a disabled link or a promo past its end date is 410 Gone; anything else is 302 Found with Location, so the next click comes back to us; 301 would let the browser remember it and skip us](../../../images/ex-redirect-codes.svg)

## The TypeScript in this lesson
<!-- bite: a91c5abb-4743-4038-bcaf-9d520db901fc -->

1. **`62n`, `0n`, `bigint`**: An `n` after a number makes it a `bigint`, a whole number with no size limit. `n /= 62n` divides and drops the remainder, as whole-number division should.
2. **`Number(n % 62n)`**: Turns a small `bigint` back into an ordinary number, to use as an index into the alphabet.
3. **`for (const ch of code)`**: Loops over the characters of a string.
4. **`[...allowedHosts].join(", ")`**: Spreads a `Set` into an array, so it can be joined into a sentence.

## Your project so far
<!-- bite: c7b77464-556a-4d05-897e-0811926030f8 -->

```text
mama-put-api/
├── .env · .env.example           ← NEW: LINK_HOSTS
├── migrations/
│   └── 019_links.sql            ← NEW: link_ids sequence from 238328, links
└── src/
    ├── app.ts                    ← GET /l/:code, outside the versions
    ├── links/
    │   ├── base62.ts             ← NEW: toCode, fromCode
    │   ├── links.schemas.ts      ← NEW: CreateLinkSchema
    │   ├── links.pg-repository.ts ← NEW: create (nextval, then insert), follow, disable, list
    │   ├── links.service.ts      ← NEW: checkDestination, create, follow (missing / ended / ok)
    │   ├── links.presenter.ts    ← NEW: presentLink with shortUrl
    │   └── links.routes.ts       ← NEW: POST /v2/links, GET /v2/links, POST /v2/links/:code/disable
    └── auth/policy.ts            ← NEW action: links:write
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 6dacd3c2-9cc8-45f3-99a4-84106d314975 -->

1. **Random codes without a unique index.** Clashes come sooner than you'd think. Use a sequence, or a unique index and a retry.
2. **Letting links point anywhere.** That's an open redirect, a gift to phishers. Allow-list the hosts.
3. **Checking hosts with `includes`, `startsWith` or `endsWith`.** Each one has an easy way round it. Parse with `new URL()` and compare exactly.
4. **Redirecting with 301.** Browsers remember it, so clicks stop reaching you and switched-off links keep working.
5. **Putting short links under `/v2`.** Printed links last for years. Keep them outside the API's versions.

## Check your understanding
<!-- bite: 49da7fb6-905a-41ba-8fba-b6164478e567 -->

Try each one before you open the answer.

1. <!-- q: open id="e03ce81e" -->
   Write 1,000,000 in base 62 with the alphabet `0-9`, `a-z`, `A-Z`. Show each division.

   <details><summary>Answer</summary>

   1,000,000 ÷ 62 = 16,129 remainder 2. 16,129 ÷ 62 = 260 remainder 9. 260 ÷ 62 = 4 remainder 12. 4 ÷ 62 = 0 remainder 4. Reading the remainders from last to first: 4, 12, 9, 2. In the alphabet, 12 is `c`, so the code is `4c92`.

   </details>

2. <!-- q: mcq id="f0147dd9" -->
   Why does the sequence start at 238,328?

   - [x] It's $62^3$, the first number with four base-62 digits, so every code has at least 4 characters
   - [ ] It's the largest number a 4-character code can hold
   - [ ] Postgres sequences can't start at 1
   - [ ] So the codes look random

   <details><summary>Answer</summary>

   $62^3 = 238{,}328$ is `1000` in base 62, the first 4-character code. Starting there means every code is at least 4 characters, and the first link isn't `1`, which would tell everyone how few links exist.

   </details>

3. <!-- q: mcq id="233d472d" -->
   `LINK_HOSTS` is `mamaput.example`. Which destination does `checkDestination` accept?

   - [x] `https://mamaput.example/menu?promo=dec`
   - [ ] `https://mamaput.example.evil.example/pay`
   - [ ] `https://evilmamaput.example/pay`
   - [ ] `http://mamaput.example/menu`

   <details><summary>Answer</summary>

   Only the first. The second's host is `mamaput.example.evil.example` and the third's is `evilmamaput.example`, neither of which is exactly `mamaput.example`. The fourth is `http:`, not `https:`.

   </details>

4. <!-- q: open id="5da285e6" -->
   A promo link was redirected with `301` for a week. Then staff disabled it. Why do some customers still reach the old promo page?

   <details><summary>Answer</summary>

   A `301` tells browsers the move is permanent, so they remember it and go straight to the old page without asking us again. Our server never sees those clicks, so it can't answer `410`. A `302` makes the browser ask every time.

   </details>

5. <!-- q: mcq id="92b6f5ec" -->
   A customer opens a short link for a promo that ended yesterday. What does the server answer?

   - [x] 410 Gone, with a page pointing to today's menu
   - [ ] 404 Not Found
   - [ ] 302 to the promo page anyway
   - [ ] 400 Bad Request

   <details><summary>Answer</summary>

   410 Gone. The link existed and ended on purpose, and 410 says exactly that. The page helps the customer find today's menu instead of leaving them at a dead end.

   </details>

## Practice
<!-- bite: a359b592-5654-4d56-9fb5-da83e82558be -->

1. Add the migration, `base62.ts` with a test that 100,000 ids give 100,000 different codes that decode back, and the links feature.
2. Mount `GET /l/:code` and make the 404 and 410 pages.
3. Try to create links to the five destinations from question 3 and the step 4 list, plus `javascript:alert(1)`.

**Done when** only the `https://mamaput.example/...` destination is accepted; `curl -i` on a new link shows `302` with the right `Location`; a disabled link and an expired one both give `410`; a code like `ab!` gives `404` without a database query; and `GET /v2/links` shows the click count going up.

## Before moving on
<!-- bite: 1293b3d1-804f-4ad8-a99f-6a32214a759b -->

Mama Put can now make short links that never clash, only go where Mama trusts, and end politely when a promo is over.

But each click is a Postgres read and a write on the same row. When Mama sends the promo SMS to 20,000 customers at noon, one link gets hundreds of clicks a second, and all of them queue for that one row.

**Next:** [[backend/frameworks/express/05-what-real-products-need/047-short-links-2|Short Links 2: Hot Links, Click Counts and Many Servers]]. A cache in two levels for the link everyone wants, and clicks counted in memory and written once a second.

## Related
<!-- bite: 263a755a-fabf-44db-ab3a-344ae6006222 -->

- [[backend/16-build-real-systems/01-a-url-shortener/index|A URL Shortener]]: the same design, measured, in the core
- [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1]]: the other habits that keep Mama Put's name from being used against its customers
- [[backend/frameworks/express/05-what-real-products-need/045-caching-2|Previous: Caching with Redis 2]]

## About this lesson
<!-- bite: 9911d4d4-5acf-43c0-ae73-32de81e039fc -->

**Level:** Intermediate. Lesson 46, part 1 of 2 on short links, in [[backend/frameworks/express/index|Express]]. Covers base-62 codes from a Postgres sequence, why not random codes, open redirects and exact host allow-lists, versionless redirect routes, and choosing 302, 404 and 410. Added on 2026-12-10 as one of the missing Mama Put steps (a stage-12 system from the core). Written against Express 5, zod 4 and PostgreSQL 17; not run yet (see the subject's live-run list).
