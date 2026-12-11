---
id: f025a9ba-4c18-413c-9abf-17ea444ed2ef
---

# Security 2: Limits, Uploads and the Boring Things

**This lesson carries on from [[backend/frameworks/axum/04-who-can-do-what/029-security-1|Security 1: Headers, CORS and Rate Limits]].**

## Step 5: dish photos, uploaded safely
<!-- bite: 14754b3c-f9af-4796-8a6c-3c75d96fadca -->

Accepting files means accepting the most dangerous input there is. Five rules, each closing a known attack:

1. **A size limit for this route alone.** Photos are big; everything else keeps 16 KB.
2. **Check what the file is, from its bytes.** The name (`photo.jpg`) and the type the client claimed (`image/jpeg`) are just text the client chose.
3. **Choose our own name.** A client's file name could be `../../etc/passwd` or `index.html`.
4. **One folder, ours, outside the code.**
5. **Serve it so a browser can't run it**: the right `Content-Type`, `nosniff`, and our strict CSP.

A migration, `0006_dish_photos.sql`:

```sql
-- The file name of each dish's photo, in the uploads folder. Never a path the client chose.
ALTER TABLE dishes ADD COLUMN photo text;
```

`Dish` gains `photo: Option<String>`, every dish query returns it, `MenuStore` gets a `set_photo`, and v2's `DishV2` gains a `photoUrl` (a new optional field: a safe change, lesson 10). `src/menu/photos.rs` does the rest. What a file really is:

```rust
/// The only kinds of file we accept, told apart by their first bytes.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum ImageKind {
    Jpeg,
    Png,
    Webp,
}

impl ImageKind {
    /// What the bytes really are. The file's name and the type the client claimed are never trusted.
    pub fn sniff(bytes: &[u8]) -> Option<ImageKind> {
        match bytes {
            [0xFF, 0xD8, 0xFF, ..] => Some(ImageKind::Jpeg),
            [0x89, b'P', b'N', b'G', 0x0D, 0x0A, 0x1A, 0x0A, ..] => Some(ImageKind::Png),
            [b'R', b'I', b'F', b'F', _, _, _, _, b'W', b'E', b'B', b'P', ..] => Some(ImageKind::Webp),
            _ => None,
        }
    }
```

**Slice patterns** make this readable: `[0xFF, 0xD8, 0xFF, ..]` matches a slice that *starts* with those three bytes (`..` is "anything after"), `b'P'` is the byte for the letter P, and `_` is any one byte. Every JPEG starts `FF D8 FF`; every PNG starts with the same eight bytes; a WebP is `RIFF`, four bytes of length, then `WEBP`. Anything else is refused.

Saving, under a name we choose:

```rust
    /// Saves under a new random name, and returns it. Our name, our extension, our folder.
    pub async fn save(&self, bytes: &[u8], kind: ImageKind) -> std::io::Result<String> {
        let mut random = [0u8; 16];
        getrandom::fill(&mut random).map_err(std::io::Error::other)?;
        let name = format!("{}.{}", hex::encode(random), kind.extension());
        tokio::fs::write(self.dir.join(&name), bytes).await?;
        Ok(name)
    }
```

