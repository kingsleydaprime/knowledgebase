---
id: 0a4b7a09-f6ef-42d7-908a-8d5624bc50e6
---

# Short Links 1: Codes, Redirects and Safe Destinations

**A short link is a short code we mint that maps, in our table, to a long address — and a redirect route that sends the browser there.**

## Before you start
<!-- bite: 23907266-e0c4-41f3-b724-f3342f294d03 -->

You should have honest caching from [[backend/frameworks/flask/05-what-real-products-need/045-caching-2|Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]], and the pydantic door from Input Validation 1 (untrusted destinations are refused there, at 400 in this subject's dialect).

After this lesson you will be able to:

1. Mint short codes from a Postgres sequence in base 62 — collision-free by construction.
2. Validate destinations by exact host name in the pydantic guard, so a short link can't be turned into a phishing redirect.
3. Answer redirects deliberately: hand-chosen 302 (Flask's default, verified and still stated), 404 for never-made codes, 410 for ended ones — mounted once, outside the versioned API, following the payments precedent.

## What a short link is
<!-- bite: 47ad8227-727a-4594-a765-9885252c7d2d -->

A flyer can carry a short address people actually type: `mamaput.example/l/4c92`. So how do we mint codes that never collide, send browsers to the right place with the right status, and stop a short link becoming an open redirect anyone can abuse? The code is the product: printable on a flyer, speakable on the radio, unforgeable into someone else's destination because the mapping lives in our database, not in the code itself.

This is part 1 of 2. Here we mint codes, guard destinations, and answer redirects correctly. Part 2 puts a local cache in front of a hot link and counts clicks behind a flush loop.

## Where we stopped
<!-- bite: e41bb97a-71c8-4760-93b1-5f49d099e104 -->

Caching 2 ended with the menu prompt and the limits shared. Meanwhile Mama prints flyers with a long URL nobody types, and SMS promos carry links that break in copy-paste. She wants `mamaput.example/l/4c92` on paper — short enough to read off a poster, and pointing only where Mama says.

## Think of it like this
<!-- bite: 53911d91-f090-48af-9156-d92fce59b5a1 -->

A short link is a cloakroom ticket. You hand over your bag (the long address), the attendant writes a number on a stub (`4c92`), and later anyone holding the stub gets the bag back. The stub itself says nothing about what's inside — steal the stub and you still need our counter to redeem it, and the counter's book decides what you may take.

**Where the picture stops working.** A cloakroom ticket points back at our own counter; a redirect points the browser *away*, to an address chosen when the link was made. If that address could be chosen by an attacker, the ticket becomes a weapon with our name on it. Step 4 is the attendant checking the bag really belongs to the shop.

## Terms used in this lesson
<!-- bite: 422e5f13-9b6f-4b46-aa8e-a29ed9d096c8 -->

1. **Code**: This is the short string in the URL, like `4c92`. It names the link's row; it does not encode the destination.
2. **Open redirect**: This is a redirect that sends people to an attacker-chosen address under a trusted name. It is how a real-looking `mamaput.example/l/…` link phishing-pages Ada.
3. **302 / 404 / 410**: These are the three answers this lesson chooses deliberately: Found (go there, and come back next time), Not Found (never existed), Gone (existed, ended on purpose).

## Step 1: the numbers
<!-- bite: 7bd3ffe7-0590-45c6-94c8-e98e4f108bf4 -->

A few rough sums decide the design before any code.

1. **Links**: Mama makes maybe 10,000 a month (flyers, SMS campaigns, one per rider sticker). That's 120,000 a year (10,000 × 12). At about 200 bytes a row, 24 MB. Nothing for Postgres.
2. **Codes**: with 62 symbols, 4 characters give 62^4 = 14,776,336 codes, and 5 give 62^5 = 916,132,832. Four characters last a very long time.
3. **Redirects**: about 100 a second at a busy lunchtime, and when a promo goes out by SMS, most of them are for **one** link.

So the table is small, the codes stay short, and the hard part is the redirect for one very popular link. That's part 2.

## Step 2: codes from a sequence
<!-- bite: 976a1dbf-8bd5-4392-93e5-18e66253a9c2 -->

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
<!-- bite: 660dd5ce-5a42-4e48-8452-018de8ea7174 -->

A few ids from the sequence, and the codes they become.

![Codes from a Postgres sequence: id 238328 (62 cubed, where the sequence starts) is 1000 in base 62, 238329 is 1001 and 1,000,000 is 4c92; four characters run until 14,776,335, the last four-character code; nextval never repeats so no two ids give the same code and no clash retry exists](../../../images/fl-base62.svg)

## Step 3: the table
<!-- bite: 8dd621df-10be-4bac-aced-ae9d24eb58f1 -->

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

## Step 4: safe destinations, validated in the pydantic guard
<!-- bite: 9e7adde1-f25d-4113-b116-696583e4cd45 -->

A redirect sends people wherever the link says, with `mamaput.example` at the front. Picture a phishing message: "Your Mama Put order failed, pay again here: `mamaput.example/l/5xQ2`". It looks real, because it *is* Mama Put's site. It sends Ada to a fake Paystack page. That's an **open redirect**, and it's why short links must check their destinations.

Only staff can create links, but a staff account can be stolen. So links may only point to places Mama trusts, listed in config: `LINK_HOSTS=mamaput.example,www.mamaput.example`. In this subject the check lives in the Pydantic model itself, so an untrusted destination is refused at the door with this subject's usual **400** `invalid-request` shape (the guard's door since Input Validation 1 — the FastAPI sibling's 422 is its own dialect, not ours):

`app/links/schemas.py`:

```python
import os
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator

ALLOWED_HOSTS = frozenset(
    h.strip() for h in os.environ.get("LINK_HOSTS", "mamaput.example,www.mamaput.example").split(",") if h.strip()
)


class CreateLinkIn(BaseModel):
    model_config = ConfigDict(extra="ignore")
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
2. **`hostname.endswith("mamaput.example")`** passes `evilmamaput.example`, a domain anyone can buy.
3. **`url.startswith("https://mamaput.example")`** passes `https://mamaput.example.evil.example`.

`urlsplit` does the hard part: it finds the real host name the browser will use. `https://mamaput.example@evil.example` has host name `evil.example`, and the set refuses it (the username check catches it too).

And only `https`. A link to `javascript:alert(1)` or `data:...` runs code in the browser, under our site's name.

One honest wrinkle: `ALLOWED_HOSTS` is read at import time, so changing `LINK_HOSTS` means a restart — which is true of most config in this app, and tests set the env before importing. The service re-checks nothing; the door is the one place destinations are judged.

## Step 4 (continued): why exact host names
<!-- bite: ca397a76-b4d3-49fa-9169-5fdfb477a7e1 -->

Compare host names **exactly**, with a `frozenset`. That's the whole of Step 4's security, and it sits in the model for the same reason Input Validation 2 puts shapes in models: a check in one handler is a check someone forgets in the next. Every route that creates a link goes through `CreateLinkIn`, so there is exactly one door, and it is shut.

## Step 5: creating a link
<!-- bite: 2543d053-04e0-4e65-b3ca-30f21291ccb6 -->

The repository takes the next number, makes the code, and inserts both — sync psycopg as usual:

```python
def create(self, *, url: str, created_by: int, expires_at) -> dict:
    with self._pool.connection() as conn:
        link_id = conn.execute("SELECT nextval('link_ids')").fetchone()[0]
        code = to_code(link_id)
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "INSERT INTO links (id, code, url, created_by, expires_at) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING id, code, url, created_by, "
                "expires_at, disabled_at, clicks, created_at",
                (link_id, code, url, created_by, expires_at),
            )
            row = cur.fetchone()
        conn.commit()
        return to_link(row)
```

A sequence never gives the same number twice, even if the `INSERT` then fails. A failed insert leaves a gap in the codes, which is harmless.

The management routes, in `app/links/routes.py`, behind a new policy action, `links:write`, for staff (the `Action` literal and `PERMISSIONS` gain it together, and Authorization 1's gap test proves they stayed in step), mounted **once, unversioned** — this subject's payments precedent from Payments and Webhooks 1: the orders blueprint was never versioned, and newer feature blueprints follow it rather than the menu's three mounts:

```python
@links_bp.post("/links")
@require_permission("links:write")
def create_link():
    body = parse_body(CreateLinkIn)
    return ok(links_service.create(g.current_user, body), status=201)


@links_bp.post("/links/<code>/disable")
@require_permission("links:write")
def disable_link(code):
    return ok(links_service.disable(code))
```

and `GET /links` lists them, newest first, with their clicks, by id cursor. These three operations take the contract pin 46 → **49** on regeneration.

## Step 6: the redirect — outside the versions, 302 chosen on purpose
<!-- bite: 7c2d961c-f493-4e88-94a4-38db8cb422fd -->

The redirect is for people with browsers, holding a flyer. It's a blueprint mounted once in `create_app` at `/l/<code>`, **outside** every versioned mount. A printed link lives for years; it can't move when the API gets a new version. (It also stays out of the flasgger document entirely — no `@swag_from`, like the Paystack webhook in Payments and Webhooks 2, whose shape we don't control. The pin above therefore counts the three management routes only.)

Werkzeug's `redirect()` defaults to **302** already — verified against a real test client while this lesson was written, not assumed. (The FastAPI sibling had to fight Starlette's 307 default; Flask's default is the one we want.) We still pass `code=302` explicitly, because the *intent* should survive a framework default changing under us, and because the next reader shouldn't have to verify the default again:

```python
import re

from flask import Blueprint, make_response, redirect

CODE_RE = re.compile(r"^[0-9a-zA-Z]{4,11}$")
NOT_FOUND_PAGE = "<h1>That link doesn't exist</h1><p>Check the code and try again.</p>"
ENDED_PAGE = "<h1>This promo has ended</h1><p><a href=\"https://mamaput.example/menu\">See today's menu</a></p>"


def _html(page: str, status: int):
    response = make_response(page, status)
    response.content_type = "text/html"
    return response


@redirect_bp.get("/<code>")
def follow_link(code):
    if not CODE_RE.match(code):
        return _html(NOT_FOUND_PAGE, 404)      # never reaches the database

    found = links_service.follow(code)          # one UPDATE ... clicks + 1 ... RETURNING in part 1's shape
    if found["kind"] == "missing":
        return _html(NOT_FOUND_PAGE, 404)
    if found["kind"] == "ended":
        return _html(ENDED_PAGE, 410)           # "This promo has ended: see today's menu"
    response = redirect(found["url"], code=302)
    response.headers["Cache-Control"] = "no-store"
    return response
```

(`follow` in this lesson reads the row; part 2 replaces the read with the two-level cache and moves click counting behind the flush loop — the route's answers don't change, only where `follow` looks.)

Every answer here is chosen on purpose:

1. **302 Found, stated, not 301.** A `301 Moved Permanently` tells the browser to remember the redirect and skip us next time. Then we can't count the click, and we can't switch the link off: a browser that cached it keeps going to the old address. `302` asks every time. `Cache-Control: no-store` makes sure no proxy remembers it either. (Flask's `redirect()` already defaults to 302 — verified — but explicit beats inherited: the next framework upgrade shouldn't silently change a product decision.)
2. **410 Gone for an ended link.** `404` says "there's no such thing". `410` says "there was, and it's gone on purpose". The page explains the promo ended and links to today's menu, which is kinder than a dead end.
3. **HTML, not JSON.** Everywhere else, errors are `application/problem+json`. These answers go to a person holding a phone, so they get a small page.

## Seeing the answers
<!-- bite: 246d075e-fdc7-4885-834c-72252c22f4b3 -->

Every answer `GET /l/<code>` can give.

![GET /l/<code> outside the versions: a code of the wrong shape or one never made is 404 HTML; a disabled link or a promo past its end date is 410 Gone with a kinder page; anything else is redirect(url, code=302) with Cache-Control no-store — explicit even though Flask defaults to 302 (verified), because 301 would let the browser remember it and skip us forever](../../../images/fl-redirect-codes.svg)

## The Python in this lesson
<!-- bite: dbc2b554-7347-444a-991c-07e22b22729f -->

1. **`conn.execute("SELECT nextval('link_ids')")`**: A Postgres sequence hands out numbers atomically and never repeats, even across processes and crashes. Gaps from failed inserts are harmless — codes are names, not a ledger.
2. **`urlsplit(value).hostname` in a `frozenset`**: The browser's host, parsed for us, compared exactly. Substring, suffix, and prefix checks each have a named bypass (Step 4); set membership has none.
3. **`redirect(url, code=302)`**: Werkzeug's helper defaults to 302 (verified in scratch), but the explicit argument states the product decision where the next reader will see it. The FastAPI sibling fights a 307 default; ours just confirms and moves on.
4. **`make_response(page, status)` with `text/html`**: These answers are for people, not clients, so they deliberately leave the problem+json system. The catch-all handler would give a phone browser JSON otherwise.
5. **`@require_permission("links:write")` on management routes only**: The redirect itself is public by design (a flyer link must work logged-out); creation and disabling are the privileged acts. Authz follows the danger, not the URL shape.

## Your project so far
<!-- bite: 3a1cb510-ba3b-427c-918d-4db0ecaf0bf0 -->

```text
mama-put/
├── migrations/
│   └── 017_links.sql             ← NEW: link_ids sequence; links table
├── openapi.json                  ← regenerated: 49 operations (links management x3, unversioned)
└── app/
    ├── main.py                   ← links + redirect blueprints; redirect outside every version mount
    ├── auth/policy.py            ← gains "links:write" (staff+admin; gap test covers it)
    └── links/
        ├── base62.py             ← NEW: to_code / from_code
        ├── schemas.py            ← NEW: CreateLinkIn with exact-host validator (door 400)
        ├── pg_repository.py      ← NEW: nextval create, find, disable, list, add_clicks
        ├── repository.py         ← NEW: in-memory links for tests
        ├── service.py            ← NEW: create/list/disable/follow (cache layers land in part 2)
        └── routes.py             ← NEW: management routes + the /l redirect blueprint
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 23b9b55a-3415-4b04-9841-fb706c70c50f -->

1. **Substring host checks.** `"mamaput.example" in url`, `endswith`, and `startswith` each wave a named attacker past. Parse with `urlsplit`, compare the hostname exactly against a frozenset.
2. **Trusting the scheme check away.** `javascript:` and `data:` destinations execute under our name. `https` only, in the validator.
3. **301 because it's "permanent".** Browsers cache it and never come back: no click counts, no off switch. 302, stated, with `no-store`.
4. **Putting the redirect under `/v2`.** Printed links outlive API versions. One mount, outside the versions, like the webhook route.
5. **JSON errors on a phone.** A person holding a flyer gets an HTML page; problem+json is for API clients.
6. **Random codes without a retry.** Birthday clashes are guaranteed at scale. Sequence codes can't clash at all.

## Check your understanding
<!-- bite: afbdb0c0-5893-4ebf-9633-15eb4925af2e -->

Try each one before you open the answer.

1. <!-- q: mcq id="72fa1ad5" -->
   A staff account is phished and used to create a link to `https://mamaput.example@evil.example/pay`. What stops it?

   - [x] The guard: `urlsplit` reads the real hostname as `evil.example`, which is not in the exact-host frozenset, so creation is refused 400 before any row exists
   - [ ] Nothing; staff are trusted
   - [ ] The unique index on `code`
   - [ ] The redirect route checks the destination at click time

   <details><summary>Answer</summary>

   Destinations are judged once, at the door, in `CreateLinkIn`. The userinfo trick (`mamaput.example@evil.example`) is exactly what `urlsplit().hostname` exists to defeat, and the username/password check refuses it a second way.

   </details>

2. <!-- q: exact id="a6db24cf" answer="1000" -->
   The sequence starts at 238,328. What code does the very first link get?

   <details><summary>Answer</summary>

   `1000` — 238,328 is 62³, which in base 62 is a 1 followed by three zeros. Starting there means the first real link already wears a four-character code.

   </details>

3. <!-- q: open id="d1e0da98" -->
   Why must the redirect be 302 and not 301, in one sentence about the *next* click?

   <details><summary>Answer</summary>

   301 is cached by browsers, so the next click goes straight to the destination without ever reaching us — no click counted, and disabling the link wouldn't stop the browsers that already cached it. 302 (with `no-store`) asks us every time.

   </details>

4. <!-- q: mcq id="e63a7032" -->
   Flask's `redirect()` defaults to 302 (verified). Why write `code=302` explicitly anyway?

   - [x] So the product decision is stated where a reader sees it and survives any future change of the framework default; the FastAPI sibling, whose framework defaults to 307, has to fight for the same line
   - [ ] Because without it Flask answers 307
   - [ ] Because 302 must be set per-response in Werkzeug
   - [ ] Because the default is 301

   <details><summary>Answer</summary>

   Verified in scratch: bare `redirect(url)` answers 302. Explicit is still better — defaults are implementation details, and this status is a product guarantee (countability, kill-switchability) that should not silently ride on them.

   </details>

5. <!-- q: open id="38b10d3e" -->
   Codes are sequential and guessable (`4c92`, `4c93`, …). Why is that acceptable here, and when would it not be?

   <details><summary>Answer</summary>

   These links are public by design — printed, shared, meant to be typed by strangers — so enumerability costs nothing. For a *private* link (a receipt, an order page) guessability hands strangers the address, and there you'd mint long random codes instead, with the unique index and a clash retry.

   </details>

6. <!-- q: mcq id="91c55c9d" -->
   A code of the wrong shape (`/l/ab!`) and a well-shaped code that was never made (`/l/zzzz`) get which answers?

   - [x] Both 404 HTML — the shape check short-circuits before the database, the never-made code misses its lookup; same page either way
   - [ ] 400 for the shape, 404 for the miss
   - [ ] 404 for the shape, 410 for the miss
   - [ ] Both 302 to the menu

   <details><summary>Answer</summary>

   The regex guard answers 404 without touching Postgres (guessers cost a regex, not a query), and a never-made code answers the same page after a miss. 410 is reserved for links that existed and ended.

   </details>

## Practice
<!-- bite: bd8062f3-ec33-47c7-9e09-0f6405e6156d -->

1. Create ten links and confirm the codes walk `1000`, `1001`, … with no repeats; disable the third and confirm its redirect flips to 410 while the others still 302.
2. Try the four attacker URLs from Step 4 plus `https://evilmamaput.example/` and `https://mamaput.example.evil.example/` — all should refuse at the door with 400 and leave no row behind.

**Done when** the first link is `1000`, a staff-created promo link 302s with `no-store`, a disabled or expired link answers 410, an unknown code answers 404 without a database hit on shape, and every attacker destination is refused at creation.

## Before moving on
<!-- bite: 21d48311-fd89-477f-9d90-0883bde81a75 -->

Links mint collision-free, destinations are guarded exactly, and the redirect answers 302/404/410 on purpose from one mount outside the versions.

But part 1 made every click a database `UPDATE`, and a promo at lunchtime is one hot code hammering one row. Part 2 caches the link in each server, caches "not found" too, and counts clicks behind a flush thread.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/047-short-links-2|Short Links 2: Hot Links, Click Counts and Many Servers]]. A locked local LRU in front of Redis, negative caching at 60/3600, and clicks written once a second by a composition-root flush thread.

## Related
<!-- bite: b375dbbe-8cf7-43a6-8acd-c396f6984038 -->

- [[backend/frameworks/flask/05-what-real-products-need/045-caching-2|Previous: Caching with Redis 2]]
- [[backend/frameworks/flask/02-the-core-backend/008-validation-2|Input Validation 2]] — shapes in models, the door this lesson extends

## About this lesson
<!-- bite: 13c6039d-52e2-4544-bd54-cd3a9a5012c0 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/046-short-links-1|Short Links 1]] in Flask idiom (mount-once unversioned management blueprint following the payments precedent; redirect blueprint outside the versions and out of flasgger like the Paystack webhook; `redirect(url, code=302)` stated explicitly after scratch-verifying Flask's default really is 302 — the FastAPI sibling fights a 307 default; exact-host validation at this subject's 400 door), and not run as a whole. Verified in scratch while writing with the real test client: the four attacker destinations plus suffix-host all refuse 400 with no row created, staff creation mints `1000` from the sequence, redirects answer 302 + `no-store`, bad-shape and never-made codes answer 404 HTML, and a disabled link answers 410. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). Migration added: `017_links.sql`. Contract pin 46 → 49 (three management routes, one mount in this subject).
- **Level:** Intermediate → Advanced. Lesson 46, part 1 of 2 on short links, in [[backend/frameworks/flask/index|Flask]]. Covers rough sizing, base-62 codes from a Postgres sequence, the links table, exact-host destination validation in the pydantic guard, staff management routes behind a new policy action, and a deliberately-chosen 302/404/410 redirect mounted once outside the versions.
