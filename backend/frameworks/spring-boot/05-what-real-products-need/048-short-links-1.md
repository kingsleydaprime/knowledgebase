---
id: 753a1d3b-f841-4fa5-98b8-b8d6a8bf66b5
---

# Short Links 1: Codes, Redirects and Safe Destinations

**A short link is a short address that your server answers by sending the browser somewhere else.**

## Before you start
<!-- bite: 79631fd6-3ced-498a-a857-237a240abed7 -->

You should have staff roles and `@RequiresPermission` from [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1]], validation records from [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|Input Validation 2]], and the cache from [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]].

After this lesson you will be able to:

1. Turn a database sequence into short codes that can never collide.
2. Allow links only to places you trust, so your short links can't be used for phishing.
3. Answer a short link with the right status: 302, 404 or 410.

## What a short link is
<!-- bite: d9e97f0f-8a54-41b4-b607-8c9af9fa104d -->

Mama is printing 5,000 flyers for the December promo. The link to the promo page is 71 characters long, too long for an SMS and too ugly for paper. Can Mama Put make its own short links? `mamaput.ng/l/4c92` is stored next to a long address, and when someone opens it, the server answers "go there instead" with a redirect. The short part, `4c92`, is the **code**. Nothing about the long address is in the code; the database remembers which goes with which.

This is part 1 of 2. Here we make codes, check where links may point, and redirect. Part 2 makes redirects fast for a link everyone is clicking at once, and counts the clicks without slowing anything down.

## Where we stopped
<!-- bite: 753a1689-9a54-4116-8e0c-6e60f40b9f8c -->

Mama Put's pages have long addresses. The December promo is:

```text
https://mamaput.ng/menu?dish=jollof&utm_source=flyer&utm_campaign=december-promo
```

That's 71 characters. An SMS holds 160, and Mama wants to say more than the link. On a flyer, nobody types it.

Caching made the menu fast. The same ideas will make short links fast in part 2. First we need the links.

## Think of it like this
<!-- bite: dac10002-116b-4ba9-8820-9f871a71c251 -->

Mama's shop has numbered lockers by the door. She keeps a book: locker 41 holds Ada's order, locker 42 holds Bayo's. A customer only needs to remember "42". The number is short because the book holds everything else.

Mama hands out locker numbers in order, so two customers never get the same one, and she never has to check.

**Where the picture stops working.** A locker holds something. A short link holds only an address, and the server sends you to it without looking at what's there. If anyone could put any address in, they could send Mama's customers anywhere, under Mama's name. Step 4 is about that.

## Terms used in this lesson
<!-- bite: 71e43d34-dfd5-4721-9de8-37eff395d51f -->

1. **Code**: This is the short part of a short link, such as `4c92`.
2. **Redirect**: This is an answer that tells the browser to go to another address. It has a 3xx status and a `Location` header.
3. **Base 62**: This is a way of writing numbers with 62 symbols: the digits, then `a` to `z`, then `A` to `Z`. It's how a big number becomes a short code.
4. **Sequence**: This is a Postgres counter that hands out the next number, never the same one twice, even to transactions running at the same moment.
5. **Open redirect**: This is a link on a trusted site that sends people anywhere the link's creator chose. Attackers love them, because the link looks trustworthy.

## Step 1: the numbers
<!-- bite: 28f3a35b-d1e5-4cbe-819c-184c2aefa67d -->

A few rough sums decide the design before any code.

1. **Links**: Mama makes maybe 10,000 a month (flyers, SMS campaigns, one per rider sticker). That's 120,000 a year. At about 200 bytes a row, 24 MB. Nothing for Postgres.
2. **Codes**: with 62 symbols, 4 characters give $62^4 = 14{,}776{,}336$ codes, and 5 give $62^5 = 916{,}132{,}832$. Four characters last a very long time.
3. **Redirects**: about 100 a second at a busy lunchtime, and when a promo goes out by SMS, most of them are for **one** link.

So the table is small, the codes stay short, and the hard part is the redirect for one very popular link. That's part 2.

## Step 2: codes from a sequence
<!-- bite: 84140ac9-2ba8-4b32-ab74-f8fcb87df56d -->

Two ways to make codes:

1. **Random**: pick 5 random characters. Simple, but two links can get the same code. With 100,000 links you'd expect about 5 clashes, out of 916 million possible codes. (That's the **birthday problem**: clashes grow with the *square* of the number of links.) So random codes need a unique index and a retry.
2. **From a sequence**: take the next number from a Postgres sequence and write it in base 62. Different numbers always give different codes. No clash is possible, so nothing to check.

We use the sequence. `links/Base62.java` — a `long` is exact for every id a sequence will ever hand out here (the furthest code anyone prints is far below $2^{63}$), and appending-then-reversing is the Java spelling of writing digits from the right:

