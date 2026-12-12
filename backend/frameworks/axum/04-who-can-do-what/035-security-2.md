---
id: f025a9ba-4c18-413c-9abf-17ea444ed2ef
---

# Security 2: Limits, Uploads and the Boring Things

[[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]] defended the edge. Now the kitchen wants a photo of each dish — which means accepting files from strangers, the most dangerous input there is, and serving them back from our own domain. How does a "photo" prove it is one, and how is it kept from ever running as our site?

## Before you start
<!-- bite: 2df0727b-bba9-46c1-b709-f9f495364b77 -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]], so every response carries the security headers, CORS and the login limiter are in, and `cargo test` passes.

After this lesson you will be able to:

1. Accept file uploads safely: a size limit for the route alone, the real type read from the bytes, a name we choose, and a folder of ours.
2. Serve an upload so a browser can't run it: the right `Content-Type`, `nosniff`, and the strict CSP.
3. Keep the boring list: dependencies audited, secrets from the environment, errors that don't leak, TLS at the edge, security events logged.

## What a safe upload is
<!-- bite: 14a1bcbe-1364-4a99-b27e-519fc0ee31a3 -->

**A safe upload is a file accepted on our terms, not the sender's: its size capped for its route alone, its kind read from its own bytes, its name chosen by us, stored in our folder, and served back typed so no browser will execute it.** Every rule there closes a named attack; skip one and the attack it closed walks back in.

This is part 2 of 2 on security. Here dish photos arrive under those five rules, and the lesson ends with the boring things that matter most days.

## Where we stopped
<!-- bite: ce940aa3-b241-4a62-85c4-8aeda404e51a -->

Headers, CORS and the limiter are in, and a faked client address buys nothing. But the kitchen still cannot show what jollof looks like: `Dish` has no photo, there is nowhere to put one, and the first version of "accept a file" — take its name, its claimed type and its size on trust — is exactly how disguised HTML ends up running on an API's own domain.

## Terms used in this lesson
<!-- bite: a4d9eb9f-3139-4915-8403-1e0d3d251022 -->

1. **Magic bytes**: These are the first few bytes of a file, which say what kind of file it really is, whatever its name or claimed type says. Every JPEG starts `FF D8 FF`; every PNG starts with the same eight bytes.
2. **Multipart**: This is the form format browsers and phones use to send files, read one field at a time by Axum's `Multipart` extractor.

## Step 5: dish photos, uploaded safely
<!-- bite: 14754b3c-f9af-4796-8a6c-3c75d96fadca -->

Accepting files means accepting the most dangerous input there is. Five rules, each closing a known attack:

1. **A size limit for this route alone.** Photos are big; everything else keeps 16 KB.
2. **Check what the file is, from its bytes.** The name (`photo.jpg`) and the type the client claimed (`image/jpeg`) are just text the client chose.
3. **Choose our own name.** A client's file name could be `../../etc/passwd` or `index.html`.
4. **One folder, ours, outside the code.**
5. **Serve it so a browser can't run it**: the right `Content-Type`, `nosniff`, and our strict CSP.

A migration, `0008_dish_photos.sql`:

```sql
-- The file name of each dish's photo, in the uploads folder. Never a path the client chose.
ALTER TABLE dishes ADD COLUMN photo text;
```

`Dish` gains `photo: Option<String>`, every dish query returns it, `MenuStore` gets a `set_photo`, and v2's `DishV2` gains a `photoUrl` (a new optional field: a safe change, [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|Versioning 1]]). `src/menu/photos.rs` does the rest. What a file really is:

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

32 random hex characters and *our* extension, from what the bytes really are. A file called `../../../etc/passwd` becomes `eafaff0845b479a1f33e8d18742a3090.png`. **`tokio::fs::write`** writes without blocking a Tokio worker (it uses the blocking pool underneath, as [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication 1]]'s hashing did).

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

1. **`DefaultBodyLimit::max(...)` on this router** raises the limit for this route only. The global 16 KB from [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]] still applies everywhere else: the inner layer is closer to the handler, so it wins. (The extra 64 KB is room for the form's own wrapping around the file.)
2. **`Multipart`** reads the form one field at a time. It's the last argument: like `Json`, it reads the body.
3. **`Can<MenuWrite>`**: only staff upload. [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|Authorization 1]]'s guard, unchanged.
4. **The dish is checked before the file is written**, so a request for a dish that doesn't exist leaves nothing on disk.

`Photos` is in `AppState`, made in `main` from `UPLOAD_DIR` (default `uploads`, created at start-up with `tokio::fs::create_dir_all`). Add `/uploads` to `.gitignore`. The files are served from that folder, in `app`:

```rust
        .nest_service("/uploads", ServeDir::new(state.photos.dir()))
```

