---
id: 7a3682a6-56d2-431c-af29-833b2d68e44e
---

# Short Links 1: Codes, Redirects and Safe Destinations

**A short link is a short address that your server answers by sending the browser somewhere else.**

## Before you start
<!-- bite: c838e04d-ed48-49f2-a3f2-9207e4f17cc0 -->

You should have staff roles and `require_permission` from [[backend/frameworks/fastapi/04-who-can-do-what/028-authorization-1|Authorization 1]], validation from [[backend/frameworks/fastapi/02-the-core-backend/008-validation-2|Input Validation 2]], and the cache from [[backend/frameworks/fastapi/05-what-real-products-need/045-caching-2|Caching with Redis 2]].

After this lesson you will be able to:

1. Turn a database sequence into short codes that can never collide.
2. Allow links only to places you trust, validated in Pydantic, so your short links can't be used for phishing.
3. Answer a short link with the right status: 302, 404 or 410 — choosing 302 deliberately, because Starlette's redirect defaults to 307.

## What a short link is
<!-- bite: 3c66e4cd-55c3-4145-8706-eeae6491dfad -->

Mama is printing 5,000 flyers for the December promo. The link to the promo page is 85 characters long, too long for an SMS and too ugly for paper. Can Mama Put make its own short links? **`mamaput.example/l/4c92` is stored next to a long address, and when someone opens it, the server answers "go there instead" with a redirect.** The short part, `4c92`, is the **code**. Nothing about the long address is in the code; the database remembers which goes with which.

This is part 1 of 2. Here we make codes, check where links may point, and redirect. Part 2 makes redirects fast for a link everyone is clicking at once, and counts the clicks without slowing anything down.

## Where we stopped
<!-- bite: 59b9a095-c517-4428-b6c4-cf628332df18 -->

Mama Put's pages have long addresses. The December promo is:

```text
https://mamaput.example/menu?dish=jollof&utm_source=flyer&utm_campaign=december-promo
```

That's 85 characters. An SMS holds 160, and Mama wants to say more than the link. On a flyer, nobody types it.

Caching with Redis 1 made the menu fast with a cache. The same ideas will make short links fast in part 2. First we need the links.

## Think of it like this
<!-- bite: 273779b1-df43-4f97-978b-18d0ca142389 -->

Mama's shop has numbered lockers by the door. She keeps a book: locker 41 holds Ada's order, locker 42 holds Bayo's. A customer only needs to remember "42". The number is short because the book holds everything else.

Mama hands out locker numbers in order, so two customers never get the same one, and she never has to check.

**Where the picture stops working.** A locker holds something. A short link holds only an address, and the server sends you to it without looking at what's there. If anyone could put any address in, they could send Mama's customers anywhere, under Mama's name. Step 4 is about that.

## Terms used in this lesson
<!-- bite: 8937a7c9-98d8-45be-9a68-2207c78fb5d3 -->

1. **Code**: This is the short part of a short link, such as `4c92`.
2. **Redirect**: This is an answer that tells the browser to go to another address. It has a 3xx status and a `Location` header.
3. **Base 62**: This is a way of writing numbers with 62 symbols: the digits, then `a` to `z`, then `A` to `Z`. It's how a big number becomes a short code.
4. **Sequence**: This is a Postgres counter that hands out the next number, never the same one twice, even to transactions running at the same moment.
5. **Open redirect**: This is a link on a trusted site that sends people anywhere the link's creator chose. Attackers love them, because the link looks trustworthy.

## Step 1: the numbers
<!-- bite: bc5a8a41-ef97-40c9-b6c7-7ddf52ce1129 -->

A few rough sums decide the design before any code.

1. **Links**: Mama makes maybe 10,000 a month (flyers, SMS campaigns, one per rider sticker). That's 120,000 a year (10,000 × 12). At about 200 bytes a row, 24 MB. Nothing for Postgres.
2. **Codes**: with 62 symbols, 4 characters give 62^4 = 14,776,336 codes, and 5 give 62^5 = 916,132,832. Four characters last a very long time.
3. **Redirects**: about 100 a second at a busy lunchtime, and when a promo goes out by SMS, most of them are for **one** link.

So the table is small, the codes stay short, and the hard part is the redirect for one very popular link. That's part 2.

## Step 2: codes from a sequence
<!-- bite: 003594c1-84aa-4bd8-872a-55c4eec9e37e -->

Two ways to make codes:

1. **Random**: pick 5 random characters. Simple, but two links can get the same code. With 100,000 links you'd expect about 5 clashes, out of 916 million possible codes. (That's the **birthday problem**: clashes grow with the *square* of the number of links.) So random codes need a unique index and a retry.
2. **From a sequence**: take the next number from a Postgres sequence and write it in base 62. Different numbers always give different codes. No clash is possible, so nothing to check.

We use the sequence. `app/links/base62.py` — Python integers have no size limit, so unlike JavaScript this needs no `BigInt` ceremony:

```python
ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def to_code(n: int) -> str:
    code = ""
    while True:
        n, rem = divmod(n, 62)
        code = ALPHABET[rem] + code
        if n == 0:
            return code


def from_code(code: str) -> int:
    n = 0
    for ch in code:
        n = n * 62 + ALPHABET.index(ch)
    return n
```

It's the same as writing a number in base 10, digit by digit from the right, with 62 digits instead of 10.

## Seeing base 62
<!-- bite: 4259b4c9-ff4d-44b3-8408-661336be321f -->

A few ids from the sequence, and the codes they become.

![Codes from a sequence: id 238,328 (62 cubed) is 1000 in base 62, 238,329 is 1001 and 1,000,000 is 4c92; four characters last until 14,776,335, the final four-character code; no two ids give the same code](../../../images/fa-base62.svg)

## Step 3: the table
<!-- bite: 1c412869-5425-44df-b0ed-72cf7690a1fe -->

`migrations/017_links.sql` (the next number after `016_reconciliation_reports.sql`):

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

## Step 4: safe destinations, validated in Pydantic
<!-- bite: b5b684c4-7b00-4bff-b7f5-f00436b18c6e -->

A redirect sends people wherever the link says, with `mamaput.example` at the front. Picture a phishing message: "Your Mama Put order failed, pay again here: `mamaput.example/l/5xQ2`". It looks real, because it *is* Mama Put's site. It sends Ada to a fake Paystack page. That's an **open redirect**, and it's why short links must check their destinations.

Only staff can create links, but a staff account can be stolen. So links may only point to places Mama trusts, listed in config: `LINK_HOSTS=mamaput.example,www.mamaput.example`. In this subject the check lives in the Pydantic model itself, so an untrusted destination is refused at the door with the usual 422 `validation_failed` shape:

`app/links/schemas.py`:

```python
import os
from urllib.parse import urlsplit

from pydantic import BaseModel, Field, field_validator

ALLOWED_HOSTS = frozenset(
    h.strip() for h in os.environ.get("LINK_HOSTS", "mamaput.example,www.mamaput.example").split(",") if h.strip()
)


class CreateLinkIn(BaseModel):
    url: str = Field(max_length=2000)
    expires_at: datetime | None = None

    @field_validator("url", mode="after")
    @classmethod
    def destination_must_be_trusted(cls, value: str) -> str:
        parts = urlsplit(value)
        if parts.scheme != "https":
            raise ValueError("Short links must go to an https address.")
        if parts.username or parts.password:
            raise ValueError("Short links can't carry a username or password.")
        if (parts.hostname or "") not in ALLOWED_HOSTS:
            raise ValueError(f"Short links can only go to {', '.join(sorted(ALLOWED_HOSTS))}.")
        return value
```

Why `urlsplit` and an **exact** set membership test? The obvious shortcuts all let attackers through:

1. **`"mamaput.example" in url`** passes `https://evil.example/mamaput.example`.
2. **`hostname.endswith("mamaput.example")`** passes `evilmamaput.example`. With a real ending like `.com`, anyone can buy such a name.
3. **`url.startswith("https://mamaput.example")`** passes `https://mamaput.example.evil.example`.

`urlsplit` does the hard part: it finds the real host name the browser will use. `https://mamaput.example@evil.example` has host name `evil.example`, and the set refuses it (the username check catches it too).

And only `https`. A link to `javascript:alert(1)` or `data:...` runs code in the browser, under our site's name.

One honest wrinkle: `ALLOWED_HOSTS` is read at import time, so changing `LINK_HOSTS` means a restart — which is true of most config in this app, and tests set the env before importing. The service re-checks nothing; the door is the one place destinations are judged.

## Step 4 (continued): why exact host names
<!-- bite: b3bcf902-fa7c-4004-a615-1cdd02259134 -->

Compare host names **exactly**, with a `frozenset`. That's the whole of Step 4's security, and it sits in the model for the same reason Input Validation 2 puts shapes in models: a check in one handler is a check someone forgets in the next. Every route that creates a link goes through `CreateLinkIn`, so there is exactly one door, and it is shut.