```java
package com.mamaput.mamaput.links;

public final class Base62 {

    private static final String ALPHABET =
            "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

    private Base62() {
    }

    public static String toCode(long n) {
        if (n < 0) {
            throw new IllegalArgumentException("negative id: " + n);
        }
        StringBuilder code = new StringBuilder();
        do {
            code.append(ALPHABET.charAt((int) (n % 62)));
            n /= 62;
        } while (n > 0);
        return code.reverse().toString();
    }

    public static long fromCode(String code) {
        long n = 0;
        for (int i = 0; i < code.length(); i++) {
            int digit = ALPHABET.indexOf(code.charAt(i));
            if (digit < 0) {
                throw new IllegalArgumentException("bad code: " + code);
            }
            n = n * 62 + digit;
        }
        return n;
    }
}
```

It's the same as writing a number in base 10, digit by digit from the right, with 62 digits instead of 10.

## Worked example 1: 1,000,000 in base 62, and how long four characters last
<!-- bite: 29017dce-e578-4178-bb23-00e8ff048ce1 -->

Divide, one step per line, reading remainders from last to first:

$$\begin{aligned}
1000000 / 62 &= 16129 &&\text{remainder } 2 \\
16129 / 62 &= 260 &&\text{remainder } 9 \\
260 / 62 &= 4 &&\text{remainder } 12 \\
4 / 62 &= 0 &&\text{remainder } 4
\end{aligned}$$

Remainders last-to-first: 4, 12, 9, 2. In the alphabet (0–9, then a–z, then A–Z), 12 is `c`, so the code is **`4c92`**, and `fromCode("4c92")` walks it back to 1,000,000.

How long do 4 characters last? The sequence starts at $62^3 = 238{,}328$ (Step 3), and 4 characters hold up to $62^4 - 1 = 14{,}776{,}335$ (four `Z` characters). Codes available from the start:

$$\begin{aligned}
14776336 - 238328 &= 14538008 &&\text{subtract} \\
14538008 / 120000 &= 121.15 &&\text{divide (links a year)} \\
&\approx 121 &&\text{whole years}
\end{aligned}$$

At 10,000 links a month, four characters last about **121 years**. The batch diagram script asserts the round trip the slow way too: 100,000 consecutive ids from the start give 100,000 different codes, each decoding back to its id.

## Seeing base 62
<!-- bite: b8d67721-77e0-43af-b643-41d06f35002f -->

A few ids from the sequence, and the codes they become.

![Codes from a sequence: id 238328, which is 62 cubed, is 1000 in base 62, the next id is 1001, and 1000000 is 4c92; four characters last until 14776335, which is four Z characters, about 121 years at 10000 links a month; no two ids give the same code.](../../../images/sb8-base62.svg)

## Step 3: the table
<!-- bite: 67a46bc9-443a-4609-8926-60a53403d2a6 -->

No migration since V017 (caching needed none), so the next number is **V018** — `src/main/resources/db/migration/V018__links.sql`:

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
<!-- bite: d08426a5-0b76-41fd-acc1-8b2508f93b4e -->

A redirect sends people wherever the link says, with `mamaput.ng` at the front. Picture a phishing message: "Your Mama Put order failed, pay again here: `mamaput.ng/l/5xQ2`". It looks real, because it *is* Mama Put's site. It sends Ada to a fake Paystack page. That's an **open redirect**, and it's why short links must check their destinations.