32 random hex characters and *our* extension, from what the bytes really are. A file called `../../../etc/passwd` becomes `eafaff0845b479a1f33e8d18742a3090.png`. **`tokio::fs::write`** writes without blocking a Tokio worker (it uses the blocking pool underneath, as lesson 12's hashing did).

The route, v2 only, because v1's dishes have no photo field:

```rust
/// `POST /menu/{id}/photo`, for v2 only: v1's dishes have no photo field.
pub fn router<S>() -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    MenuService: FromRef<S>,
    Photos: FromRef<S>,
    Keys: FromRef<S>,
{
    Router::new()
        .route("/menu/{id}/photo", post(upload))
        // This one route may take a big body. Every other route keeps the 16 KB limit.
        .layer(DefaultBodyLimit::max(MAX_PHOTO_BYTES + 64 * 1024))
}

async fn upload(
    _kitchen: Can<MenuWrite>,
    State(menu): State<MenuService>,
    State(photos): State<Photos>,
    Path(id): Path<i64>,
    mut form: Multipart,
) -> Result<Data<DishV2>, ApiError> {
    let field = form.next_field().await.map_err(bad_form)?.ok_or_else(|| no_photo("The form is empty."))?;
    if field.name() != Some("photo") {
        return Err(no_photo("Send the photo in a form field called `photo`."));
    }
    let bytes = field.bytes().await.map_err(bad_form)?;
    if bytes.len() > MAX_PHOTO_BYTES {
        return Err(ApiError::new(StatusCode::PAYLOAD_TOO_LARGE, "photo-too-large", "Photo too large", "At most 2 MB."));
    }
    let kind = ImageKind::sniff(&bytes).ok_or_else(|| {
        ApiError::new(StatusCode::UNSUPPORTED_MEDIA_TYPE, "not-an-image", "Not a photo we take", "Send a JPEG, PNG or WebP.")
    })?;

    menu.get(id).await?; // 404 before anything is written
    let name = photos.save(&bytes, kind).await.map_err(ApiError::internal)?;
    Ok(Data(menu.set_photo(id, &name).await?.into()))
}
```

1. **`DefaultBodyLimit::max(...)` on this router** raises the limit for this route only. The global 16 KB from lesson 6 still applies everywhere else: the inner layer is closer to the handler, so it wins. (The extra 64 KB is room for the form's own wrapping around the file.)
2. **`Multipart`** reads the form one field at a time. It's the last argument: like `Json`, it reads the body.
3. **`Can<MenuWrite>`**: only staff upload. Lesson 13's guard, unchanged.
4. **The dish is checked before the file is written**, so a request for a dish that doesn't exist leaves nothing on disk.

`Photos` is in `AppState`, made in `main` from `UPLOAD_DIR` (default `uploads`, created at start-up with `tokio::fs::create_dir_all`). Add `/uploads` to `.gitignore`. The files are served from that folder, in `app`:

```rust
        .nest_service("/uploads", ServeDir::new(state.photos.dir()))
```

**`ServeDir`** sends files from one folder and nowhere else: it refuses `..` in paths. It sets `Content-Type` from our extension, so a `.png` is always `image/png`, and the security headers from step 1 add `nosniff` and the strict CSP. (In production, photos usually go to object storage, like S3 or Cloudflare R2, served from a separate domain; then a mistake can't touch the API's origin at all. Practice 4.)

From a run:

```text
$ upload a real PNG
{"data":{"id":1,"name":"Jollof rice",...,"photoUrl":"/uploads/eafaff0845b479a1f33e8d18742a3090.png"}}

$ upload HTML named sneaky.jpg, claiming image/jpeg
{"type":".../problems/not-an-image","title":"Not a photo we take","status":415,...}

$ upload 3 MB
{"type":".../problems/bad-form","title":"Form can't be read","status":413,"detail":"Request payload is too large",...}

$ GET /uploads/eafaff0845b479a1f33e8d18742a3090.png
HTTP/1.1 200 OK
content-type: image/png
x-content-type-options: nosniff
content-security-policy: default-src 'none'; frame-ancestors 'none'
```

The sneaky file was HTML with a script in it. Had it been stored as it came, under its own name, a browser might have run it on our domain, with access to whatever our domain can reach. That's why every one of the five rules is there.

The upload route is described in the docs too (a `multipart/form-data` body with one `photo` field), so the docs test checks 16.

## Step 6: the boring things that matter
<!-- bite: 51e7054c-c893-4272-a2d6-ec08b685986c -->

The attacks that actually get most APIs aren't clever. A short list to keep:

1. **Keep dependencies up to date, and check them.** `cargo install cargo-audit`, then `cargo audit` checks every crate in `Cargo.lock` against the RustSec list of known holes. Lesson 39 runs it in CI.
2. **Secrets come from the environment** (`DATABASE_URL`, `JWT_SECRET`, `STAFF_KEY`), never from the code, never in git, and each one is different in each environment.
3. **Errors don't leak**: lesson 7's `ApiError::internal`.
4. **TLS at the edge.** The reverse proxy speaks HTTPS to the world (lesson 38); HSTS makes browsers insist on it.
5. **Log security events** (rate limits, reused refresh tokens, role changes) at `warn` or `info`, with the request id, and look at them.

## The Rust in this lesson
<!-- bite: 1c60a803-b728-4ee6-a887-1d7fc8744376 -->

1. **`SetResponseHeaderLayer::if_not_present` and `::overriding`**: add a header to every response, unless set already, or always.
2. **A function that takes a `Router` and returns it with layers on**, instead of naming a complicated layer type.
3. **`CorsLayer` and `AllowOrigin::list`**.
4. **`Arc<Mutex<HashMap<IpAddr, Bucket>>>`** and **`HashMap::entry(...).or_insert(...)`**: shared state, and "get, or put in and get".
5. **`HashMap::retain`**: drop entries that fail a test.
6. **`std::time::Instant` arithmetic**: `duration_since`, `as_secs_f64`, `Duration::mul_f64`.
7. **`into_make_service_with_connect_info::<SocketAddr>()`** and the **`ConnectInfo`** extension.
8. **`HeaderMap::get_all`**: every value of a header that can appear more than once.
9. **`Iterator::last`**: the final item.
10. **Slice patterns**, `[0xFF, 0xD8, 0xFF, ..]` and `[b'R', b'I', b'F', b'F', _, _, _, _, ...]`.
11. **Byte literals and byte strings**, `b'P'` and `b"RIFF"`.
12. **`Multipart`**, `next_field`, `name()` and `bytes()`.
13. **`tokio::fs::write` and `create_dir_all`**, and **`std::io::Error::other`**.
14. **`ServeDir`** and **`Router::nest_service`**: serve a folder under a path.

## Your project so far
<!-- bite: 59218ef8-3a69-4fe7-a4dd-cf01cb0b4d6f -->

```text
mama-put/
├── .env                   ← + ALLOWED_ORIGINS
├── .gitignore             ← + /uploads
├── Cargo.toml             ← tower-http + set-header, cors, fs; axum + multipart
├── migrations/
│   └── 0006_dish_photos.sql
└── src/
    ├── main.rs            ← HttpConfig, Photos, the login limiter; serve with connect info
    ├── lib.rs             ← AppState.http, .photos, .login_limiter; CORS early; docs CSP; /uploads; security_headers
    ├── docs.rs            ← + upload_photo, PhotoUpload; checks 16
    ├── http/
    │   ├── security.rs    ← HttpConfig, security_headers, docs_headers, cors
    │   ├── rate_limit.rs  ← RateLimiter (token bucket per address), rate_limit middleware; 1 test
    │   └── client_ip.rs   ← ClientIp: the connection, or our proxy's last X-Forwarded-For entry
    ├── auth/handlers.rs   ← signup, login, refresh behind the limiter
    └── menu/
        ├── photos.rs      ← Photos, ImageKind::sniff, the upload route with its own body limit; 1 test
        ├── store.rs       ← photo in every query; set_photo
        └── versions.rs    ← DishV2.photoUrl
```

## Common mistakes
<!-- bite: 33fed192-22f2-4c73-9c99-f18d1a101f5a -->

1. **Thinking CORS protects the API.** It protects visitors' browsers. `curl` doesn't care.
2. **`Access-Control-Allow-Origin: *`, or echoing back any origin.** Every website's pages can read your API with your visitors' browsers.
3. **CORS inside the auth layer.** Preflights carry no token, get a 401, and the browser never sends the real request.
4. **No limit on login.** Slow hashes, multiplied by a million guesses.
5. **Trusting `X-Forwarded-For` from anyone.** Every guess claims a new address.
6. **Trusting an upload's name or `Content-Type`.** Check the bytes; choose the name.
7. **Serving uploads from the API's own origin without `nosniff` and a strict CSP.** A disguised HTML file runs as your site.
8. **One body limit for every route.** Either uploads fail, or every route accepts megabytes.
9. **A rate limiter whose map grows forever.** It becomes the memory attack it was meant to stop.

## Check your understanding
<!-- bite: 1e7819bc-2407-4b42-a696-aab844d42d30 -->

1. Why can an API use `Content-Security-Policy: default-src 'none'` when most websites can't?
2. Who does CORS protect, and from what? Why doesn't it protect the API?
3. Why does the CORS layer sit before anything that can refuse a request?
4. In the token bucket, how are tokens added back, and why is there no background task?
5. Why does the rate limiter's map drop full buckets once it's large?
6. A client sends `X-Forwarded-For: 1.2.3.4`. What does Mama Put do with it, with and without `BEHIND_PROXY`?
7. Name the five upload rules, and an attack each one stops.
8. How does the photo route accept 2 MB when lesson 6 limited bodies to 16 KB?

<details>
<summary>Answers, after your attempt</summary>

1. Because an API only sends JSON, never pages that need scripts, styles or images. Forbidding everything costs nothing, and it means that if a bug ever put someone's text into a response as HTML, there'd be nothing it could load or run.
2. It protects people visiting other websites: it stops a page on another origin from using their browser, and whatever it's logged into, to read our responses. It doesn't protect the API, because CORS is enforced by browsers; `curl`, scripts and servers ignore it.
3. Because a browser's preflight `OPTIONS` request carries no token. If the login check ran first, the preflight would get a 401, and the browser would never send the real request.
4. Each time an address is seen, its bucket is topped up by the time since it was last seen, divided by the refill interval, up to the burst size. Working it out on demand means one sum per request and nothing running in between.
5. Because every new address adds an entry, so an attacker with many addresses could fill memory. A bucket that has refilled to full behaves exactly like no bucket at all, so it can be dropped safely.
6. Without `BEHIND_PROXY`, it's ignored; the connection's address is used. With it, only the last entry counts, the one our proxy added; anything the client wrote comes before it and is ignored.
7. A per-route size limit stops huge uploads filling memory or disk; checking the bytes stops an HTML or script file posing as a photo; our own name stops path tricks like `../../etc/passwd` and overwriting files; one folder of ours keeps uploads away from code and config; serving with the right `Content-Type`, `nosniff` and a strict CSP stops a browser running anything that slipped through.
8. The photo router has its own `DefaultBodyLimit::max(...)` layer. It's closer to the handler than the global 16 KB layer, so it sets the limit that the multipart extractor reads, for that route only.

</details>

## Practice
<!-- bite: c87123a5-4030-4e26-b7b6-a17589d4c46b -->

1. Add `Permissions-Policy: camera=(), microphone=(), geolocation=()` to the security headers. Why does an API bother?
2. Rate-limit `POST /v2/orders` per *user* instead of per address: ten orders a minute. Where does the key come from, and why is per-user better here?
3. When a dish gets a new photo, delete the old file. What happens if the delete fails, and should the request fail too?
4. Upload photos to object storage instead of a folder, with the `object_store` crate and a local MinIO, and send `photoUrl` as a link on another domain.
5. Serve Scalar's script yourself: download a pinned version, serve it from `/v2/docs/scalar.js`, and tighten the docs page's CSP to `script-src 'self'`.

**Done when** every response carries the security headers (the docs page with its own policy), CORS lets only `ALLOWED_ORIGINS` read responses and answers preflights before any auth, signup, login and refresh are rate-limited per real client address, `X-Forwarded-For` is only believed behind our proxy, photos are checked by their bytes, renamed, size-limited on their own route and served with the right type and `nosniff`, and `cargo test` passes.

## Before moving on
<!-- bite: 2e3deef0-aeff-4b16-b197-c23e0e494390 -->

Mama Put now defends itself against the everyday attacks: browsers are told how to protect visitors, only Mama's own web apps may call it from a browser, password guessing is slowed to uselessness, a faked address buys nothing, and a "photo" is a photo or it's refused.

One problem left, and it isn't an attacker. A customer on a bus taps "order". The request reaches us, we take the plate and save the order, and the answer is lost when the bus goes into a tunnel. The app, hearing nothing, tries again, and Ada has two jollofs and one bill. Next lesson: idempotency, with an `Idempotency-Key`, so a retried request happens exactly once.

## Related
<!-- bite: e11e1315-a72c-45ae-a529-d4d4cbfd83a9 -->

- [[backend/frameworks/axum/04-who-can-do-what/031-idempotency-1|Next: Idempotency]]
- [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|The same lesson in net/http]] — headers by hand, x/time/rate, and uploads
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] — the ideas, across languages
- [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]] — token buckets, windows, and shared limits
- [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]] — the upload rules in depth

## About this lesson
<!-- bite: 343b5476-4d42-49d1-b9fa-a36e78a67377 -->

**Level:** Advanced. Lesson 14 of the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8 and tower-http 0.7. Covers `nosniff`, `X-Frame-Options`, a strict CSP, `Referrer-Policy` and HSTS with `SetResponseHeaderLayer`, a looser CSP for the docs page and the supply-chain risk of an unpinned CDN script, CORS with an origin list from the environment placed before any refusal and what CORS does and doesn't protect, a token-bucket rate limiter per address with on-demand refill and a bounded map, finding the client's address from `ConnectInfo` and trusting only our proxy's last `X-Forwarded-For` entry, slowloris and why a proxy helps, and safe uploads: a per-route `DefaultBodyLimit`, magic-byte checks with slice patterns, random names, one folder, `ServeDir`, and serving with the right type, `nosniff` and a strict CSP.

Split from the old lesson *Security* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/axum/04-who-can-do-what/029-security-1|Security 1: Headers, CORS and Rate Limits]].
