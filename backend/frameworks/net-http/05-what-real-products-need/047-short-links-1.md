---
id: 42872009-8483-45ea-851b-80b8706a7a31
---

# Short Links 1: Codes, Redirects and Safe Destinations

**A short link is a short address that your server answers by sending the browser somewhere else.**

## Before you start
<!-- bite: 340d65f2-a147-40a2-8183-3faf1bd53235 -->

You should have:

1. Staff roles and `RequirePermission` from [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]], and validation from [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2]].
2. The cache from [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]] — part 2 puts the hot link in it.
3. A `PUBLIC_URL` already in `.env` ([[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]), which short URLs are built from.

After this lesson you will be able to:

1. Turn a database sequence into short codes that can never collide.
2. Allow links only to places you trust, so your short links can't be used for phishing.
3. Answer a short link with the right status: 302, 404 or 410.

## What a short link is
<!-- bite: 8b969db4-6b93-45aa-aad6-ad93f51a57fe -->

Mama is printing 5,000 flyers for the December promo. The link to the promo page is 85 characters long, too long for an SMS and too ugly for paper. Can Mama Put make its own short links? **`mamaput.example/l/4c92` is stored next to a long address, and when someone opens it, the server answers "go there instead" with a redirect.** The short part, `4c92`, is the **code**. Nothing about the long address is in the code; the database remembers which goes with which.

This is part 1 of 2. Here we make codes, check where links may point, and redirect. Part 2 makes redirects fast for a link everyone is clicking at once, and counts the clicks without slowing anything down.

## Where we stopped
<!-- bite: 9307f6cc-97f7-4eb1-aaa2-1f361e8f3756 -->

Mama Put's pages have long addresses. The December promo is:

```text
https://mamaput.example/menu?dish=jollof&utm_source=flyer&utm_campaign=december-promo
```

That's 85 characters. An SMS holds 160, and Mama wants to say more than the link. On a flyer, nobody types it.

Caching with Redis 1 made the menu fast with a cache. The same ideas will make short links fast in part 2. First we need the links.

## Think of it like this
<!-- bite: c6ce7fca-f738-451f-aeb8-61a2041409ec -->

Mama's shop has numbered lockers by the door. She keeps a book: locker 41 holds Ada's order, locker 42 holds Bayo's. A customer only needs to remember "42". The number is short because the book holds everything else.

Mama hands out locker numbers in order, so two customers never get the same one, and she never has to check.

**Where the picture stops working.** A locker holds something. A short link holds only an address, and the server sends you to it without looking at what's there. If anyone could put any address in, they could send Mama's customers anywhere, under Mama's name. Step 4 is about that.

## Terms used in this lesson
<!-- bite: 089e277e-254a-4baa-8546-ac765cc651b8 -->

1. **Code**: This is the short part of a short link, such as `4c92`.
2. **Redirect**: This is an answer that tells the browser to go to another address. It has a 3xx status and a `Location` header.
3. **Base 62**: This is a way of writing numbers with 62 symbols: the digits, then `a` to `z`, then `A` to `Z`. It's how a big number becomes a short code.
4. **Sequence**: This is a Postgres counter that hands out the next number, never the same one twice, even to transactions running at the same moment.
5. **Open redirect**: This is a link on a trusted site that sends people anywhere the link's creator chose. Attackers love them, because the link looks trustworthy.

## Step 1: the numbers
<!-- bite: fb0a3efd-f051-4e95-89c2-6638bd3b88e7 -->

A few rough sums decide the design before any code.

1. **Links**: Mama makes maybe 10,000 a month (flyers, SMS campaigns, one per rider sticker). That's 120,000 a year. At about 200 bytes a row, 24 MB. Nothing for Postgres.
2. **Codes**: with 62 symbols, 4 characters give $62^4 = 14{,}776{,}336$ codes, and 5 give $62^5 = 916{,}132{,}832$. Four characters last a very long time.
3. **Redirects**: about 100 a second at a busy lunchtime, and when a promo goes out by SMS, most of them are for **one** link.

So the table is small, the codes stay short, and the hard part is the redirect for one very popular link. That's part 2.

## Step 2: codes from a sequence
<!-- bite: aeed7831-6034-48d1-9d62-f70690ebd683 -->

Two ways to make codes:

1. **Random**: pick 5 random characters. Simple, but two links can get the same code. With 100,000 links you'd expect about 5 clashes, out of 916 million possible codes. (That's the **birthday problem**: clashes grow with the *square* of the number of links.) So random codes need a unique index and a retry.
2. **From a sequence**: take the next number from a Postgres sequence and write it in base 62. Different numbers always give different codes. No clash is possible, so nothing to check.

