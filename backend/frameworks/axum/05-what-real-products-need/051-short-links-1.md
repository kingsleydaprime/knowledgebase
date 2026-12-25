---
id: 77aac445-eec0-471d-8f21-45d63ddd637d
---

# Short Links 1: Codes, Redirects and Safe Destinations

**A short link is a short address that your server answers by sending the browser somewhere else.**

## Before you start
<!-- bite: 2db27e26-51a2-49b0-b44a-568e560f4f2c -->

You should have:

1. The policy with markers from [[backend/frameworks/axum/04-who-can-do-what/033-authorization-1|Authorization 1]], so a handler can take `Can<LinksWrite>`.
2. `ValidatedJson` from [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]], and the cache from [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2]].

After this lesson you will be able to:

1. Turn a database sequence into short codes that can never collide.
2. Allow links only to places you trust, so your short links can't be used for phishing.
3. Answer a short link with the right status: 302, 404 or 410 — built by hand, because Axum's `Redirect` has no 302.

## What a short link is
<!-- bite: 35746144-a1bf-47fc-8e56-ec4e4e422db4 -->

Mama is printing 5,000 flyers for the December promo. The link to the promo page is 85 characters long, too long for an SMS and too ugly for paper. Can Mama Put make its own short links? **`mamaput.example/l/4c92` is stored next to a long address, and when someone opens it, the server answers "go there instead" with a redirect.** The short part, `4c92`, is the **code**. Nothing about the long address is in the code; the database remembers which goes with which.

This is part 1 of 2. Here we make codes, check where links may point, and redirect. Part 2 makes redirects fast for a link everyone is clicking at once, and counts the clicks without slowing anything down.

## What to install
<!-- bite: 55b3304f-e606-496c-9f64-74b9478ab5c1 -->

```bash
cargo add url
```

**`url`** parses web addresses the way browsers do: scheme, host, username, path. Step 4 checks destinations with it — never by matching strings.

## Where we stopped
<!-- bite: 28dd8718-0825-4b76-ad1d-b093e65e6ea5 -->

Mama Put's pages have long addresses. The December promo is:

```text
https://mamaput.example/menu?dish=jollof&utm_source=flyer&utm_campaign=december-promo
```

That's 85 characters. An SMS holds 160, and Mama wants to say more than the link. On a flyer, nobody types it.

[[backend/frameworks/axum/05-what-real-products-need/049-caching-1|Caching with Redis 1]] made the menu fast with a cache. The same ideas will make short links fast in part 2. First we need the links.

## Think of it like this
<!-- bite: 58b03947-2b96-47b8-a798-28cc89b938e5 -->

Mama's shop has numbered lockers by the door. She keeps a book: locker 41 holds Ada's order, locker 42 holds Bayo's. A customer only needs to remember "42". The number is short because the book holds everything else.

Mama hands out locker numbers in order, so two customers never get the same one, and she never has to check.

**Where the picture stops working.** A locker holds something. A short link holds only an address, and the server sends you to it without looking at what's there. If anyone could put any address in, they could send Mama's customers anywhere, under Mama's name. Step 4 is about that.

## Terms used in this lesson
<!-- bite: 617f35c9-7e0c-4201-9bb0-bd2032a225aa -->

1. **Code**: This is the short part of a short link, such as `4c92`.
2. **Redirect**: This is an answer that tells the browser to go to another address. It has a 3xx status and a `Location` header.
3. **Base 62**: This is a way of writing numbers with 62 symbols: the digits, then `a` to `z`, then `A` to `Z`. It's how a big number becomes a short code.
4. **Sequence**: This is a Postgres counter that hands out the next number, never the same one twice, even to transactions running at the same moment.
5. **Open redirect**: This is a link on a trusted site that sends people anywhere the link's creator chose. Attackers love them, because the link looks trustworthy.

## Step 1: the numbers
<!-- bite: 23d4b66b-73c8-46ee-98ef-8af7f76f0deb -->

A few rough sums decide the design before any code.

1. **Links**: Mama makes maybe 10,000 a month (flyers, SMS campaigns, one per rider sticker). That's 120,000 a year. At about 200 bytes a row, 24 MB. Nothing for Postgres.
2. **Codes**: with 62 symbols, 4 characters give $62^4 = 14{,}776{,}336$ codes, and 5 give $62^5 = 916{,}132{,}832$. Four characters last a very long time.
3. **Redirects**: about 100 a second at a busy lunchtime, and when a promo goes out by SMS, most of them are for **one** link.