Only staff can create links, but a staff account can be stolen. So links may only point to places Mama trusts, listed in config: `mama.put.link-hosts=mamaput.ng,www.mamaput.ng` in `application.properties` (environment-overridable in this subject's usual spelling).

The check, in `links/LinksService.java`, uses `java.net.URI` — argued aloud against the siblings' `URL` parsing: `URI` refuses malformed input at construction (a destination with spaces or illegal characters never gets as far as a host comparison), and `getHost()` returns the *parsed* host or null, never a substring somebody smuggled past a string check. A null host is a refusal, which is the safe direction:

```java
    private void checkDestination(String rawUrl) {
        java.net.URI uri;
        try {
            uri = java.net.URI.create(rawUrl);
        } catch (IllegalArgumentException ex) {
            throw new LinkDestinationException("link-bad-url",
                    "That link address is not a valid address.");
        }
        if (!"https".equals(uri.getScheme())) {
            throw new LinkDestinationException("link-not-https",
                    "Short links must go to an https address.");
        }
        if (uri.getUserInfo() != null) {
            throw new LinkDestinationException("link-has-login",
                    "Short links can't carry a username or password.");
        }
        if (uri.getHost() == null || !allowedHosts.contains(uri.getHost())) {
            throw new LinkDestinationException("link-host-not-allowed",
                    "Short links can only go to " + String.join(", ", allowedHosts) + ".");
        }
    }
```

with `allowedHosts` a `Set<String>` built in the constructor from the comma-split property — a set, so the comparison is exact membership. One exception class carries all four codes, the kind always `RULE_BROKEN` (422) because the address was well-formed enough to judge and the judgement is ours:

```java
package com.mamaput.mamaput.links;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LinkDestinationException extends ApiException {

    public LinkDestinationException(String code, String message) {
        super(ErrorKind.RULE_BROKEN, code, message);
    }
}
```

(The malformed-address case riding the same 422 is pinned against the siblings: Express's schema door answers it 400, Flask's 400 too. Here the whole destination policy — shape, scheme, host, userinfo — is one service rule with one door, so one exception; a malformed address is refused either way, and the difference is only which status a test asserts. Saying so beats discovering it.)

**Why exact host names matter.** Compare host names **exactly**, with a `Set`. The obvious shortcuts all let attackers through:

1. **`url.contains("mamaput.ng")`** passes `https://evil.example/mamaput.ng`.
2. **`hostname.endsWith("mamaput.ng")`** passes `evilmamaput.ng`, a domain anyone can buy.
3. **`url.startsWith("https://mamaput.ng")`** passes `https://mamaput.ng.evil.example`.

`URI.create` does the hard part: it finds the real host the browser will use. `https://mamaput.ng@evil.example` has host `evil.example` (and a userinfo besides), so the set refuses it on both counts. And only `https:`. A link to `javascript:alert(1)` or `data:...` runs code in the browser, under our site's name — its scheme is refused before its host is even considered.

## Step 5: creating a link
<!-- bite: 6a75da03-16d1-4012-a0ad-119d1b1bec92 -->

The repository takes the next number, makes the code, and inserts both. `links/Link.java` follows `Payment`'s shape — the row, whole, with the code it derived:

```java
package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;

public record Link(long id, String code, String url, long createdBy,
                   OffsetDateTime expiresAt, OffsetDateTime disabledAt,
                   long clicks, OffsetDateTime createdAt) {
}
```

and the PostgreSQL twin (`ROW_MAPPER` reading those columns in order, the `Payment` mapper's twin) begins:

```java
    @Override
    public Link create(String url, long createdBy, java.time.OffsetDateTime expiresAt) {
        Long id = jdbc.queryForObject("SELECT nextval('link_ids')", Map.of(), Long.class);
        String code = Base62.toCode(id);
        Map<String, Object> params = new HashMap<>();
        params.put("id", id);
        params.put("code", code);
        params.put("url", url);
        params.put("createdBy", createdBy);
        params.put("expiresAt", expiresAt);
        return jdbc.queryForObject(
                "INSERT INTO links (id, code, url, created_by, expires_at) "
                        + "VALUES (:id, :code, :url, :createdBy, :expiresAt) RETURNING *",
                params, ROW_MAPPER);
    }

    @Override
    public Optional<Link> findByCode(String code) {
        List<Link> found = jdbc.query("SELECT * FROM links WHERE code = :code",
                Map.of("code", code), ROW_MAPPER);
        return found.isEmpty() ? Optional.empty() : Optional.of(found.get(0));
    }

    /** One statement: this click counted, this link read. Empty when the code was never made. */
    @Override
    public Optional<Link> follow(String code) {
        List<Link> found = jdbc.query(
                "UPDATE links SET clicks = clicks + 1 WHERE code = :code RETURNING *",
                Map.of("code", code), ROW_MAPPER);
        return found.isEmpty() ? Optional.empty() : Optional.of(found.get(0));
    }

    @Override
    public Optional<Link> disable(String code) {
        List<Link> found = jdbc.query(
                "UPDATE links SET disabled_at = now() "
                        + "WHERE code = :code AND disabled_at IS NULL RETURNING *",
                Map.of("code", code), ROW_MAPPER);
        return found.isEmpty() ? Optional.empty() : Optional.of(found.get(0));
    }

    @Override
    public Page<Link> list(int offset, int limit) {
        List<Link> items = jdbc.query(
                "SELECT * FROM links ORDER BY id DESC LIMIT :limit OFFSET :offset",
                Map.of("limit", limit, "offset", offset), ROW_MAPPER);
        Long total = jdbc.queryForObject("SELECT count(*) FROM links", Map.of(), Long.class);
        return new Page<>(items, total);
    }
```

(the `HashMap` again because `expiresAt` may be null; `list` counts separately from fetching — Listing 1's window-count trick is for hot lists, and a staff list of links is not one. The in-memory twin mirrors the four methods over a synchronized map, sequence included in a 238,328-starting counter of its own.)

A sequence never gives the same number twice, even if the `INSERT` then fails. A failed insert leaves a gap in the codes, which is harmless.

The service composes check, create and view. `LinkView` is the field-selection discipline from Authorization 2 — records with fixed components, the short URL built where the presenter lives:

```java
package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;

public record LinkView(String code, String shortUrl, String url, long clicks,
                       OffsetDateTime expiresAt, OffsetDateTime disabledAt,
                       OffsetDateTime createdAt) {
}
```

```java
    public LinkView create(com.mamaput.mamaput.auth.AuthUser actor, String url,
                           java.time.OffsetDateTime expiresAt) {
        checkDestination(url);
        return view(links.create(url, actor.id(), expiresAt));
    }

    public java.util.Optional<LinkView> disable(String code) {
        return links.disable(code).map(this::view);
    }

    public Page<LinkView> list(int page, int limit) {
        Page<Link> found = links.list((page - 1) * limit, limit);
        return new Page<>(found.items().stream().map(this::view).toList(), found.total());
    }

    private LinkView view(Link link) {
        return new LinkView(link.code(), publicUrl + "/l/" + link.code(), link.url(),
                link.clicks(), link.expiresAt(), link.disabledAt(), link.createdAt());
    }
```

(`LinksService`'s constructor gains the repository, the `Clock`, the public URL `@Value` it already had from payments' sake, and the hosts property — appended, hand constructions updated. Note `disable` returns `Optional` here and the controller turns empty into the lesson's `LinkNotFoundException` (kind `NOT_FOUND`, code `link-not-found`) — the same shape `DishNotFoundException` has worn since Routing.)

The routes, in `links/LinksController.java`, behind a new policy action, `links:write`, for staff. `Action` gains `LINKS_WRITE("links:write")` and the exhaustive switch its staff case in the same edit — policy cells 27 → 30 (3 roles × 10 actions):

```java
    public record CreateLink(
            @jakarta.validation.constraints.NotBlank
            @jakarta.validation.constraints.Size(max = 2000) String url,
            java.time.OffsetDateTime expiresAt) {
    }

    @PostMapping("/links")
    @RequiresPermission(Action.LINKS_WRITE)
    public ResponseEntity<Envelope<LinkView>> create(
            AuthUser currentUser,
            @jakarta.validation.Valid @RequestBody CreateLink body) {
        var created = linksService.create(currentUser, body.url(), body.expiresAt());
        return ResponseEntity.status(201)
                .header("Location", "/l/" + created.code())
                .body(new Envelope<>(created, null));
    }

    @GetMapping("/links")
    @RequiresPermission(Action.LINKS_WRITE)
    public Envelope<Page<LinkView>> list(
            AuthUser currentUser,
            @RequestParam(defaultValue = "1") @jakarta.validation.constraints.Min(1) int page,
            @RequestParam(defaultValue = "20") @jakarta.validation.constraints.Max(100) int limit) {
        return new Envelope<>(linksService.list(page, limit), null);
    }

    @PostMapping("/links/{code}/disable")
    @RequiresPermission(Action.LINKS_WRITE)
    public Envelope<LinkView> disable(AuthUser currentUser, @PathVariable String code) {
        var disabled = linksService.disable(code)
                .orElseThrow(() -> new LinkNotFoundException(code));
        return new Envelope<>(disabled, null);
    }
```

(The list's offset paging is argued in one sentence: Listing 2's cursor codec exists for feeds that grow while you read them, and a staff list of a few thousand links, newest first, is not that feed — offset with a true total is the honest tool, and `Page` already says so.)

Note the idempotency filter's scope does **not** widen for `POST /links`: a double-tapped create makes two links with two codes, which is visible, harmless, and disable-able — the filter's allow-list is for POSTs whose duplicate is expensive or invisible (orders, payments, refunds), and a link you can see and switch off is neither.

## Step 6: the redirect
<!-- bite: 95ebfb20-2132-4089-a89f-1cb31fc574b0 -->

The redirect is for people with browsers, holding a flyer. It's mounted at `/l/{code}`, **outside** the versioned mounts other subjects carry — unversioned, as this subject's payments are — because a printed link lives for years; it can't move when the API gets a new version.

```java
package com.mamaput.mamaput.links;

import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LinksRedirectController {

    private static final String NOT_FOUND_PAGE =
            "<!doctype html><title>Link not found</title>"
                    + "<p>This short link doesn't lead anywhere Mama Put knows about. "
                    + "<a href=\"/menu\">See today's menu</a>.</p>";
    private static final String ENDED_PAGE =
            "<!doctype html><title>This promo has ended</title>"
                    + "<p>This promo has ended. <a href=\"/menu\">See today's menu</a>.</p>";

    private final LinksService linksService;

    public LinksRedirectController(LinksService linksService) {
        this.linksService = linksService;
    }

    @GetMapping("/l/{code}")
    public ResponseEntity<?> redirect(@PathVariable String code) {
        if (!code.matches("[0-9a-zA-Z]{4,11}")) {
            return html(HttpStatus.NOT_FOUND, NOT_FOUND_PAGE);
        }
        var followed = linksService.follow(code);
        return switch (followed.kind()) {
            case "missing" -> html(HttpStatus.NOT_FOUND, NOT_FOUND_PAGE);
            case "ended" -> html(HttpStatus.GONE, ENDED_PAGE);
            default -> ResponseEntity.status(HttpStatus.FOUND)
                    .header(HttpHeaders.LOCATION, followed.url())
                    .header(HttpHeaders.CACHE_CONTROL, "no-store")
                    .build();
        };
    }

    private static ResponseEntity<String> html(HttpStatus status, String page) {
        return ResponseEntity.status(status)
                .contentType(MediaType.TEXT_HTML)
                .header(HttpHeaders.CACHE_CONTROL, "no-store")
                .body(page);
    }
}
```

and the service side of `follow` — the click counted and the state judged in the service, the `ended` decision made fresh against the injected clock every time:

```java
    /** kind: "ok", "missing" or "ended". */
    public record Follow(String kind, String url) {
    }

    public Follow follow(String code) {
        var found = links.follow(code);   // counts the click and reads the link, one statement
        if (found.isEmpty()) {
            return new Follow("missing", null);
        }
        Link link = found.get();
        boolean ended = link.disabledAt() != null
                || (link.expiresAt() != null
                        && !link.expiresAt().isAfter(java.time.OffsetDateTime.now(clock)));
        return ended ? new Follow("ended", null) : new Follow("ok", link.url());
    }
```

**Which status, decided aloud.** Every answer here is chosen on purpose, and the 302 is *built by hand* as an explicit `ResponseEntity.status(FOUND)` rather than borrowed from a redirect helper, because the status is the decision and a helper buries it in a default somebody else chose (FastAPI's siblings fight exactly that default; here the explicit construction makes the choice greppable):

1. **302 Found, not 301.** A `301 Moved Permanently` tells the browser to remember the redirect and skip us next time. Then we can't count the click, and we can't switch the link off: a browser that cached it keeps going to the old address. `302` asks every time. `Cache-Control: no-store` makes sure no proxy remembers it either.
2. **410 Gone for an ended link.** `404` says "there's no such thing". `410` says "there was, and it's gone on purpose". The page explains the promo ended and links to today's menu, which is kinder than a dead end.
3. **HTML, not JSON.** Everywhere else, errors are the advice's problem documents. These answers go to a person holding a phone, so they get a small page.
4. **Counted once, here.** `follow`'s single `UPDATE ... RETURNING` counts the click and reads the link together — including clicks on ended links (someone did open it, and Mama may want to know the flyers are still being read). Part 2 replaces this with batched counting; the judging stays.

This route carries no gate annotations — anyone holding a flyer is the audience — so the startup audit (Authentication 3, grown in Authorization 1) classifies it **public**, and it is counted in the open like Payments and Webhooks 2's webhook: an operation we promise to browsers is an operation, hidden routes being a disease this subject doesn't cultivate. (Flask documents its redirect out of the pin; FastAPI counts its outside-the-versions redirect three times over. Each subject's counting rule is stated where it's spent — ours counts it once, in the public set.)

The pin moves with the route table, derived in the open: **47 + 4 (create, list, disable, redirect) = 51**, sets 14 → 15 public and 26 → 29 permission — 15 public + 7 login + 29 permission now. The contract test moves in the same change:

```java
        assertEquals(51, countOperations(document));   // 47 (reconciliation) + 4 link operations
```

## Worked example 2: five destinations, one accepted
<!-- bite: 587cc465-c2bd-4ac1-b3dd-1a71703bcdea -->

`LINK_HOSTS` is `mamaput.ng,www.mamaput.ng`. Run `checkDestination` over the obvious tries:

| Destination | Scheme | Parsed host | Userinfo | Verdict |
|---|---|---|---|---|
| `https://mamaput.ng/menu?promo=dec` | https | `mamaput.ng` | — | **accepted** |
| `https://mamaput.ng.evil.example/pay` | https | `mamaput.ng.evil.example` | — | refused: not in the set |
| `https://evilmamaput.ng/pay` | https | `evilmamaput.ng` | — | refused: not in the set |
| `http://mamaput.ng/menu` | http | `mamaput.ng` | — | refused: not https |
| `https://mamaput.ng@evil.example/pay` | https | `evil.example` | `mamaput.ng` | refused: userinfo (and host) |
| `javascript:alert(1)` | javascript | null | — | refused: not https |

One accepted of six. Note the fourth row's order of checks: scheme first, so `http://mamaput.ng` fails on scheme even though its host is allowed — the tests assert the code, not just the refusal, so the order is part of the contract.

## Seeing the answers
<!-- bite: 0c3d000e-0f46-4e64-8279-4c1a62148678 -->

Every answer `GET /l/{code}` can give.

![GET /l/code: a code of the wrong shape or one we never made is 404; a disabled link or a promo past its end date is 410 Gone; anything else is 302 Found with Location, so the next click comes back to us; 301 would let the browser remember it and skip us.](../../../images/sb8-redirect-answers.svg)

## The Java in this lesson
<!-- bite: 6d391b9b-37dc-4805-8c73-1898b6cd895d -->

1. **`StringBuilder.append(...).reverse()`**: Base conversion writes digits least-significant first; the builder collects them in that order and one `reverse()` puts the code right — the imperative shape of the siblings' prepend-in-a-loop.
2. **`SELECT nextval('link_ids')` through `queryForObject`**: The sequence is a function call in SQL, so the repository asks Postgres for the next number rather than keeping a counter in Java that two copies could both read. Gaps from failed inserts are the accepted price, stated in Step 5.
3. **`java.net.URI` over `java.net.URL`**: `URI` is a pure parser — it never resolves, never connects — and `getHost()` returning null for an unparseable authority makes refusal the default. The siblings' `new URL()`/pydantic parsing lands in the same place by different roads; §4 pins the difference that matters (one 422 door).
4. **The exhaustive `switch` over `followed.kind()`**: `"missing"` and `"ended"` are named; everything else falls to the redirect with its `Location` — written so a fourth kind tomorrow has to be *added* to this switch loudly rather than inferred.
5. **`HttpStatus.FOUND` built by hand**: The 302 is a visible, greppable decision in a `ResponseEntity`, not a helper's default. When a future reader asks "why not 301?", the status code is sitting in the source with this lesson one link away.
6. **`@Min(1)`/`@Max(100)` on request params**: The listing door's validation (Listing 1) applied to paging — a staff list refuses a negative page at the door with the same `400 invalid-request` as a bad menu query, rather than returning an empty page that looks like an empty table.

## Your project so far
<!-- bite: 45d328b4-56f1-4bb9-b5f9-d7b24e6202a9 -->

```text
mama-put/
├── src/main/resources/
│   ├── application.properties          ← + mama.put.link-hosts (env-overridable)
│   └── db/migration/
│       └── V018__links.sql             ← NEW: link_ids sequence from 238328, links
└── src/main/java/com/mamaput/mamaput/
    ├── auth/
    │   ├── Action.java                 ← + LINKS_WRITE("links:write")
    │   └── Policy.java                 ← staff branch gains it (cells 27 → 30)
    └── links/
        ├── Base62.java                 ← NEW: toCode / fromCode over long
        ├── Link.java                   ← NEW (+ LinkView presenter record)
        ├── LinksRepository.java        ← NEW: create / findByCode / follow / disable / list
        ├── PgLinksRepository.java      ← NEW @Profile("postgres"): nextval, clicks+1 returning
        ├── LinksService.java           ← NEW: checkDestination, create, follow, disable, list, view
        ├── LinkDestinationException.java ← NEW: one 422 door, four codes
        ├── LinkNotFoundException.java  ← NEW
        ├── LinksController.java        ← NEW: POST+GET /links, POST /links/{code}/disable (pin 51)
        └── LinksRedirectController.java← NEW: GET /l/{code} — 302 / 404 / 410, public, counted
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 7f2d5839-5e44-41a3-aee7-32ea2f8df86c -->

1. **Random codes without a unique index.** Clashes come sooner than you'd think. Use a sequence, or a unique index and a retry.
2. **Letting links point anywhere.** That's an open redirect, a gift to phishers. Allow-list the hosts.
3. **Checking hosts with `contains`, `startsWith` or `endsWith`.** Each one has an easy way round it. Parse with `URI.create` and compare exactly, as a set.
4. **Redirecting with 301.** Browsers remember it, so clicks stop reaching you and switched-off links keep working.
5. **Putting short links under a versioned mount.** Printed links last for years. Keep them outside the API's versions.
6. **Counting the click after judging the link, in two statements.** One `UPDATE ... RETURNING` counts and reads together; two statements let a disable land between them and miscount the story.

## Check your understanding
<!-- bite: 65cad9bf-db48-41e2-805c-2b11fd24dab6 -->

Try each one before you open the answer.

1. <!-- q: open id="dbd29c12" -->
   Write 1,000,000 in base 62 with the alphabet `0-9`, `a-z`, `A-Z`. Show each division.

   <details><summary>Answer</summary>

   1,000,000 ÷ 62 = 16,129 remainder 2. 16,129 ÷ 62 = 260 remainder 9. 260 ÷ 62 = 4 remainder 12. 4 ÷ 62 = 0 remainder 4. Reading the remainders from last to first: 4, 12, 9, 2. In the alphabet, 12 is `c`, so the code is `4c92`.

   </details>

2. <!-- q: mcq id="e042073a" -->
   Why does the sequence start at 238,328?

   - [x] It's $62^3$, the first number with four base-62 digits, so every code has at least 4 characters
   - [ ] It's the largest number a 4-character code can hold
   - [ ] Postgres sequences can't start at 1
   - [ ] So the codes look random

   <details><summary>Answer</summary>

   $62^3 = 238{,}328$ is `1000` in base 62, the first 4-character code. Starting there means every code is at least 4 characters, and the first link isn't `1`, which would tell everyone how few links exist.

   </details>

3. <!-- q: mcq id="fdc99998" -->
   The allow-list is `mamaput.ng`. Which destination does `checkDestination` accept?

   - [x] `https://mamaput.ng/menu?promo=dec`
   - [ ] `https://mamaput.ng.evil.example/pay`
   - [ ] `https://evilmamaput.ng/pay`
   - [ ] `http://mamaput.ng/menu`

   <details><summary>Answer</summary>

   Only the first. The second's host is `mamaput.ng.evil.example` and the third's is `evilmamaput.ng`, neither of which is exactly `mamaput.ng`. The fourth is `http:`, not `https:`.

   </details>

4. <!-- q: open id="29ff3183" -->
   A promo link was redirected with `301` for a week. Then staff disabled it. Why do some customers still reach the old promo page?

   <details><summary>Answer</summary>

   A `301` tells browsers the move is permanent, so they remember it and go straight to the old page without asking us again. Our server never sees those clicks, so it can't answer `410` or count them. A `302` makes the browser ask every time.

   </details>

5. <!-- q: mcq id="b617eafa" -->
   A customer opens a short link for a promo that ended yesterday. What does the server answer?

   - [x] 410 Gone, with a page pointing to today's menu
   - [ ] 404 Not Found
   - [ ] 302 to the promo page anyway
   - [ ] 400 Bad Request

   <details><summary>Answer</summary>

   410 Gone. The link existed and ended on purpose, and 410 says exactly that. The page helps the customer find today's menu instead of leaving them at a dead end.

   </details>

6. <!-- q: open id="fd9fcfbb" -->
   Why does the redirect route sit outside any versioned mount and carry no gate annotation — and how is it counted in the pin?

   <details><summary>Answer</summary>

   Printed links live for years, past any API version, so `/l/{code}` never moves; and anyone holding a flyer is the audience, so there is no login to require — the code's existence is the credential, as with the payment webhook. The audit therefore classifies it public, and the pin counts it in the open: 47 + 4 = 51, with the public set growing 14 → 15.

   </details>

## Check your understanding: worked problems
<!-- bite: b20da699-8d9c-4bca-89c1-c0858b33219a -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="e39ac031" answer="4c92" -->
   Decode the code `4c92` (alphabet `0-9`, `a-z`, `A-Z`) back to its sequence id.

   <details><summary>Answer</summary>

   4 × 62³ + 12 × 62² + 9 × 62 + 2 = 953,312 + 46,128 + 558 + 2 = **1,000,000** — shown one multiplication at a time in the worked example's divisions, run backwards.

   </details>

2. <!-- q: exact id="4f1b0651" answer="14776336" -->
   What is the first id that needs five base-62 characters?

   <details><summary>Answer</summary>

   Four characters hold ids below $62^4$. The first five-character id is $62^4$ itself: **14,776,336** (`10000` in base 62).

   </details>

3. <!-- q: mcq id="464f61e8" -->
   A staff member tries to create a link to `https://mamaput.ng@evil.example/pay`. What happens?

   - [x] Refused 422 `link-has-login` — and its host would fail the allow-list anyway
   - [ ] Created: the address starts with our host
   - [ ] Created: the host after parsing is `mamaput.ng`
   - [ ] Refused 400 by schema validation, before the service runs

   <details><summary>Answer</summary>

   `URI.create` parses the real host as `evil.example` and the userinfo as `mamaput.ng`. The userinfo check fires (scheme, then userinfo, then host), answering 422 `link-has-login`; the host would refuse it next regardless. Nothing is inserted.

   </details>

4. <!-- q: exact id="7f090752" answer="238329" -->
   The sequence has handed out its first id, 238,328. What numeric id does the second link get?

   <details><summary>Answer</summary>

   **238329**, code `1001` — $238{,}328 + 1$, one more than `1000`. The count of codes handed out is written in the codes themselves, which is fine for public flyer links and the reason private links would not use a sequence.

   </details>

## Practice
<!-- bite: d6f00857-dcd3-4fda-97ae-b19be9d21fff -->

1. Add the migration, `Base62` with a test that 100,000 ids give 100,000 different codes that decode back, and the links feature (repository, service, both controllers, permission).
2. Mount `GET /l/{code}` and make the 404 and 410 pages.
3. Try to create links to the six destinations from question 3 and the worked example, plus `javascript:alert(1)`.

**Done when** only the `https://mamaput.ng/...` destination is accepted; `curl -i` on a new link shows `302` with the right `Location`; a disabled link and an expired one both give `410`; a code like `ab!` gives `404` without a database query; and `GET /links` shows the click count going up.

## Tradeoffs and limits
<!-- bite: 0294f49c-ac72-44ef-9164-4a9076388bbc -->

- **Sequential codes are guessable.** Anyone who sees one code can walk its neighbours. For flyers that's the point; for anything private it would be a hole, and Step 3 names the long-random alternative rather than pretending the sequence is universally right.
- **The allow-list is config, not code.** Adding a host means editing `mama.put.link-hosts` and redeploying the property — deliberately harder than a database row, because a host added casually is an open redirect admitted casually.
- **One `UPDATE` per click is the part-1 truth.** Correct and simple, and exactly what part 2 replaces when the promo SMS makes one row the hottest in the database.
- **Offset paging on the staff list.** Fine at thousands of links; if the list becomes a feed, Listing 2's cursor codec is the named upgrade, not a rewrite.

## Before moving on
<!-- bite: 7c687cda-ead2-4e38-ab5b-19ae9dc44632 -->

Mama Put can now make short links that never clash, only go where Mama trusts, and end politely when a promo is over.

But each click is a Postgres read and a write on the same row. When Mama sends the promo SMS to 20,000 customers at noon, one link gets hundreds of clicks a second, and all of them queue for that one row.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/049-short-links-2|Short Links 2: Hot Links, Click Counts and Many Servers]]. A cache in two levels for the link everyone wants, and clicks counted in memory and written once a second.

## Related
<!-- bite: 39a756f3-5566-4084-922b-a266b9c7fa06 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Previous: Caching with Redis 2]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]] — the other habits that keep Mama Put's name from being used against its customers
- [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|Input Validation 2]] — the records whose doors these inputs pass through