We use the sequence. `internal/links/base62.go`:

```go
package links

import "strings"

const alphabet = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

// ToCode writes n in base 62, most significant digit first — the same
// algorithm as base 10, with 62 digits instead of 10.
func ToCode(n uint64) string {
	if n == 0 {
		return "0"
	}
	var digits []byte
	for n > 0 {
		digits = append(digits, alphabet[n%62])
		n /= 62
	}
	for i, j := 0, len(digits)-1; i < j; i, j = i+1, j-1 {
		digits[i], digits[j] = digits[j], digits[i]
	}
	return string(digits)
}

// FromCode is the way back. ok is false for a character outside the alphabet.
func FromCode(code string) (uint64, bool) {
	var n uint64
	for i := 0; i < len(code); i++ {
		idx := strings.IndexByte(alphabet, code[i])
		if idx < 0 {
			return 0, false
		}
		n = n*62 + uint64(idx)
	}
	return n, true
}
```

Writing a number in base 62 is writing it in base 10 digit by digit from the right, with 62 digits instead of 10 — remainders become digits, from last to first. `uint64` keeps the arithmetic exact however large the id gets (a sequence will not reach $2^{64}$).

## Seeing base 62
<!-- bite: 297b9ca0-82e8-43e9-8beb-838a31724e41 -->

A few ids from the sequence, and the codes they become.

![Codes from a sequence: id 238,328 (62 cubed) is 1000 in base 62, 238,329 is 1001 and 1,000,000 is 4c92; four characters last until 14,776,335 (ZZZZ), about 121 years at 10,000 links a month; no two ids give the same code](../../../images/nh-base62.svg)

## Step 3: the table
<!-- bite: 8542ea58-b790-401f-b590-c6ff6f0fa4f7 -->

`migrations/013c_links.sql` (after 013a and 013b, still before 014):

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
<!-- bite: de572172-10b8-4a4c-86b3-9b47ada35ce5 -->

A redirect sends people wherever the link says, with `mamaput.example` at the front. Picture a phishing message: "Your Mama Put order failed, pay again here: `mamaput.example/l/5xQ2`". It looks real, because it *is* Mama Put's site. It sends Ada to a fake Paystack page. That's an **open redirect**, and it's why short links must check their destinations.

Only staff can create links, but a staff account can be stolen. So links may only point to places Mama trusts, listed in config: `LINK_HOSTS=mamaput.example,www.mamaput.example` in `.env`, parsed once in `run` into a set the service keeps.

The request is validated like every other ([[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2]]), then the destination is checked in the service:

```go
var (
	errNotHTTPS   = apperr.New(apperr.RuleBroken, "link-not-https", "Short links must go to an https address.")
	errBadLogin   = apperr.New(apperr.RuleBroken, "link-has-login", "Short links can't carry a username or password.")
	errHostDenied = apperr.New(apperr.RuleBroken, "link-host-not-allowed", "Short links can only go to the sites listed in LINK_HOSTS.")
)

func (s *Service) checkDestination(raw string) error {
	u, err := url.Parse(raw)
	if err != nil {
		return apperr.New(apperr.Invalid, "link-bad-url", "That address doesn't parse.")
	}
	if u.Scheme != "https" {
		return errNotHTTPS
	}
	if u.User != nil {
		return errBadLogin
	}
	if !s.allowedHosts[u.Hostname()] {
		return errHostDenied
	}
	return nil
}
```