So the table is small, the codes stay short, and the hard part is the redirect for one very popular link. That's part 2.

## Step 2: codes from a sequence
<!-- bite: ffaed0d6-d466-4f4f-9b82-ccfe603b379c -->

Two ways to make codes:

1. **Random**: pick 5 random characters. Simple, but two links can get the same code. With 100,000 links you'd expect about 5 clashes, out of 916 million possible codes. (That's the **birthday problem**: clashes grow with the *square* of the number of links.) So random codes need a unique index and a retry.
2. **From a sequence**: take the next number from a Postgres sequence and write it in base 62. Different numbers always give different codes. No clash is possible, so nothing to check.

We use the sequence. `src/links/base62.rs`:

```rust
//! Numbers from the `link_ids` sequence, written as short codes.

/// The 62 symbols, in order: digits, lower case, upper case.
const ALPHABET: &[u8; 62] = b"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

/// A number as its base-62 code, like 1_000_000 as "4c92".
pub fn to_code(mut n: i64) -> String {
    let mut code = Vec::new();
    loop {
        code.push(ALPHABET[(n % 62) as usize]);
        n /= 62;
        if n == 0 {
            break;
        }
    }
    code.reverse();
    String::from_utf8(code).expect("the alphabet is ASCII")
}

/// A code back to its number.
pub fn from_code(code: &str) -> i64 {
    code.bytes().fold(0, |n, b| {
        n * 62 + ALPHABET.iter().position(|&c| c == b).expect("a code character") as i64
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn codes_never_collide_and_round_trip() {
        let mut seen = std::collections::HashSet::new();
        for id in 238_328..338_328 {
            let code = to_code(id);
            assert!(seen.insert(code.clone()), "two ids, one code: {code}");
            assert_eq!(from_code(&code), id);
        }
        assert_eq!(to_code(238_328), "1000");
        assert_eq!(to_code(1_000_000), "4c92");
    }
}
```

It's the same as writing a number in base 10, digit by digit from the right, with 62 digits instead of 10. An `i64` is plenty: the sequence will not reach $2^{63}$ in any of our lifetimes, and the `%` and `/` on integers are exact.

## Seeing base 62
<!-- bite: a7f9d017-dbf7-4f7b-8d3c-719f9720ab36 -->

A few ids from the sequence, and the codes they become.

![Codes from a sequence: id 238,328 (62 cubed) is 1000 in base 62, 238,329 is 1001 and 1,000,000 is 4c92; four characters last until 14,776,335, the largest four-character code, about 121 years at 10,000 links a month; no two ids give the same code](../../../images/ax-base62.svg)

## Step 3: the table
<!-- bite: 34330c93-bd08-45ca-b6d8-f727880967d4 -->

`migrations/0012c_links.sql`. The lettered name sits it after `0012b_reconciliation_reports` and before `0013_stream_tickets`, until the subject's migrations are renumbered together:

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
<!-- bite: 346fa72a-2948-4828-85be-b708bed34d09 -->

A redirect sends people wherever the link says, with `mamaput.example` at the front. Picture a phishing message: "Your Mama Put order failed, pay again here: `mamaput.example/l/5xQ2`". It looks real, because it *is* Mama Put's site. It sends Ada to a fake Paystack page. That's an **open redirect**, and it's why short links must check their destinations.

Only staff can create links, but a staff account can be stolen. So links may only point to places Mama trusts, listed in config: `LINK_HOSTS=mamaput.example,www.mamaput.example` in `.env`. `main` reads it into the service as a set:

```rust
let link_hosts: std::collections::HashSet<String> =
    env("LINK_HOSTS")?.split(',').map(|h| h.trim().to_owned()).collect();
```

The request body, `src/links/model.rs` — the door checks length only; *where* the address points needs the host list, so the service checks it:

```rust
#[derive(Debug, Deserialize, Validate)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct NewLink {
    #[validate(length(min = 1, max = 2000, message = "must be 1 to 2000 characters"))]
    pub url: String,
    #[serde(default)]
    pub expires_at: Option<String>,
}
```

and in `src/links/service.rs`:

