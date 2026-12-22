---
id: 64f58532-c66b-4ef9-9ace-135cd2c1b9f0
---

# Security 2: Limits, Uploads and the Boring Things

**A limit is a promise about what the server will put up with: how big a body may be, how long a request may take to arrive, how large a file may be.**

## Before you start
<!-- bite: 218e06cf-ba27-4cfe-b415-b9f3ac9819fc -->

You should have the security headers, CORS and the rate limits from [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Security 1]].

After this lesson you will be able to:

1. Set size limits so huge requests can't tie the server up — and name honestly where timeouts live in Flask (server config, not app code).
2. Accept a photo upload safely: permission first, size limits, real type checks by magic bytes, safe names.
3. Name the everyday habits (HTTPS, secret-free logs, patched dependencies) that stop most attacks.

## What a limit is
<!-- bite: 7f140d93-26d7-41c6-8b6e-e49cf5891b4e -->

Headers, CORS and rate limits are in place. But one huge request, or one that dribbles in a byte a minute, can still tie the server up, and Mama wants photos uploaded by strangers. So how big may a request be, and how do you accept a file you can't trust? Every limit you don't choose is one an attacker chooses for you.

This is part 2 of 2. We set the limits, accept dish photos safely, and finish with the boring things that matter most.

## Where we stopped
<!-- bite: c18f3730-d4cd-40d8-8c65-01264b07846e -->

Part 1 stopped password guessing and other websites. Two attacks from the start of the lesson are left: requests that are huge or painfully slow, and "photos" that are really something else.

## Terms used in this lesson
<!-- bite: af570a64-20fe-4a2a-a663-d43ccce0cdb1 -->

1. **Magic bytes**: These are the first few bytes of a file, which say what kind of file it really is. A JPEG always starts with `FF D8 FF`, whatever its name says.

## Step 1: size limits and timeouts
<!-- bite: 72cf67f8-4d25-4780-a24c-7bdcc7fbab7e -->

Every limit is a promise about what the server will put up with. Write them down on purpose instead of accepting defaults.

**Body size.** Flask's `MAX_CONTENT_LENGTH` has been set since Errors 2 (1 MB there, for the 413 door). This lesson raises it to the photo-shaped number it will actually serve — 2 MB — with the reasoning in the open: JSON bodies in this API are bounded by the door models' field limits (names ≤80 chars, orders tiny), so a 2 MB ceiling costs JSON nothing and exists for the upload below. One global cap, both doors shaped by the same 413 problem:

```python
    app.config["MAX_CONTENT_LENGTH"] = 2_000_000  # 2 MB: photos fit, floods don't
```

**Time.** A slow client can open a connection and send one byte a minute, holding it open forever. Enough of those and the server runs out of worker threads. Here is the honest Flask difference: **there is no `server.requestTimeout` to set in app code**, because Flask doesn't own the socket — the WSGI server does. In development that's Werkzeug's dev server (its timeouts are what they are, and it's a laptop tool); in production it's gunicorn's `--timeout` / `--graceful-timeout` flags and the proxy's own read timeouts in front of it, which Production Config and Docker 3 configures when the whole system is containerised. The app-level promise you *can* keep in code is the one from Security 1: rate limits bound how many such connections one caller can hold. Name the layer each limit lives in, or you'll search the codebase for a setting that lives in the server's command line.

## Step 2: dish photos, uploaded safely
<!-- bite: 326310c0-201e-47b7-9940-240ed3ead792 -->

Mama wants a photo for each dish: `POST /menu/<int:dish_id>/photo`, a normal form upload with one file called `photo` — mounted on every menu blueprint (legacy, `/v1`, `/v2`) by the factory, permission-gated by `menu:write` like every other menu write (Authorization 1 already retired the staff key; the photo route joins the same policy).

Uploads are where many apps get hurt. Every part of an upload is chosen by the person sending it: the file's name, the type it *claims* to be, its size, and what's actually inside. We trust none of it.

```python
# app/menu/photos.py
import uuid
from pathlib import Path

from app.shared.errors import AppError

ALLOWED = {
    b"\xff\xd8\xff": "jpg",                      # JPEG
    b"\x89PNG\r\n\x1a\n": "png",                 # PNG
    b"RIFF": "webp",                             # WebP, checked fully below
}


def sniff_extension(data: bytes) -> str | None:
    for prefix, extension in ALLOWED.items():
        if data.startswith(prefix):
            if extension == "webp" and data[8:12] != b"WEBP":
                return None
            return extension
    return None


def save_photo(data: bytes, folder: Path) -> str:
    extension = sniff_extension(data)
    if extension is None:
        raise AppError(
            "invalid", "unsupported-image",
            "The photo must be a JPEG, PNG or WebP image.",
        )
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4()}.{extension}"
    (folder / name).write_bytes(data)
    return name
```