## Step 4: why exact host names
<!-- bite: ed73be5b-91ff-4fa8-b4ae-58d20b74fff8 -->

Compare host names **exactly**, with a map used as a set. The obvious shortcuts all let attackers through:

1. **`strings.Contains(url, "mamaput.example")`** passes `https://evil.example/mamaput.example`.
2. **`strings.HasSuffix(hostname, "mamaput.example")`** passes `evilmamaput.example`. With a real ending like `.com`, anyone can buy such a name.
3. **`strings.HasPrefix(url, "https://mamaput.example")`** passes `https://mamaput.example.evil.example`.

`url.Parse` does the hard part: `u.Hostname()` is the real host name the browser will use, with any port stripped. `https://mamaput.example@evil.example` parses with hostname `evil.example` — and a username, which the check above refuses too. Exact map lookup refuses all three tricks at once.

And only `https`. A link to `javascript:alert(1)` or `data:...` runs code in the browser, under our site's name; `u.Scheme` refuses both.

## Step 5: creating a link
<!-- bite: aebc618c-c714-4aab-b359-c2a17dfb9cd1 -->

The store takes the next number, makes the code, and inserts both:

```go
func (s *PostgresStore) Create(ctx context.Context, in NewLink) (Link, error) {
	var id int64
	if err := s.pool.QueryRow(ctx, "SELECT nextval('link_ids')").Scan(&id); err != nil {
		return Link{}, err
	}
	link := Link{
		ID: id, Code: ToCode(uint64(id)), URL: in.URL,
		CreatedBy: in.CreatedBy, ExpiresAt: in.ExpiresAt, CreatedAt: time.Now(),
	}
	_, err := s.pool.Exec(ctx, `
		INSERT INTO links (id, code, url, created_by, expires_at) VALUES ($1, $2, $3, $4, $5)`,
		link.ID, link.Code, link.URL, link.CreatedBy, in.ExpiresAt)
	return link, err
}
```

A sequence never gives the same number twice, even if the `INSERT` then fails. A failed insert leaves a gap in the codes, which is harmless.

The routes, in `internal/links/handlers.go`, behind a new policy action, `links:write`, for staff (one row in the policy from [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]], so the completeness test still passes):

```go
func (h *Handler) Register(mux *http.ServeMux) {
	write := auth.RequirePermission(auth.LinksWrite)
	mux.Handle("POST /v2/links", write(httpx.HandlerFunc(h.create)))
	mux.Handle("GET /v2/links", write(httpx.HandlerFunc(h.list)))
	mux.Handle("POST /v2/links/{code}/disable", write(httpx.HandlerFunc(h.disable)))
}
```