```rust
fn check_destination(url: &str, allowed_hosts: &HashSet<String>) -> Result<Url, LinkError> {
    let parsed = Url::parse(url).map_err(|_| LinkError::BadUrl)?;
    if parsed.scheme() != "https" {
        return Err(LinkError::NotHttps);
    }
    if parsed.host_str().is_none_or(|host| !allowed_hosts.contains(host)) {
        let mut hosts: Vec<&str> = allowed_hosts.iter().map(String::as_str).collect();
        hosts.sort_unstable();
        return Err(LinkError::HostNotAllowed(hosts.join(", ")));
    }
    if !parsed.username().is_empty() || parsed.password().is_some() {
        return Err(LinkError::HasLogin);
    }
    Ok(parsed)
}
```

(The hosts are sorted before joining, so the error sentence reads the same every time even though a `HashSet` has no order.)

## Step 4: why exact host names
<!-- bite: 4b7cabc5-80c0-4666-a297-ec1c52e7d0bb -->

Compare host names **exactly**, with a `HashSet`. The obvious shortcuts all let attackers through:

1. **`url.contains("mamaput.example")`** passes `https://evil.example/mamaput.example`.
2. **`host.ends_with("mamaput.example")`** passes `evilmamaput.example`. With a real ending like `.com`, anyone can buy such a name.
3. **`url.starts_with("https://mamaput.example")`** passes `https://mamaput.example.evil.example`.

`Url::parse` does the hard part: it finds the real host name the browser will use. `https://mamaput.example@evil.example` has host `evil.example`, and the set refuses it (the username check catches it too).

And only `https`. A link to `javascript:alert(1)` or `data:...` runs code in the browser, under our site's name.

## Step 5: creating a link
<!-- bite: fb43931c-610b-43cd-ae4d-4021978a125a -->

The store takes the next number, makes the code, and inserts both — `src/links/store.rs`:

```rust
#[async_trait]
pub trait LinkStore: Send + Sync {
    async fn create(&self, url: &str, created_by: i64, expires_at: Option<&str>)
        -> Result<LinkRow, StoreError>;
    // follow and disable are in step 6
}

impl PgLinkStore {
    async fn create(&self, url: &str, created_by: i64, expires_at: Option<&str>) -> Result<LinkRow, StoreError> {
    let id: i64 = sqlx::query_scalar!("SELECT nextval('link_ids')").fetch_one(&self.pool).await?;
    let code = to_code(id);
    sqlx::query_as!(
        LinkRow,
        r#"INSERT INTO links (id, code, url, created_by, expires_at)
           VALUES ($1, $2, $3, $4, $5::timestamptz) RETURNING *"#,
        id, code, url, created_by, expires_at,
    )
    .fetch_one(&self.pool)
    .await
    .map_err(Into::into)
    }
}
```

(The `$5::timestamptz` cast lets sqlx bind the expiry as the text it arrived as; the service has already parsed it with `jiff` and refused it if it isn't a real moment. A sequence never gives the same number twice, even if the `INSERT` then fails. A failed insert leaves a gap in the codes, which is harmless.)

The routes, in `src/links/handlers.rs`, behind a new policy row, `LinksWrite`, for staff, checked like every marker in [[backend/frameworks/axum/04-who-can-do-what/033-authorization-1|Authorization 1]]:

```rust
pub struct LinksWrite;
impl Permission for LinksWrite {
    const ACTION: Action = Action::LinksWrite;
}
// in allows(): Action::LinksWrite => staff,
```

```rust
async fn create(
    can: Can<LinksWrite>,
    State(links): State<LinkService>,
    ValidatedJson(new): ValidatedJson<NewLink>,
) -> Result<(StatusCode, Data<Link>), LinkError> {
    Ok((StatusCode::CREATED, Data(links.create(new, can.0.user_id).await?)))
}

pub fn router<S>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    LinkService: FromRef<S>,
{
    Router::new()
        .route("/links", post(create))
        .route("/links/{code}/disable", post(disable))
}
```

`LinkError` answers like every other service error in this app — the destination refusals are 422s with their own codes, an unknown link on disable is a 404, and a store failure is the calm 500:

```rust
impl IntoResponse for LinkError {
    fn into_response(self) -> Response {
        match self {
            LinkError::BadUrl => ApiError::new(StatusCode::UNPROCESSABLE_ENTITY, "link-not-a-url", "Not a web address", "That is not a URL we can parse.").into_response(),
            LinkError::NotHttps => ApiError::new(StatusCode::UNPROCESSABLE_ENTITY, "link-not-https", "Short links must go to an https address", "Short links must go to an https address.").into_response(),
            LinkError::HostNotAllowed(hosts) => ApiError::new(StatusCode::UNPROCESSABLE_ENTITY, "link-host-not-allowed", "That host is not allowed", &format!("Short links can only go to {hosts}.")).into_response(),
            LinkError::HasLogin => ApiError::new(StatusCode::UNPROCESSABLE_ENTITY, "link-has-login", "Short links can't carry a username or password", "Short links can't carry a username or password.").into_response(),
            LinkError::NotFound(code) => ApiError::new(StatusCode::NOT_FOUND, "link-not-found", "Link not found", &format!("No short link {code}.")).into_response(),
            LinkError::Store(e) => ApiError::internal(e).into_response(),
        }
    }
}
```

The service checks the destination, asks the store, and builds the short address from `PUBLIC_URL` (already in `.env` since payments): `https://mamaput.example/l/4c92` in the `shortUrl` field. And `GET /v2/links` lists them, newest first, with their clicks, using [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-2|Listing 2]]' cursor pages — itself behind `LinksWrite`, since click counts are staff business.