## Step 5: creating a link
<!-- bite: a8207c68-3588-4180-aa69-f241395e9423 -->

The repository takes the next number, makes the code, and inserts both:

```python
async def create(self, *, url: str, created_by: int, expires_at: datetime | None) -> Link:
    async with self._pool.acquire() as conn:
        link_id = await conn.fetchval("SELECT nextval('link_ids')")
        code = to_code(link_id)
        row = await conn.fetchrow(
            """INSERT INTO links (id, code, url, created_by, expires_at)
               VALUES ($1, $2, $3, $4, $5) RETURNING *""",
            link_id, code, url, created_by, expires_at,
        )
        return to_link(row)
```

A sequence never gives the same number twice, even if the `INSERT` then fails. A failed insert leaves a gap in the codes, which is harmless.

The management routes, in `app/links/routes.py`, behind a new policy action, `links:write`, for staff (the `Action` literal and `RULES` gain it together, and Authorization 1's gap test proves they stayed in step), mounted per version like every other feature, legacy/`/v1`/`/v2`:

```python
@links_router.post("/links", status_code=201, response_model=Envelope[LinkOut])
async def create_link(body: CreateLinkIn, staff: AuthUser = Depends(require_permission("links:write"))):
    return {"data": await links_service.create(staff, body)}     # includes short_url


@links_router.post("/links/{code}/disable", response_model=Envelope[LinkOut])
async def disable_link(code: str, staff: AuthUser = Depends(require_permission("links:write"))):
    return {"data": await links_service.disable(code)}
```

and `GET /links` lists them, newest first, with their clicks, using Listing 2's cursor pages. These three operations across three mounts, plus the redirect route below, take the contract pin 85 → **95** on regeneration.

## Step 6: the redirect — outside the versions, 302 chosen on purpose
<!-- bite: 69af0df2-c077-455f-b4b3-aaf31a35fecc -->

The redirect is for people with browsers, holding a flyer. It's mounted in the factory at `/l/{code}`, **outside** `/v1` and `/v2` and outside the versioned mounts entirely. A printed link lives for years; it can't move when the API gets a new version. (It also stays out of the generated OpenAPI document's versioning story: `include_in_schema=False`, one operation, counted once in the pin above.)

Starlette's `RedirectResponse` defaults to **307 Temporary Redirect**, which preserves the request method — the right default for API redirects, and the wrong one here. A flyer link is a `GET` that should stay a `GET`, and the status must be **302**, chosen explicitly:

```python
import re

from fastapi.responses import HTMLResponse, RedirectResponse

CODE_RE = re.compile(r"^[0-9a-zA-Z]{4,11}$")
NOT_FOUND_PAGE = "<h1>That link doesn't exist</h1><p>Check the code and try again.</p>"
ENDED_PAGE = "<h1>This promo has ended</h1><p><a href=\"https://mamaput.example/menu\">See today's menu</a></p>"


@app.get("/l/{code}", include_in_schema=False)
async def follow_link(code: str):
    if not CODE_RE.match(code):
        return HTMLResponse(NOT_FOUND_PAGE, status_code=404)          # never reaches the database

    found = await links_service.follow(code)                          # one UPDATE ... clicks + 1 ... RETURNING
    if found.kind == "missing":
        return HTMLResponse(NOT_FOUND_PAGE, status_code=404)
    if found.kind == "ended":
        return HTMLResponse(ENDED_PAGE, status_code=410)              # "This promo has ended: see today's menu"
    return RedirectResponse(found.url, status_code=302, headers={"Cache-Control": "no-store"})
```

`follow` counts the click and reads the link in one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = $1
RETURNING url, expires_at, disabled_at
```

and the service decides `ended` from `disabled_at`, or from `expires_at` being in the past. A code of the wrong shape never reaches the database at all.

Every answer here is chosen on purpose:

1. **302 Found, not 301.** A `301 Moved Permanently` tells the browser to remember the redirect and skip us next time. Then we can't count the click, and we can't switch the link off: a browser that cached it keeps going to the old address. `302` asks every time. `Cache-Control: no-store` makes sure no proxy remembers it either. (And 302, not Starlette's 307 default: 307 preserves method and is meant for form/API redirects that must not change; a short link has no method to preserve, and 302 is what every browser treats as the plain "go there instead" answer.)
2. **410 Gone for an ended link.** `404` says "there's no such thing". `410` says "there was, and it's gone on purpose". The page explains the promo ended and links to today's menu, which is kinder than a dead end.
3. **HTML, not JSON.** Everywhere else, errors are `application/problem+json`. These answers go to a person holding a phone, so they get a small page.

## Seeing the answers
<!-- bite: 5fc852da-7fb0-45a9-af1c-24bf47e3ea80 -->

Every answer `GET /l/{code}` can give.

![GET /l/{code} outside the versions: a code of the wrong shape or one we never made is 404; a disabled link or a promo past its end date is 410 Gone; anything else is a hand-built 302 Found with Location (Starlette defaults to 307, so 302 is chosen deliberately), so the next click comes back to us; 301 would let the browser remember it and skip us](../../../images/fa-redirect-codes.svg)

## The Python in this lesson
<!-- bite: fe0a7f3e-1c19-4310-831b-a0ed8ccb732f -->

1. **`divmod(n, 62)`**: One call giving quotient and remainder together — exactly the two halves of a base-62 digit step, no floor-division-plus-modulo pair to keep in sync.
2. **`conn.fetchval("SELECT nextval('link_ids')")`**: asyncpg returns the sequence's next number as a Python `int`. The sequence, not the app, is the uniqueness guarantee.
3. **`urlsplit(value).hostname`**: `urllib.parse` extracts the host the browser will actually use, lower-cased — the value the exact set membership test compares.
4. **`RedirectResponse(url, status_code=302)`**: The status is a required choice, not a default: omitting it silently gets Starlette's 307.
5. **`CODE_RE.match(code)` before any query**: Shape first, database second — made-up codes like `ab!` cost a regex, not a round trip.

## Your project so far
<!-- bite: 9d78991b-bcaa-4217-9ad2-e1a5d4cbc28b -->

```text
mama-put/
├── .env · .env.example           ← NEW settings: LINK_HOSTS
├── migrations/
│   └── 017_links.sql             ← NEW: link_ids sequence from 238328, links
├── openapi.json                  ← regenerated: 95 operations (links x3 mounts, redirect x1)
└── app/
    ├── factory.py                ← GET /l/{code} redirect, outside the versions
    ├── auth/
    │   └── policy.py             ← NEW action: links:write (staff)
    └── links/
        ├── base62.py             ← NEW: to_code, from_code
        ├── schemas.py            ← NEW: CreateLinkIn (https + exact-host validator)
        ├── pg_repository.py      ← NEW: create (nextval, then insert), follow, disable, list
        ├── service.py            ← NEW: create, follow (missing / ended / ok), disable
        ├── presenter.py          ← NEW: LinkOut with short_url
        └── routes.py             ← NEW: POST /links, GET /links, POST /links/{code}/disable
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 1437db2a-d168-4cdd-b4a9-8f2822c058d3 -->

1. **Random codes without a unique index.** Clashes come sooner than you'd think. Use a sequence, or a unique index and a retry.
2. **Letting links point anywhere.** That's an open redirect, a gift to phishers. Allow-list the hosts.
3. **Checking hosts with `in`, `startswith` or `endswith`.** Each one has an easy way round it. Parse with `urlsplit` and compare exactly.
4. **Accepting Starlette's default 307, or redirecting with 301.** 307 is for method-preserving API redirects; 301 is remembered by browsers, so clicks stop reaching you and switched-off links keep working. Write `status_code=302`.
5. **Putting short links under `/v2`.** Printed links last for years. Keep them outside the API's versions.

## Check your understanding
<!-- bite: b78cd3d1-ef92-4d1c-8e74-32b3741c0a62 -->

Try each one before you open the answer.

1. <!-- q: open id="e78ff1a6" -->
   Write 1,000,000 in base 62 with the alphabet `0-9`, `a-z`, `A-Z`. Show each division.

   <details><summary>Answer</summary>

   1,000,000 ÷ 62 = 16,129 remainder 2. 16,129 ÷ 62 = 260 remainder 9. 260 ÷ 62 = 4 remainder 12. 4 ÷ 62 = 0 remainder 4. Reading the remainders from last to first: 4, 12, 9, 2. In the alphabet, 12 is `c`, so the code is `4c92`.

   </details>

2. <!-- q: mcq id="0b966b3d" -->
   Why does the sequence start at 238,328?

   - [x] It's 62^3, the first number with four base-62 digits, so every code has at least 4 characters
   - [ ] It's the largest number a 4-character code can hold
   - [ ] Postgres sequences can't start at 1
   - [ ] So the codes look random

   <details><summary>Answer</summary>

   62^3 = 238,328 is `1000` in base 62, the first 4-character code. Starting there means every code is at least 4 characters, and the first link isn't `1`, which would tell everyone how few links exist.

   </details>

3. <!-- q: mcq id="cdd183fc" -->
   `LINK_HOSTS` is `mamaput.example`. Which destination does `CreateLinkIn` accept?

   - [x] `https://mamaput.example/menu?promo=dec`
   - [ ] `https://mamaput.example.evil.example/pay`
   - [ ] `https://evilmamaput.example/pay`
   - [ ] `http://mamaput.example/menu`

   <details><summary>Answer</summary>

   Only the first. The second's host is `mamaput.example.evil.example` and the third's is `evilmamaput.example`, neither of which is exactly `mamaput.example`. The fourth is `http`, not `https`.

   </details>

4. <!-- q: open id="6b33c243" -->
   A promo link was redirected with `301` for a week. Then staff disabled it. Why do some customers still reach the old promo page?

   <details><summary>Answer</summary>

   A `301` tells browsers the move is permanent, so they remember it and go straight to the old page without asking us again. Our server never sees those clicks, so it can't answer `410`. A `302` makes the browser ask every time.

   </details>

5. <!-- q: mcq id="41fc9b6b" -->
   A customer opens a short link for a promo that ended yesterday. What does the server answer?

   - [x] 410 Gone, with a page pointing to today's menu
   - [ ] 404 Not Found
   - [ ] 302 to the promo page anyway
   - [ ] 400 Bad Request

   <details><summary>Answer</summary>

   410 Gone. The link existed and ended on purpose, and 410 says exactly that. The page helps the customer find today's menu instead of leaving them at a dead end.

   </details>

## Practice
<!-- bite: 1cd9e643-b990-4821-b85d-59ee6fa90cc8 -->

1. Add the migration, `base62.py` with a test that 100,000 ids give 100,000 different codes that decode back, and the links feature.
2. Mount `GET /l/{code}` and make the 404 and 410 pages.
3. Try to create links to the five destinations from question 3 and the Step 4 list, plus `javascript:alert(1)`.

**Done when** only the `https://mamaput.example/...` destination is accepted; `curl -i` on a new link shows `302` with the right `Location`; a disabled link and an expired one both give `410`; a code like `ab!` gives `404` without a database query; and `GET /v2/links` shows the click count going up.

## Before moving on
<!-- bite: acd27015-020d-4a0c-a49d-2c01f6f40394 -->

Mama Put can now make short links that never clash, only go where Mama trusts, and end politely when a promo is over.

But each click is a Postgres read and a write on the same row. When Mama sends the promo SMS to 20,000 customers at noon, one link gets hundreds of clicks a second, and all of them queue for that one row.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/047-short-links-2|Short Links 2: Hot Links, Click Counts and Many Servers]]. A cache in two levels for the link everyone wants, and clicks counted in memory and written once a second.