`create` decodes with `httpx.Decode[createLink]` (a `url` string, an optional `expiresAt`), checks the destination, stores, and answers 201 with the short URL built from `PUBLIC_URL`: `https://mamaput.example/l/4c92`. `GET /v2/links` lists newest first with their click counts, paged by a keyset cursor on `id` (`?after=<id>` — [[backend/frameworks/net-http/03-designing-the-api-properly/019-listing-3|Listing 3]]'s cursor idea, over a plain id).

## Step 6: the redirect
<!-- bite: 4658be61-db9c-4837-a440-5a48daef2af5 -->

The redirect is for people with browsers, holding a flyer. It's registered on the **root mux**, outside the API chain and outside `/v1` and `/v2` — a printed link lives for years; it can't move when the API gets a new version (the root-mux pattern from [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]], with the webhooks' short chain: request ID, logging, panic recovery, and nothing that needs a login):

```go
// in app.New, beside the webhooks door:
root.Handle("GET /l/{code}",
	httpx.Chain(httpx.MuxProblems(links),
		httpx.RequestID, httpx.LogRequests(d.Logger), httpx.RecoverPanic))
```

`internal/links/redirect.go`:

```go
// GET /l/{code} on the root mux. A code of the wrong shape never reaches the database.
func (h *Handler) redirect(w http.ResponseWriter, r *http.Request) error {
	code := r.PathValue("code")
	if !validCode(code) {
		return h.page(w, http.StatusNotFound, notFoundPage)
	}

	found, err := h.svc.Follow(r.Context(), code) // one UPDATE ... clicks + 1 ... RETURNING
	if err != nil {
		return err
	}
	w.Header().Set("Cache-Control", "no-store")
	switch found.Kind {
	case Missing:
		return h.page(w, http.StatusNotFound, notFoundPage)
	case Ended:
		return h.page(w, http.StatusGone, endedPage) // "This promo has ended: see today's menu"
	default: // OK
		http.Redirect(w, r, found.URL, http.StatusFound)
		return nil
	}
}

func validCode(code string) bool {
	if len(code) < 4 || len(code) > 11 {
		return false
	}
	for i := 0; i < len(code); i++ {
		if strings.IndexByte(alphabet, code[i]) < 0 {
			return false
		}
	}
	return true
}
```

`Follow` counts the click and reads the link in one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = $1
RETURNING url, expires_at, disabled_at
```

and the service decides `Ended` from `disabled_at`, or from `expires_at` being in the past against its clock (a `now func() time.Time` field, `time.Now` in production, a fake in tests). No rows back is `Missing`.

## Step 6: which status
<!-- bite: bf1d7941-8cc0-482f-9855-d90f063647b8 -->

Every answer here is chosen on purpose.

1. **302 Found, not 301.** A `301 Moved Permanently` tells the browser to remember the redirect and skip us next time. Then we can't count the click, and we can't switch the link off: a browser that cached it keeps going to the old address. `302` asks every time. `Cache-Control: no-store` makes sure no proxy remembers it either.
2. **410 Gone for an ended link.** `404` says "there's no such thing". `410` says "there was, and it's gone on purpose". The page explains the promo ended and links to today's menu, which is kinder than a dead end.
3. **HTML, not JSON.** Everywhere else, errors are problem details ([[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]). These answers go to a person holding a phone, so they get a small page.

## Seeing the answers
<!-- bite: 07978bce-83fe-45ed-9853-40c769fae96f -->

Every answer `GET /l/{code}` can give.

![GET /l/{code}: a code of the wrong shape or one we never made is 404 (the wrong shape never reaches the database); a disabled link or a promo past its end date is 410 Gone; anything else is 302 Found with Location, so the next click comes back to us; 301 would let the browser remember it and skip us. All carry Cache-Control: no-store](../../../images/nh-redirect-codes.svg)

## The Go in this lesson
<!-- bite: 3656a39d-528c-4fcd-8bde-65cace07dbdd -->

1. **`strings.IndexByte(alphabet, b)`**: Finds a byte in a string, or −1. Base 62 both ways is one alphabet constant and this one lookup.
2. **`url.Parse`**, then **`u.Hostname()`**: The parsed host, port stripped — the name the browser will actually connect to. Compare it exactly; never substring a URL.
3. **`r.PathValue("code")`**: Go 1.22's mux gives wildcard segments by name, no routing library needed.
4. **`http.Redirect(w, r, url, http.StatusFound)`**: `Location` header plus a small HTML body, status chosen by you. 302, not 301 — browsers remember 301.
5. **`nextval('link_ids')`**: Postgres hands out the next sequence number inside the query. Two concurrent inserts get two numbers, always.

## Your project so far
<!-- bite: 208bd2a1-08e7-4f30-9dc3-8869da044c75 -->

```text
mama-put/
├── .env                           ← NEW: LINK_HOSTS
├── migrations/
│   └── 013c_links.sql             ← NEW: link_ids sequence from 238328, links
└── internal/
    ├── links/                     ← NEW package
    │   ├── base62.go              ← ToCode, FromCode, the alphabet
    │   ├── links.go               ← Link, NewLink, Follow kinds, errors
    │   ├── postgres.go            ← Create (nextval, then insert), Follow, Disable, List
    │   ├── service.go             ← checkDestination (https, exact host, no login), Follow (missing/ended/ok)
    │   ├── handlers.go            ← POST/GET /v2/links, POST /v2/links/{code}/disable
    │   └── redirect.go            ← GET /l/{code} on the root mux, outside the versions
    └── auth/
        └── policy.go              ← NEW action: links:write
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: c8a9415d-f668-4ab0-95e9-5d52c60e221e -->

1. **Random codes without a unique index.** Clashes come sooner than you'd think. Use a sequence, or a unique index and a retry.
2. **Letting links point anywhere.** That's an open redirect, a gift to phishers. Allow-list the hosts.
3. **Checking hosts with `Contains`, `HasPrefix` or `HasSuffix`.** Each one has an easy way round it. Parse with `url.Parse` and compare `Hostname()` exactly.
4. **Redirecting with 301.** Browsers remember it, so clicks stop reaching you and switched-off links keep working.
5. **Putting short links under `/v2`.** Printed links last for years. Keep them outside the API's versions.

## Check your understanding
<!-- bite: f4491b81-7d60-41a4-b4cc-b386f8ff1412 -->

Try each one before you open the answer.

1. <!-- q: open id="2648c093-2727-493b-8ac8-b7c9c27db053" -->
   Write 1,000,000 in base 62 with the alphabet `0-9`, `a-z`, `A-Z`. Show each division.

   <details><summary>Answer</summary>

   1,000,000 ÷ 62 = 16,129 remainder 2. 16,129 ÷ 62 = 260 remainder 9. 260 ÷ 62 = 4 remainder 12. 4 ÷ 62 = 0 remainder 4. Reading the remainders from last to first: 4, 12, 9, 2. In the alphabet index 12 is `c` (10 is `a`, 11 is `b`, 12 is `c`), so the code is `4c92`.

   </details>

2. <!-- q: mcq id="19824202-5669-4002-82a6-e926ac853b3a" -->
   Why does the sequence start at 238,328?

   - [x] It's $62^3$, the first number with four base-62 digits, so every code has at least 4 characters
   - [ ] It's the largest number a 4-character code can hold
   - [ ] Postgres sequences can't start at 1
   - [ ] So the codes look random

   <details><summary>Answer</summary>

   $62^3 = 238{,}328$ is `1000` in base 62, the first 4-character code. Starting there means every code is at least 4 characters, and the first link isn't `1`, which would tell everyone how few links exist.

   </details>

3. <!-- q: mcq id="c4651bd3-2b58-4a40-9715-32681c8bf21f" -->
   `LINK_HOSTS` is `mamaput.example`. Which destination does `checkDestination` accept?

   - [x] `https://mamaput.example/menu?promo=dec`
   - [ ] `https://mamaput.example.evil.example/pay`
   - [ ] `https://evilmamaput.example/pay`
   - [ ] `http://mamaput.example/menu`

   <details><summary>Answer</summary>

   Only the first. The second's hostname is `mamaput.example.evil.example` and the third's is `evilmamaput.example`, neither of which is exactly `mamaput.example` in the set. The fourth is `http:`, not `https:`. And `https://mamaput.example@evil.example/pay` fails twice: hostname `evil.example`, and a username present.

   </details>

4. <!-- q: open id="0a0e07e4-5600-40ae-805f-ce6b830e8f1a" -->
   Why 302 and not 301 — and what breaks if you pick wrong?

   <details><summary>Answer</summary>

   A 301 tells browsers (and proxies) the move is permanent and may be cached without asking us again. Then clicks stop reaching the server, so the count freezes — and disabling the link does nothing for anyone who already visited, because their browser goes straight to the old destination. 302 asks every time, and `Cache-Control: no-store` stops proxies remembering it either.

   </details>

5. <!-- q: open id="566276d9-3e4a-4a2a-850f-985cac7dc675" -->
   `GET /l/zzzz` arrives: four valid characters, but no such link. And `GET /l/!!!`: a different status path entirely. What does each get, and why?

   <details><summary>Answer</summary>

   `zzzz` passes shape validation, reaches `Follow`, finds no row, and gets the 404 not-found page. `!!!` fails `validCode` (length and alphabet) in the handler, so it gets the same 404 page *without touching the database*. Both are 404 — but made-up codes in bulk cost the attacker nothing and the database nothing either, which Part 2's negative caching keeps true even for well-shaped guesses.

   </details>

## Practice
<!-- bite: b46ed993-45a4-4a80-9f76-d417ccb8d851 -->

1. Write `LinksWrite`'s policy row and `TestPermissions` entries: customer creating a link is 403, staff is 201, and `GET /v2/links` with a made-up code in `Disable` is 404.
2. Write `checkDestination` tests for the table in Step 4's tricks, plus `https://mamaput.example@evil.example`, `https://mamaput.example:8443/menu` (accepted — `Hostname()` strips the port; decide if that's what Mama wants), and `javascript:alert(1)`.
3. Write the redirect tests through the whole app with `apptest`: a live code gives 302 with the right `Location` and `clicks` incremented; a disabled code gives 410; an expired code gives 410; an unknown well-shaped code gives 404; a wrong-shaped code never queries (count the store calls).
4. Add a `POST /v2/links/{code}/enable` that clears `disabled_at`, for staff who switched a link off by mistake — and check a browser that cached nothing (302) sees it live again.
5. List endpoints: `GET /v2/links?after=<id>` pages newest-first without repeats or gaps when links are created between pages. Test that.