## Step 6: the redirect
<!-- bite: bc4904b6-1de4-4475-98ce-6e07e5f4f426 -->

The redirect is for people with browsers, holding a flyer. It's mounted in `src/lib.rs` at `/l/{code}`, **outside** `/v1` and `/v2`. A printed link lives for years; it can't move when the API gets a new version.

```rust
/// Outside the versions, on purpose: printed links outlive API versions.
pub fn redirect_router<S>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    LinkService: FromRef<S>,
{
    Router::new().route("/l/{code}", get(handlers::redirect))
}
```

```rust
async fn redirect(State(links): State<LinkService>, Path(code): Path<String>) -> Response {
    if !code_shape(&code) {
        return html(StatusCode::NOT_FOUND, not_found_page());
    }
    match links.follow(&code).await {
        Followed::Missing => html(StatusCode::NOT_FOUND, not_found_page()),
        Followed::Ended => html(StatusCode::GONE, ended_page(&links.public_url)),
        Followed::Ok(url) => {
            // Axum's Redirect::temporary is 307 and Redirect::to is 303. We want 302, so build it.
            let mut response = StatusCode::FOUND.into_response();
            response.headers_mut().insert(header::LOCATION, HeaderValue::from_str(&url).expect("a stored URL"));
            response.headers_mut().insert(header::CACHE_CONTROL, HeaderValue::from_static("no-store"));
            response
        }
    }
}

/// 4 to 11 alphanumeric characters: every code we make, and nothing else reaches the database.
fn code_shape(code: &str) -> bool {
    (4..=11).contains(&code.len()) && code.bytes().all(|b| b.is_ascii_alphanumeric())
}
```