The view (inside the menu factory, like every other menu write):

```python
    @menu_bp.post("/<int:dish_id>/photo")
    @require_permission("menu:write")
    def upload_photo(dish_id):
        uploaded = request.files.get("photo")
        if uploaded is None:
            raise AppError(
                "invalid", "photo-required",
                "Send the image in a field called 'photo'.",
            )
        data = uploaded.read()
        if len(data) > 2_000_000:
            raise AppError("invalid", "file-too-large", "Photos can be at most 2 MB.")
        filename = save_photo(data, photo_folder)
        return ok(present(menu_service.set_photo(dish_id, filename)))
```

Each line stops a real attack:

1. **`require_permission` runs before any byte is read.** Otherwise anyone could make the server read 2 MB before being told no. Check who they are first, then accept their bytes. (Decorator order is the enforcement: the permission wrapper runs first, the view — and its `request.files` read — second.)
2. **Size is capped twice, on purpose:** the global `MAX_CONTENT_LENGTH` (413 problem from Errors 2, before our code runs) and the explicit 2 MB check for the file itself, so the limit survives even if someone later raises the global cap for another feature.
3. **Magic bytes decide the type.** The client says `Content-Type: image/jpeg` and names it `jollof.jpg`. Both are just claims. An HTML page renamed to `.jpg` starts with `<html>`, not `FF D8 FF`, and `sniff_extension` returns `None`. WebP needs both halves of its signature (`RIFF` at 0, `WEBP` at offset 8), which is why that branch checks twelve bytes, not four.
4. **We make the file name** with `uuid4()`. A client-chosen name like `../../server.ts` could write *outside* the photos folder and overwrite our code (`Path.write_bytes` would happily do it under a crafted name if we ever joined one). A random name can't, and nobody can guess other photos' names either.
5. **The extension comes from the real type**, not from what was uploaded.

Serve them back from the same folder with Flask's own static handling — `create_app` takes the photo folder and mounts it at `/photos`:

```python
    app = Flask(__name__, static_folder=str(photo_folder), static_url_path="/photos")
```

Because of `nosniff` (Security 1), a browser treats each one as exactly the image type the server says. The photo's file name is stored on the dish (`migrations/009_dish_photos.sql`: `ALTER TABLE dishes ADD COLUMN photo text;`), the presenters gain a `photo` field (null until a photo exists — a safe, additive change inside v1/v2 both), and `menu_service.set_photo` is one `UPDATE dishes SET photo = %s`. The upload view exists on all three menu mounts, so the docs pin moves again in this same change: 36 + 3 (one photo operation per mount) = **39**, with the static `/photos/` machinery excluded from the pin for the same stated reason flasgger's own routes were.