**Done when** a flyer link prints as `mamaput.example/l/4c92`-shaped text; opening it lands on the promo with one click counted; a link to `https://evil.example` is refused at creation with `link-host-not-allowed`; disabling a link turns 302s into 410s within the request; and `make test` passes.

## Before moving on
<!-- bite: 12e09ba3-a26c-4f84-a6a2-623aa85025d4 -->

Short links exist: codes from a sequence that cannot clash, destinations checked host-by-host, and a redirect outside the API versions answering 302, 404 or 410 on purpose. A thousand photocopied flyers can now carry one address — and every opening of it writes a row update in Postgres.

At the December SMS that stops being fine: one link, 300 clicks a second, all queueing on one row. Part 2 makes the hot link cheap to serve and its clicks cheap to count.

**Next:** [[backend/frameworks/net-http/05-what-real-products-need/048-short-links-2|Short Links 2: Hot Links, Click Counts and Many Servers]]. A local cache in front of Redis (with "not found" cached too), and clicks written behind, once a second in one statement.

## Related
<!-- bite: c301019b-88ab-42cf-9268-b76387a15bb7 -->

- [[backend/frameworks/net-http/05-what-real-products-need/046-caching-2|Previous: Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]
- [[backend/frameworks/net-http/05-what-real-products-need/048-short-links-2|Next: Short Links 2: Hot Links, Click Counts and Many Servers]]
- [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]] — the policy row that guards creation
- [[backend/frameworks/express/05-what-real-products-need/046-short-links-1|The same lesson in Express]] — `bigint` base 62 and `res.redirect`

## About this lesson
<!-- bite: e7b3da95-b6c3-44cd-1c8d-35fc4620abea -->

- **Not run yet:** written on 2026-12-11 from the Express version, in Go, without running the code. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Intermediate to Advanced. Lesson 47, part 1 of 2 on short links, in [[backend/frameworks/net-http/index|net/http]]. Covers codes from a Postgres sequence written in base 62, an allow-list of exact hostnames (parsed, never substring-matched), staff-only creation, and a redirect outside the API versions answering 302 / 404 / 410 on purpose. Written for Go 1.24 or later and pgx v5. Migration `013c` sits between 013 and 014 until the subject's migrations are renumbered with the later sections.
- **History:** planned from the Express lesson list on 2026-12-10 as a stub; written on 2026-12-11.