`follow` counts the click and reads the link in one statement:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = $1
RETURNING url, expires_at, disabled_at
```

and the service decides `Ended` from `disabled_at`, or from `expires_at` being in the past. A code of the wrong shape never reaches the database at all.

## Step 6: which status
<!-- bite: 6f74d603-4d11-4679-b4ad-ab0012e7899e -->

Every answer here is chosen on purpose.

1. **302 Found, not 301.** A `301 Moved Permanently` tells the browser to remember the redirect and skip us next time. Then we can't count the click, and we can't switch the link off: a browser that cached it keeps going to the old address. `302` asks every time. `Cache-Control: no-store` makes sure no proxy remembers it either.
2. **410 Gone for an ended link.** `404` says "there's no such thing". `410` says "there was, and it's gone on purpose". The page explains the promo ended and links to today's menu, which is kinder than a dead end.
3. **HTML, not JSON.** Everywhere else, errors are [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors and Structured Responses 1]]' problem details. These answers go to a person holding a phone, so they get a small page.

## Seeing the answers
<!-- bite: 1dc9cbea-9b66-410c-b370-9fdd8c619d18 -->

Every answer `GET /l/{code}` can give.

![GET /l/{code}: a code of the wrong shape or one we never made is 404; a disabled link or a promo past its end date is 410 Gone; anything else is 302 Found with Location, so the next click comes back to us; 301 would let the browser remember it and skip us](../../../images/ax-redirect-codes.svg)

## The Rust in this lesson
<!-- bite: 5e7f88a5-c4b3-4e46-a969-570df875f0c3 -->

1. **`nextval('link_ids')` with `query_scalar!`**: The checked macro returns the one column as the type written, `i64` here.
2. **`ALPHABET[(n % 62) as usize]`**: Indexing a byte string gives a `u8`; `as usize` because slicing wants that. The alphabet is `&[u8; 62]`, so no char decoding on the way.
3. **`code.reverse()` then `String::from_utf8`**: Digits come out last-first; reversing the bytes, then turning bytes into a `String` that can only fail if the alphabet stops being ASCII.
4. **`Url::parse`, `scheme()`, `host_str()`, `username()`**: The `url` crate's parsed pieces — compare `host_str`, never the raw string.
5. **Building a 302 by hand**: `StatusCode::FOUND.into_response()`, then `headers_mut().insert(LOCATION, ...)`, the same moves [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2]]' `cacheable` makes. Axum's `Redirect` offers 303, 307 and 308 — none of them 302.

## Your project so far
<!-- bite: 3c1bd6ad-7bf1-47a2-9d4e-b20f7cfdea05 -->

```text
mama-put/
├── .env                          ← NEW: LINK_HOSTS (PUBLIC_URL is already there)
├── Cargo.toml                    ← url
├── migrations/
│   └── 0012c_links.sql           ← NEW: link_ids sequence from 238328, links
├── src/
│   ├── lib.rs                    ← the redirect router, outside the versions
│   ├── links/
│   │   ├── mod.rs                ← NEW: LinkService wiring, the redirect router
│   │   ├── base62.rs             ← NEW: to_code, from_code, with their test
│   │   ├── model.rs              ← NEW: NewLink, Link (with shortUrl), LinkRow
│   │   ├── store.rs              ← NEW: LinkStore, PgLinkStore (create, follow, disable)
│   │   ├── service.rs            ← NEW: check_destination, create, follow (missing / ended / ok)
│   │   └── handlers.rs           ← NEW: POST /v2/links, GET /v2/links, POST /v2/links/{code}/disable, GET /l/{code}
│   └── auth/policy.rs            ← NEW action: LinksWrite
└── src/main.rs                   ← LINK_HOSTS read into the service
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 040d5e3c-b3ba-4bb0-9870-890313b1e522 -->

1. **Random codes without a unique index.** Clashes come sooner than you'd think. Use a sequence, or a unique index and a retry.
2. **Letting links point anywhere.** That's an open redirect, a gift to phishers. Allow-list the hosts.
3. **Checking hosts with `contains`, `starts_with` or `ends_with`.** Each one has an easy way round it. Parse with `Url::parse` and compare `host_str` exactly.
4. **Redirecting with 301.** Browsers remember it, so clicks stop reaching you and switched-off links keep working.
5. **Putting short links under `/v2`.** Printed links last for years. Keep them outside the API's versions.
6. **Reaching for `Redirect::to`.** That is a 303, which turns a `POST` the browser replays into a `GET` — and, like 301, it is not the answer we chose. Build the 302.

## Check your understanding
<!-- bite: c56e17c0-886c-40e6-b27c-70bac99b91f3 -->

Try each one before you open the answer.

1. <!-- q: open id="22bc3d2a" -->
   Write 1,000,000 in base 62 with the alphabet `0-9`, `a-z`, `A-Z`. Show each division.

   <details><summary>Answer</summary>

   1,000,000 ÷ 62 = 16,129 remainder 2. 16,129 ÷ 62 = 260 remainder 9. 260 ÷ 62 = 4 remainder 12. 4 ÷ 62 = 0 remainder 4. Reading the remainders from last to first: 4, 12, 9, 2. In the alphabet, 12 is `c`, so the code is `4c92`.

   </details>