## About this lesson
<!-- bite: 9b827df5-94a7-405e-bd8a-0c36ecbd06e0 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/046-short-links-1|Short Links 1: Codes, Redirects and Safe Destinations]]. Written from that lesson in Spring idiom (`java.net.URI` parsing with set-membership host checks instead of the siblings' `URL` objects, one 422 door for the whole destination policy pinned against their 400s; base 62 over `long` with append-and-reverse; the 302 built by hand as an explicit `ResponseEntity` status; the redirect unversioned on this subject's one-mount precedent and *counted* public in the pin, against Flask's undocumented exclusion and FastAPI's triple mount; offset paging for the small staff list against Listing 2's cursors, argued; a new `LINKS_WRITE` action forcing its policy case at compile time), against the post-Caching-2 state (pin 47 → 51 = 15 public + 7 login + 29 permission, policy cells 27 → 30), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the base-62 arithmetic (238,328 → `1000`, 1,000,000 → `4c92`, $62^4$ codes ≈ 121 years at 10,000 a month, 100,000-id round trip) and the six-destination verdict table were modelled in the batch diagram script (`scripts/diagrams/spring_batch8.py`, asserted before drawing) — but no Maven resolution, no `URI.create` behaviour on the pinned JDK beyond the standard library, no sequence allocation and no HTTP answer was observed, there being no Spring jars locally and no network installs; `@Max` parameter validation binding, `nextval` through `queryForObject`, and `URI` host parsing on userinfo-bearing input head this batch's live-check list. Lessons pin `postgres:17`; the `V018` sequence and table SQL, the codes for 100,000 ids and the clicks-increment update were exercised verbatim on a labelled scratch `postgres:16-alpine`.
- **Level:** Intermediate. Lesson 48, part 1 of 2 on short links, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers base-62 codes from a Postgres sequence, why not random codes, open redirects and exact host allow-lists, versionless redirect routes counted in the pin, and choosing 302, 404 and 410.