Two steps further, for later. Real systems **re-encode** every uploaded image (Pillow is Python's tool for it), which throws away anything hidden inside it and strips the location data phones put in photos. And they store files in **object storage** (Amazon S3, Cloudflare R2, Google Cloud Storage), not on the server's own disk, so every copy of the app sees every photo. When we put the app in containers in [[backend/frameworks/flask/08-production/087-production-config-and-docker-3|Production Config and Docker 3]], the local disk stops being a safe place for anything that must last.

## Seeing a photo checked
<!-- bite: 2ce08107-fe19-421d-9695-7306f4fb38f1 -->

The four checks a photo passes through, in order, and where each failure goes.

![A dish photo checked at every step: require_permission menu:write before reading any bytes, a 2 MB size cap (a 3 MB photo gets 413), magic-byte sniffing for JPEG, PNG or WebP (an HTML file renamed .jpg gets 400 unsupported-image), then a random uuid file name of our own with the extension from the real type](../../../images/fl-upload.svg)

## Step 3: the boring things that matter
<!-- bite: 5521aa76-ab33-4b64-ba4b-2b0ab45ed507 -->

1. **HTTPS everywhere.** Tokens and passwords travel in every request. In production, the proxy handles HTTPS, and HSTS (from Security 1) keeps browsers on it.
2. **Never log secrets.** No `Authorization` headers, no passwords, no refresh tokens in logs. Our logger prints method, path, status and request ID — and nothing else — by construction. When Observability adds fields, they get redacted there.
3. **Keep dependencies patched.** `uv pip audit` (via the `pip-audit` tool, e.g. `uvx pip-audit`) lists packages with known holes. Most attacks on small companies use bugs that already have fixes. In CI and Deployment 3, a bot opens a pull request when an update is available.
4. **Commit the lockfile.** `uv.lock` makes sure production installs exactly what you tested, not "whatever's newest today".
5. **Give each part the least power it needs.** The app's database user should not be allowed to drop tables. (Production Config and Docker 2 does this with a separate migration user.)

## The Python in this lesson
<!-- bite: 07da5c8c-0f0e-4bcd-a9fb-291738a65909 -->

1. **`request.files.get("photo")`**: Flask parses multipart form data into `request.files`, a dict of uploaded files by field name. `.get` returns `None` when the field is absent — the `photo-required` 400 — instead of a `KeyError` 500.
2. **Reading `uploaded.read()` into memory**: Fine at a 2 MB cap (the global limit bounds it before this line). At larger caps you'd stream to disk instead; the cap is what makes the simple version safe here.
3. **`data.startswith(prefix)` on bytes**: Prefix matching on the raw bytes — the magic-byte test. `b"\xff\xd8\xff"` is a bytes literal; the `\xff` escapes are the bytes themselves, not text.
4. **`uuid.uuid4()`**: A random 128-bit name. Unguessable, collision-proof for our volumes, and containing no client input whatsoever.
5. **`Flask(..., static_folder=..., static_url_path="/photos")`**: Flask's built-in static serving, pointed at the uploads folder. Files are served with the content type sniffed off the name our code chose — which came from the *real* type, closing the loop with `nosniff`.

## Your project so far
<!-- bite: 40e2dbe5-f6f2-4db0-b7af-b43168ad3ce2 -->

```text
mama-put/
├── .env · .env.example · .gitignore · pyproject.toml (flask-cors added in Security 1)
├── migrations/
│   ├── 001 … 008
│   └── 009_dish_photos.sql       ← NEW: dishes.photo text (the file name)
├── uploads/photos/               ← NEW: uploaded photos (git-ignored; object storage later)
├── openapi/openapi.json          ← regenerated: 39 operations (photo upload x3 mounts)
└── app/
    ├── main.py                   ← MAX_CONTENT_LENGTH 2 MB; static /photos from the photo folder
    ├── menu/
    │   ├── photos.py             ← NEW: sniff_extension, save_photo (magic bytes, random names)
    │   ├── presenters.py         ← photo field, both versions, null until uploaded
    │   └── routes.py             ← POST /<int:dish_id>/photo behind menu:write
    └── shared/rate_limits.py     ← (from Security 1)
```

## Common mistakes
<!-- bite: 4eb1e739-88a8-40a5-b969-08c30b0552e6 -->

1. **Trusting an upload's name, size or claimed type.** Check the magic bytes, set limits, and make your own name.
2. **Accepting an upload before checking permission.** Check who they are, then read their bytes — decorator order is the enforcement.
3. **Saving uploads where the app serves code, or with the client's file name.** That's how files get overwritten or run.
4. **Logging tokens or passwords.** Logs get shared, copied and leaked far more casually than databases.
5. **No limits at all, "because the defaults are fine".** Choose every limit on purpose — and name the layer it lives in (app config vs server command line).

## Check your understanding
<!-- bite: 6a79f8fa-4b1f-4331-bb84-62f58df4f5cd -->

Try each one before you open the answer.

1. <!-- q: open id="e9cf99e2" -->
   Someone uploads `photo.jpg` with `Content-Type: image/jpeg`, but the file is an HTML page. Which check stops it, and what would have happened without `nosniff`?

   <details><summary>Answer</summary>

   `sniff_extension` finds no JPEG/PNG/WebP signature in the first bytes, so `save_photo` refuses it with `unsupported-image`. Without that check *and* without `nosniff`, a browser opening the "photo" might sniff it as HTML and run any script inside it, on our domain.

   </details>

2. <!-- q: exact id="3034ce5a" answer="2000000" accept="2,000,000|2MB|2 MB" -->
   The photo limit in this subject is `MAX_CONTENT_LENGTH = 2_000_000`. How many bytes may one upload be?

   <details><summary>Answer</summary>

   2,000,000 bytes — the global Flask cap (a bigger body gets the 413 problem before any view runs) and the per-file check below it agree on the same number.

   </details>

3. <!-- q: exact id="e896cb4f" answer="413" -->
   Mama uploads a 3 MB photo. What status does she get?

   <details><summary>Answer</summary>

   413: `MAX_CONTENT_LENGTH` refuses the body at the door with the `body-too-large` problem from Errors 2 — before the view, the permission decorator's inner code, or any file handling runs.

   </details>

4. <!-- q: mcq id="331d98bc" -->
   Why does the photo route check `require_permission` before the view reads any uploaded bytes?

   - [x] So strangers can't make the server read their bytes at all
   - [ ] Because Flask needs `g.current_user` to parse multipart forms
   - [ ] Because permission checks are faster after uploads
   - [ ] It doesn't matter which comes first

   <details><summary>Answer</summary>

   Check who they are, then read their bytes. Otherwise anyone, logged in or not, can make the server read and hold 2 MB per request.

   </details>

5. <!-- q: mcq id="35241860" -->
   Why save each photo as `<random uuid>.jpg` instead of the name the client sent?

   - [x] The client's name could overwrite files, clash, or carry a dangerous extension
   - [ ] Random names are shorter
   - [ ] Browsers can't show files with spaces
   - [ ] So the photo can't be found

   <details><summary>Answer</summary>

   The client's name could overwrite another file (`../../server.ts`), clash with another dish's photo, or carry an extension that runs. Our own name, with an extension from the real type, avoids all three.

   </details>

6. <!-- q: exact id="ce80d6c4" answer="39" -->
   The docs pin was 36 after Authorization 2. The photo upload mounts on legacy, v1 and v2 (the static `/photos/` serving is machinery, excluded like flasgger's routes). What does the contract test assert now?

   <details><summary>Answer</summary>

   39 = 36 + 3. The pin moves in the open, derived from the route table, in the same change that adds the routes.

   </details>

## Practice
<!-- bite: b2737bc7-40db-4921-b67a-20503fb22fc6 -->

1. Move `ALLOWED_ORIGINS`, the rate-limit numbers and the photo size into `.env`, read in `create_app()` and passed through config.
2. Run a dependency audit (`uvx pip-audit`). Read what it reports, and update anything it can fix without breaking changes.
3. Upload a real JPEG, a PNG named `.jpg`, and an HTML file named `.jpg`, and record the three answers.

**Done when** the settings come from `.env`; a renamed HTML file is refused as `unsupported-image`; a 3 MB photo gets 413; the PNG serves from `/photos/` with an image content type; and the audit reports nothing it can fix safely.

## Before moving on
<!-- bite: b15a5b4c-0a34-476e-aaed-2686f29b2330 -->

Mama Put API can now stand on a busy road: headers that keep browsers safe, CORS for its own websites only, rate limits that make guessing hopeless, uploads it actually checks, and limits on everything.

But there's one attack that isn't an attack at all. Ada's phone goes into a tunnel just as she taps "Place order". The request reaches us, we create the order, but the answer never reaches her phone. Her app does what good apps do: it tries again. Now Ada has two orders, and in Payments and Webhooks 1, she'll have paid twice. No firewall stops this. The fix is making "place order" safe to repeat.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/032-idempotency-1|Idempotency 1]]. Which requests are already safe to repeat, the `Idempotency-Key` header, and the store that remembers each key.

## Related
<!-- bite: 9d59097f-a074-49ee-be90-64133835ddd3 -->

- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]] · [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]] — the ideas in any framework
- [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Previous: Security 1]]
- [[cybersecurity/index|Cybersecurity]] — the attacks in more depth

## About this lesson
<!-- bite: f06b88f4-68fb-433b-9f01-c9b1c4027ce7 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2]] in Flask idiom (`MAX_CONTENT_LENGTH` door, hand-rolled magic-byte sniffing, uuid names, built-in static serving; timeouts honestly located in server config, not app code), and not run as a whole. Verified in scratch while writing: JPEG/PNG/WebP signature checks (HTML renamed `.jpg` refused `unsupported-image`), the 2 MB door answering 413 before the view, permission-before-bytes decorator order, random-name storage under the uploads folder with `/photos/` serving, and the docs pin extension 36 → 39. Scratch Postgres ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS).
- **Level:** Intermediate → Advanced. Lesson 31, part 2 of 2 on security, in [[backend/frameworks/flask/index|Flask]]. Covers body size limits, where timeouts honestly live in the Flask/WSGI stack, safe photo uploads (permission before bytes, magic bytes, random names, real extensions), and the everyday basics: HTTPS, secret-free logs, patched dependencies and least privilege.