## Related
<!-- bite: d003dcd6-95fb-443d-8cda-7e1924a6b26e -->

- [[backend/16-build-real-systems/01-a-url-shortener/index|A URL Shortener]] — the same design, measured, in the core
- [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Security 1]] — the other habits that keep Mama Put's name from being used against its customers
- [[backend/frameworks/fastapi/05-what-real-products-need/045-caching-2|Previous: Caching with Redis 2]]

## About this lesson
<!-- bite: 319f371e-1fd4-4483-acd0-c47e281afea4 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/046-short-links-1|Short Links 1]] in FastAPI/Pydantic/asyncpg idiom, and not run. Adaptations pinned: codes come from a Postgres sequence via asyncpg `fetchval("SELECT nextval('link_ids')")` and a Python `divmod` base-62 (unbounded ints, no bigint dance); destination safety is an exact-host allow-list inside a Pydantic `field_validator` using `urlsplit(...).hostname` membership in a `frozenset` from `LINK_HOSTS`, refused at the door as 422 rather than by a service rule; the redirect route lives outside the versioned mounts in the factory, and its status is written as `RedirectResponse(..., status_code=302)` deliberately because Starlette defaults to 307. Management routes ×3 mounts plus the one redirect take the contract pin 85 → 95. Migration added: `017_links.sql`. Live-check risks: `urlsplit` host extraction on userinfo/port edge cases, `nextval` return type through asyncpg, `HTMLResponse`/`RedirectResponse` header behaviour through this subject's middleware stack, and the code-shape regex running before any database work as claimed.
- **Level:** Intermediate → Advanced. Lesson 46, part 1 of 2 on short links, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers base-62 codes from a Postgres sequence, why not random codes, open redirects and exact host allow-lists in Pydantic validation, versionless redirect routes with a deliberately chosen 302, and 404/410 answers.