**`ServeDir`** sends files from one folder and nowhere else: it refuses `..` in paths. It sets `Content-Type` from our extension, so a `.png` is always `image/png`, and the security headers from step 1 add `nosniff` and the strict CSP. (In production, photos usually go to object storage, like S3 or Cloudflare R2, served from a separate domain; then a mistake can't touch the API's origin at all. See Practice.)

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

## Seeing a photo checked by its bytes
<!-- bite: b1fedabb-12ce-49b1-8c60-8ef79c7c80eb -->

The real PNG goes through and comes back from `/uploads` typed as a PNG, with `nosniff` and the strict CSP on it. The HTML file wearing a `.jpg` name is refused on its first bytes, before its name is ever believed.

![A dish photo is accepted only inside its own size limit, checked by its first bytes (JPEG, PNG or WebP magic) whatever its name claims, saved under a random name of ours in our folder, and served with the right type, nosniff and the strict CSP)](../../../images/ax-photo-upload.svg)

## Step 6: the boring things that matter
<!-- bite: 51e7054c-c893-4272-a2d6-ec08b685986c -->

The attacks that actually get most APIs aren't clever. A short list to keep:

1. **Keep dependencies up to date, and check them.** `cargo install cargo-audit`, then `cargo audit` checks every crate in `Cargo.lock` against the RustSec list of known holes. [[backend/frameworks/axum/08-production/098-ci-and-deployment-1|CI and Deployment 1]] runs it in CI.
2. **Secrets come from the environment** (`DATABASE_URL`, `JWT_SECRET`, `STAFF_KEY`), never from the code, never in git, and each one is different in each environment.
3. **Errors don't leak**: [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]]'s `ApiError::internal`.
4. **TLS at the edge.** The reverse proxy speaks HTTPS to the world ([[backend/frameworks/axum/08-production/093-production-config-and-docker-3|Production Config and Docker 3]]); HSTS makes browsers insist on it.
5. **Log security events** (rate limits, reused refresh tokens, role changes) at `warn` or `info`, with the request id, and look at them.

## The Rust in this lesson
<!-- bite: 1c60a803-b728-4ee6-a887-1d7fc8744376 -->

1. **Slice patterns**, `[0xFF, 0xD8, 0xFF, ..]` and `[b'R', b'I', b'F', b'F', _, _, _, _, ...]`.
2. **Byte literals and byte strings**, `b'P'` and `b"RIFF"`.
3. **`Multipart`**, `next_field`, `name()` and `bytes()`.
4. **`tokio::fs::write` and `create_dir_all`**, and **`std::io::Error::other`**.
5. **`ServeDir`** and **`Router::nest_service`**: serve a folder under a path.

(`SetResponseHeaderLayer`, `CorsLayer`, token-bucket state and `ConnectInfo` are [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]]'s list.)

## Your project so far
<!-- bite: 59218ef8-3a69-4fe7-a4dd-cf01cb0b4d6f -->

```text
mama-put/
├── .gitignore             ← + /uploads
├── migrations/
│   └── 0008_dish_photos.sql
└── src/
    ├── main.rs            ← Photos, from UPLOAD_DIR
    ├── lib.rs             ← AppState.photos; /uploads served
    ├── docs.rs            ← + upload_photo, PhotoUpload; checks 16
    └── menu/
        ├── photos.rs      ← Photos, ImageKind::sniff, the upload route with its own body limit; 1 test
        ├── store.rs       ← photo in every query; set_photo
        └── versions.rs    ← DishV2.photoUrl
```

Only the new or changed files are shown. Headers, CORS and the limiter are [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]]'s tree.

## Common mistakes
<!-- bite: 33fed192-22f2-4c73-9c99-f18d1a101f5a -->

1. **Trusting an upload's name or `Content-Type`.** Check the bytes; choose the name.
2. **Serving uploads from the API's own origin without `nosniff` and a strict CSP.** A disguised HTML file runs as your site.
3. **One body limit for every route.** Either uploads fail, or every route accepts megabytes.

(CORS, login-limit and forwarded-address mistakes are [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]]'s.)

## Check your understanding
<!-- bite: 1e7819bc-2407-4b42-a696-aab844d42d30 -->

Try each one before you open the answer. (The header, CORS and rate-limit questions are [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]]'s quiz now.)

1. <!-- q: open id="60bc5a4b" -->
   Name the five upload rules, and an attack each one stops.

   <details><summary>Answer</summary>

   A per-route size limit stops huge uploads filling memory or disk; checking the bytes stops an HTML or script file posing as a photo; our own name stops path tricks like `../../etc/passwd` and overwriting files; one folder of ours keeps uploads away from code and config; serving with the right `Content-Type`, `nosniff` and a strict CSP stops a browser running anything that slipped through.

   </details>