2. <!-- q: mcq id="0707a25e" -->
   Why does the sequence start at 238,328?

   - [x] It's $62^3$, the first number with four base-62 digits, so every code has at least 4 characters
   - [ ] It's the largest number a 4-character code can hold
   - [ ] Postgres sequences can't start at 1
   - [ ] So the codes look random

   <details><summary>Answer</summary>

   $62^3 = 238{,}328$ is `1000` in base 62, the first 4-character code. Starting there means every code is at least 4 characters, and the first link isn't `1`, which would tell everyone how few links exist.

   </details>

3. <!-- q: mcq id="8f1ae281" -->
   `LINK_HOSTS` is `mamaput.example`. Which destination does `check_destination` accept?

   - [x] `https://mamaput.example/menu?promo=dec`
   - [ ] `https://mamaput.example.evil.example/pay`
   - [ ] `https://evilmamaput.example/pay`
   - [ ] `http://mamaput.example/menu`

   <details><summary>Answer</summary>

   Only the first. The second's host is `mamaput.example.evil.example` and the third's is `evilmamaput.example`, neither of which is exactly `mamaput.example`. The fourth is `http`, not `https`.

   </details>

4. <!-- q: open id="96df5d30" -->
   A promo link was redirected with `301` for a week. Then staff disabled it. Why do some customers still reach the old promo page?

   <details><summary>Answer</summary>

   A `301` tells browsers the move is permanent, so they remember it and go straight to the old promo page without asking us again. Our server never sees those clicks, so it can't answer `410`. A `302` makes the browser ask every time.

   </details>

5. <!-- q: mcq id="220d2a2d" -->
   A customer opens a short link for a promo that ended yesterday. What does the server answer?

   - [x] 410 Gone, with a page pointing to today's menu
   - [ ] 404 Not Found
   - [ ] 302 to the promo page anyway
   - [ ] 400 Bad Request

   <details><summary>Answer</summary>

   410 Gone. The link existed and ended on purpose, and 410 says exactly that. The page helps the customer find today's menu instead of leaving them at a dead end.

   </details>

## Practice
<!-- bite: 95ea9c0f-7bb1-4a5a-8486-848e5149c247 -->

1. Add the migration, `base62.rs` with its test (100,000 ids give 100,000 different codes that decode back), and the links feature.
2. Mount `GET /l/{code}` and make the 404 and 410 pages.
3. Try to create links to the five destinations from question 3 and the step 4 list, plus `javascript:alert(1)`.

**Done when** only the `https://mamaput.example/...` destination is accepted; `curl -i` on a new link shows `302` with the right `Location`; a disabled link and an expired one both give `410`; a code like `ab!` gives `404` without a database query; and `GET /v2/links` shows the click count going up.

## Before moving on
<!-- bite: 59866f6d-2f96-49b9-b719-76c1cd7b1a7f -->

Mama Put can now make short links that never clash, only go where Mama trusts, and end politely when a promo is over.

But each click is a Postgres read and a write on the same row. When Mama sends the promo SMS to 20,000 customers at noon, one link gets hundreds of clicks a second, and all of them queue for that one row.

**Next:** [[backend/frameworks/axum/05-what-real-products-need/052-short-links-2|Short Links 2]]. A cache in two levels for the link everyone wants, and clicks counted in memory and written once a second.

## Related
<!-- bite: 7ea1df41-5235-4515-82cc-b4e0a0c72630 -->

- [[backend/16-build-real-systems/01-a-url-shortener/index|A URL Shortener]]: the same design, measured, in the core
- [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]: the other habits that keep Mama Put's name from being used against its customers
- [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Previous: Caching with Redis 2]]

## About this lesson
<!-- bite: 43d733e4-59f6-47ba-909c-821e2df9609b -->

- **Not run yet:** written from the [[backend/frameworks/express/05-what-real-products-need/046-short-links-1|Express version]] in Rust on 2026-12-12, without running the code. Listed in the live-runs checks for this batch.
- **Level:** Intermediate. Lesson 51, part 1 of 2 on short links, in [[backend/frameworks/axum/index|Axum]]. Covers base-62 codes from a Postgres sequence, why not random codes, open redirects and exact host allow-lists with the `url` crate, a versionless redirect route answering a hand-built 302, 404 or 410, and `Can<LinksWrite>`. Added as one of the missing Mama Put steps, written against Axum 0.8, sqlx 0.9 and PostgreSQL 18. Migration `0012c` sits between `0012b` and `0013` until the subject's migrations are renumbered together.