2. <!-- q: open id="5c83d618" -->
   How does the photo route accept 2 MB when [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]] limited bodies to 16 KB?

   <details><summary>Answer</summary>

   The photo router has its own `DefaultBodyLimit::max(...)` layer. It's closer to the handler than the global 16 KB layer, so it sets the limit that the multipart extractor reads, for that route only.

   </details>

3. <!-- q: mcq id="f62664ce" -->
   A file arrives named `sneaky.jpg`, claiming `image/jpeg`, whose first bytes are `<html><script>...`. What happens?

   - [ ] It is saved as a JPEG, because the name and type agree
   - [x] 415 not-an-image: `sniff` reads the bytes, and they are no JPEG, PNG or WebP we take
   - [ ] It is saved under a random name and served harmlessly

   <details><summary>Answer</summary>

   415 not-an-image. The name and the claimed `Content-Type` are text the client chose; `ImageKind::sniff` looks at the magic bytes, refuses, and nothing is written. Had it been stored as it came, a browser might have run that script on our domain.

   </details>

4. <!-- q: open id="2e1a3cb4" -->
   A 3 MB upload gets 413 `bad-form`, while the sneaky HTML above gets 415. Which check refuses each one?

   <details><summary>Answer</summary>

   Size first, type second — by different layers. The route's body limit (`MAX_PHOTO_BYTES` plus 64 KB of form wrapping) stops the 3 MB body before the handler reads a field, so the multipart extractor reports payload-too-large. The HTML file is small enough to arrive, reaches the handler, and is refused by `sniff` as not an image we take.

   </details>

5. <!-- q: open id="9a3e9517" -->
   Why does `upload` look the dish up (`menu.get(id)`) before saving the file?

   <details><summary>Answer</summary>

   So a request for a dish that doesn't exist leaves nothing on disk. The 404 comes first; only a real dish's photo is ever written, so refused uploads can't fill the folder with orphans.

   </details>

## Practice
<!-- bite: c87123a5-4030-4e26-b7b6-a17589d4c46b -->

1. When a dish gets a new photo, delete the old file. What happens if the delete fails, and should the request fail too?
2. Upload photos to object storage instead of a folder, with the `object_store` crate and a local MinIO, and send `photoUrl` as a link on another domain.

(The `Permissions-Policy` header, per-user rate limiting and self-served Scalar script are [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]]'s practice.)

**Done when** photos are checked by their bytes and refused if they are none of JPEG/PNG/WebP, renamed by us and kept in our folder, size-limited on their own route (2 MB) while every other route keeps 16 KB, checked against a real dish before anything is written, and served with the right type and `nosniff` under the strict CSP — and `cargo test` passes.

## Before moving on
<!-- bite: 2e3deef0-aeff-4b16-b197-c23e0e494390 -->

Mama Put now defends itself against the everyday attacks: browsers are told how to protect visitors, only Mama's own web apps may call it from a browser, password guessing is slowed to uselessness, a faked address buys nothing, and a "photo" is a photo or it's refused.

One problem left, and it isn't an attacker. A customer on a bus taps "order". The request reaches us, we take the plate and save the order, and the answer is lost when the bus goes into a tunnel. The app, hearing nothing, tries again, and Ada has two jollofs and one bill. Next lesson: idempotency, with an `Idempotency-Key`, so a retried request happens exactly once.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]]. Keys and the store, so a retried request happens exactly once.

## Related
<!-- bite: e11e1315-a72c-45ae-a529-d4d4cbfd83a9 -->

- [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Previous: Security 1]]
- [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Next: Idempotency]]
- [[backend/frameworks/net-http/04-who-can-do-what/030-security-1|The same lesson in net/http]] — headers by hand, x/time/rate, and uploads
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] — the ideas, across languages
- [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]] — token buckets, windows, and shared limits
- [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]] — the upload rules in depth

## About this lesson
<!-- bite: 343b5476-4d42-49d1-b9fa-a36e78a67377 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What a safe upload is" bite, Before/Where/Terms front matter it lacked, picture, tagged quiz split from part 1, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 35, part 2 of 2 on security, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8 and tower-http 0.7. Covers safe uploads: a per-route `DefaultBodyLimit` (2 MB plus form wrapping, against the global 16 KB), magic-byte checks with slice patterns (`FF D8 FF`, the PNG signature, `RIFF`..`WEBP`) refusing whatever the name and claimed type say, random names of ours in our own folder, the dish checked before anything is written, `Multipart` field reading, serving from `ServeDir` with the right type, `nosniff` and the strict CSP, and the boring list — `cargo audit`, secrets from the environment, internal errors that don't leak, TLS at the edge, and security events logged.
- **Written:** split from the old lesson *Security* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12. Earlier part: [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1: Headers, CORS and Rate Limits]].
