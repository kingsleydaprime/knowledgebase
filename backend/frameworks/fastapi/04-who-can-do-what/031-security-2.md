---
id: 92d9df89-8c70-4727-bc60-8644b29e455d
---

# Security 2: Limits, Uploads and the Boring Things

**A limit is a promise about what the server will put up with: how big a body may be, how long a request may take to arrive, how large a file may be.**

## Before you start
<!-- bite: b38e2a94-6fb2-4dab-8ed2-9e37d9ef2a4e -->

You should have security headers, CORS and the rate limits from [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Security 1]].

After this lesson you will be able to:

1. Set size limits so huge requests can't tie the server up — and say honestly where timeouts live in a uvicorn app.
2. Accept a photo upload safely: permission first, size limits, real type checks, safe names.
3. Name the everyday habits (HTTPS, secret-free logs, patched dependencies) that stop most attacks.

## What a limit is
<!-- bite: 73d76156-2ec4-4b18-8d36-2ba1c9825e82 -->

Headers, CORS and rate limits are in place. But one huge request, or one that dribbles in a byte a minute, can still tie the server up, and Mama wants photos uploaded by strangers. So how big may a request be, and how do you accept a file you can't trust? Every limit you don't choose is one an attacker chooses for you.

This is part 2 of 2. We set the limits we can set in-app, accept dish photos safely, and finish with the boring things that matter most.

## Where we stopped
<!-- bite: 9b3e140b-7e5e-4757-ad91-4f94c15c5376 -->

Part 1 stopped password guessing and other websites. Two attacks from the start of that lesson are left: requests that are huge or painfully slow, and "photos" that are really something else.

## Terms used in this lesson
<!-- bite: 918cd289-4070-466d-b164-548623572edb -->

1. **Magic bytes**: These are the first few bytes of a file, which say what kind of file it really is. A JPEG always starts with `FF D8 FF`, whatever its name says.
2. **413 Too Large**: This is the status for "your request body (or file) is bigger than we accept", answered before our code spends resources on it.
3. **Spooled upload**: This is how Starlette handles an uploaded file: small parts stay in memory, large parts stream to a temporary file on disk while arriving. Reading it is a deliberate act in your handler, not something that happened to you.

## Step 1: size limits now, timeouts where they live
<!-- bite: c2eb084e-83ba-47ab-8808-81954d5cef2d -->

Every limit is a promise about what the server will put up with. Write them down on purpose instead of accepting defaults.

**Body size.** FastAPI/Starlette imposes no default request-body cap of its own, so ours is a small middleware that refuses before parsing: `app/shared/body_limit.py`:

```python
from fastapi import Request

from app.shared.errors import send_problem

MAX_BODY_BYTES = 20 * 1024


async def body_size_limit(request: Request, call_next):
    length = request.headers.get("content-length")
    if length is not None and int(length) > MAX_BODY_BYTES:
        return send_problem(
            request, 413, "body-too-large", "Body too large",
            "Request bodies can be at most 20 KB.",
        )
    return await call_next(request)
```

Register it in `create_app` **before** the request-ID middleware registration, so the request ID is already on `request.state` when this middleware answers — the 413 problem carries one like every other. A dish or an order is a few hundred bytes; 20 KB is generous headroom and a hard wall for everything else. The honest limit of this check: it reads `Content-Length`, so a chunked body without one slips past the pre-check (FastAPI will still read it into memory to parse). The real enforcement for chunked abuse is the proxy in front (Production Config lessons) — this middleware is the cheap first line, stated as such.

**Time.** Here FastAPI/uvicorn differs from Express in a way you should hear plainly: there is no `requestTimeout` field to set on your app, because your code never owns the listening socket — uvicorn does. uvicorn exposes keep-alive idleness (`--timeout-keep-alive`), which is about idle connections between requests, not about a client dribbling headers for ten minutes. So the slowloris defence in a uvicorn deployment lives where it honestly belongs: in the proxy in front (Caddy's timeouts, in [[backend/frameworks/fastapi/08-production/094-ci-and-deployment-2|CI and Deployment 2]]), with the body-size wall above as the in-app backstop. Anyone promising you an app-level header timeout in uvicorn is selling you a knob that does not exist; counting on the proxy deliberately is the engineering answer.

## Step 2: dish photos, uploaded safely
<!-- bite: 671796e5-e90e-4aee-81e7-67af178769db -->

Mama wants a photo for each dish: `POST /menu/{dish_id}/photo` (per version mount, like every menu route), a multipart form upload with one file called `photo`. First the column it lands in — the next number in this subject's sequence, after `008`:

`migrations/009_dish_photos.sql`:

```sql
ALTER TABLE dishes ADD COLUMN photo text;
```

Uploads are where many apps get hurt. Every part of an upload is chosen by the person sending it: the file's name, the type it *claims* to be, its size, and what's actually inside. We trust none of it. `app/menu/photos.py`:

```python
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.shared.errors import AppError

MAX_PHOTO_BYTES = 2 * 1024 * 1024
ALLOWED = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}


def sniff(data: bytes) -> str | None:
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:4] == b"\x89PNG":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


async def save_photo(photo: UploadFile, folder: Path) -> str:
    data = await photo.read()
    if len(data) > MAX_PHOTO_BYTES:
        raise AppError("too_large", "file-too-large", "Photos can be at most 2 MB.")
    mime = sniff(data)
    if mime is None:
        raise AppError(
            "rule_broken", "unsupported-image",
            "The photo must be a JPEG, PNG or WebP image.",
        )
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4()}.{ALLOWED[mime]}"
    (folder / name).write_bytes(data)
    return name
```

(The `too_large` kind joins the error map taught in Errors 2 — `"too_large": 413` in `STATUS`, `"too_large"` in the `ErrorKind` literal — because a file-too-large refusal is a size fact, not a business rule. An unsupported image is refused input whose *content* is wrong, answered by the `rule_broken` kind like other content refusals; both wear the problem shape either way.)

The route, on the menu router (shown for one version; the version factory from Versioning 2 carries it to all mounts):

```python
@menu_router.post("/{dish_id}/photo", response_model=Envelope[out_model], deprecated=version == 1)
async def upload_dish_photo(
    dish_id: int,
    photo: UploadFile = File(...),
    actor: AuthUser = Depends(require_permission("menu:write")),
):
    file_name = await save_photo(photo, photos_folder)
    dish = await menu_service.set_photo(actor, dish_id, file_name)
    return {"data": present(dish, actor)}
```

`photos_folder` is a `Path` built in the lifespan and handed to the router factory through its existing dependency parameters, like the services. `menu_service.set_photo(actor, dish_id, file_name)` re-checks `can(actor, "menu:write")` inside the service (defence in depth, and the only check a future non-HTTP caller would hit), loads the dish or raises 404, stores the file name via the repository's `update_photo`, and returns the dish. Presenters gain the photo as a URL: `photo_url = f"/photos/{dish.photo}" if dish.photo else None` on both output models.

Each line stops a real attack:

1. **The permission dependency is a handler parameter, solved before the handler body runs.** And because Starlette spools uploads without reading them into your code, not one byte reaches `save_photo` until the handler — past the permission check — calls `await photo.read()`. Check who they are, then read their bytes: in FastAPI that order is structural, not a convention.
2. **At most 2 MB, checked by length after reading.** No 2 GB "photos". (The 20 KB body wall from Step 1 does not apply here — multipart bodies are exempted by path in that middleware, since a photo is the one legitimately large body this API accepts; the file limit is the real gate. Exempting the photo paths explicitly, and only those, instead of raising the global cap, keeps every other route's wall intact.)
3. **Sniffing reads the magic bytes.** The client says `Content-Type: image/jpeg` and names it `jollof.jpg`. Both are just claims. An HTML page renamed to `.jpg` starts with `<html>`, not `FF D8 FF`, and is refused. Python's standard library has no magic-byte sniffer, so `sniff` above checks the three signatures we accept by hand — three comparisons, no dependency.
4. **We make the file name** with `uuid.uuid4()`. A client-chosen name like `../../server.py` could write *outside* the photos folder and overwrite our code. A random name can't, and nobody can guess other photos' names either.
5. **The extension comes from the sniffed type**, not from what was uploaded.

Serve the photos as plain files from their own folder, mounted once in `create_app` (outside the version mounts — a photo URL is not versioned):

```python
from fastapi.staticfiles import StaticFiles

PHOTOS_DIR = Path("uploads/photos")
PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/photos", StaticFiles(directory=PHOTOS_DIR), name="photos")
```

Because of `nosniff` (Security 1), a browser treats each one as exactly the image type the server says.

Two steps further, for later. Real systems **re-encode** every uploaded image (with a library like Pillow), which throws away anything hidden inside it and strips the location data phones put in photos. And they store files in **object storage** (Amazon S3, Cloudflare R2, Google Cloud Storage), not on the server's own disk, so every copy of the app sees every photo. When we put the app in containers in [[backend/frameworks/fastapi/08-production/087-production-config-and-docker-3|Production Config and Docker 3]], the local disk stops being a safe place for anything that must last.

## Seeing a photo checked
<!-- bite: 90c1f018-8f33-41df-9cd9-03197f6cd442 -->

The four checks a photo passes through, in order, and where each failure goes.

![A dish photo checked at every step: the permission dependency runs before the handler reads any bytes, the 2 MB limit refuses a 3 MB photo with 413 file-too-large, magic-byte sniffing accepts only JPEG, PNG or WebP (an HTML file renamed .jpg gets unsupported-image), then a random uuid file name of our own is saved under uploads/photos](../../../images/fa-upload.svg)

## Step 3: the boring things that matter
<!-- bite: 9fad584d-38c2-4248-8d2a-b262c254552f -->

1. **HTTPS everywhere.** Tokens and passwords travel in every request. In production, the proxy handles HTTPS, and HSTS (from Security 1's headers) keeps browsers on it.
2. **Never log secrets.** No `Authorization` headers, no passwords, no refresh tokens in logs. When we add a real logger in Observability 1, we'll tell it to hide those fields — the print-based logging from Errors 2 already avoids printing request bodies.
3. **Keep dependencies patched.** `uvx pip-audit` lists packages with known holes. Most attacks on small companies use bugs that already have fixes. In CI and Deployment 3, a bot opens a pull request when an update is available.
4. **Commit the lockfile.** `uv.lock` makes sure production installs exactly what you tested, not "whatever's newest today".
5. **Give each part the least power it needs.** The app's database user should not be allowed to drop tables. (Production Config and Docker 2 does this with a separate migration user.)

## The Python in this lesson
<!-- bite: 9fce3c51-3aa4-4db0-9213-0d45912df755 -->

1. **`photo: UploadFile = File(...)`**: FastAPI's multipart declaration. `UploadFile` spools to a temp file past a size threshold (Starlette's doing, not yours to tune at this scale); `await photo.read()` is the deliberate moment bytes enter your code.
2. **`data[:3] == b"\xff\xd8\xff"`**: Byte-string slicing and comparison. `b"..."` literals are raw bytes, and slicing past the end of a short file safely yields less — a 2-byte file simply matches nothing.
3. **`uuid.uuid4()`**: Random UUIDs as file names — unguessable, collision-proof for practical purposes, and carrying no part of the client's claimed name.
4. **`Path.write_bytes(data)`**: `pathlib` writes the whole buffer in one call. The folder is created with `mkdir(parents=True, exist_ok=True)` so a fresh checkout works.
5. **`app.mount("/photos", StaticFiles(...))`**: Starlette mounts a whole sub-application (static file serving) at a path prefix, inside the same FastAPI app — middleware, error handlers and security headers apply to it like any route.

## Your project so far
<!-- bite: cd011412-a38d-4d59-93f6-0bcbeddd9522 -->

```text
mama-put/
├── .env · .env.example · .gitignore · pyproject.toml · uv.lock
├── migrations/
│   ├── 001 … 008
│   └── 009_dish_photos.sql       ← NEW: dishes.photo text (the file name)
├── uploads/
│   └── photos/                   ← NEW: uploaded photos (git-ignored; object storage later)
├── openapi.json                  ← regenerated (photo upload documented, 63 operations)
└── app/
    ├── factory.py                ← body-size middleware; /photos static mount
    ├── menu/
    │   ├── photos.py             ← NEW: sniff(), save_photo() (magic bytes, random names)
    │   ├── models.py             ← Dish gains photo; presenters gain photo_url
    │   └── routes.py             ← POST /{dish_id}/photo behind menu:write
    └── shared/
        ├── body_limit.py         ← NEW: 20 KB wall (photo paths exempt)
        └── errors.py             ← ErrorKind/STATUS gain "too_large" (413)
```

## Common mistakes
<!-- bite: 6ab66a61-de01-4f84-8a9a-08d81896f332 -->

1. **Trusting an upload's name, size or claimed type.** Check the magic bytes, set limits, and make your own name.
2. **Accepting an upload before checking permission.** Check who they are, then read their bytes.
3. **Saving uploads where the app serves code, or with the client's file name.** That's how files get overwritten or run.
4. **Logging tokens or passwords.** Logs get shared, copied and leaked far more casually than databases.
5. **No limits at all, "because the defaults are fine".** FastAPI's default is *no cap*. Choose every limit on purpose.
6. **Promising an in-app header timeout uvicorn doesn't have.** Slow-client defence belongs to the proxy in front; say so, and configure it there.

## Check your understanding
<!-- bite: f8eb9a30-5101-4280-93c7-1732495ea23b -->

Try each one before you open the answer.

1. <!-- q: open id="78a2c4e0" -->
   Someone uploads `photo.jpg` with `Content-Type: image/jpeg`, but the file is an HTML page. Which check stops it, and what would have happened without `nosniff`?

   <details><summary>Answer</summary>

   `sniff` finds none of the JPEG/PNG/WebP signatures in the first bytes, so `save_photo` refuses it with `unsupported-image`. Without that check *and* without `nosniff`, a browser opening the "photo" might sniff it as HTML and run any script inside it, on our domain.

   </details>

2. <!-- q: exact id="4a77271b" answer="2097152" accept="2,097,152" -->
   The photo limit is `2 * 1024 * 1024`. How many bytes is that?

   <details><summary>Answer</summary>

   2 × 1024 × 1024 = 2,097,152 bytes.

   </details>

3. <!-- q: exact id="d6c69de7" answer="413" -->
   Mama uploads a 3 MB photo. What status does she get?

   <details><summary>Answer</summary>

   413: `save_photo` refuses past 2 MB with the `too_large` kind, answered as a `file-too-large` problem — before anything is written to disk.

   </details>

4. <!-- q: mcq id="b867c7d3" -->
   Why does the photo route put the permission check in a dependency parameter instead of reading the file first and checking after?

   - [x] Dependencies solve before the handler body runs, and the upload isn't read until the handler calls `await photo.read()` — so strangers can't make the server consume their bytes at all
   - [ ] Because multer needs req.user
   - [ ] Because permission checks are faster after uploads
   - [ ] It doesn't matter which comes first

   <details><summary>Answer</summary>

   Check who they are, then read their bytes. Otherwise anyone, logged in or not, can make the server spool and hold megabytes per request before being told no.

   </details>

5. <!-- q: mcq id="38a2b442" -->
   Why save each photo as `<random uuid>.jpg` instead of the name the client sent?

   - [x] The client's name could overwrite files, clash, or carry a dangerous extension
   - [ ] Random names are shorter
   - [ ] Browsers can't show files with spaces
   - [ ] So the photo can't be found

   <details><summary>Answer</summary>

   The client's name could overwrite another file (`../something.py`), clash with another dish's photo, or carry an extension that runs. Our own name, with an extension from the sniffed type, avoids all three.

   </details>

## Practice
<!-- bite: 36697dd6-efd7-4478-bfc0-c38fbed3c6e3 -->

1. Move the limits that are currently constants — the 20 KB body wall, the 2 MB photo cap, the rate-limit numbers from Security 1 — into `.env`, read at startup in the lifespan and handed to the factories.
2. Run `uvx pip-audit`. Read what it reports, and update anything it can fix without breaking changes.
3. Upload a real JPEG photo of a dish, then fetch it back from `/photos/`. Then upload the renamed HTML file and a 3 MB file.

**Done when** the settings come from `.env`; a renamed HTML file is refused as `unsupported-image`; a 3 MB photo gets 413; the real photo serves with content type `image/jpeg` and the `nosniff` header; and the audit reports nothing it can fix safely.

## Before moving on
<!-- bite: 896f81a1-289a-4a12-bdcb-d6f6dd13504e -->

Mama Put API can now stand on a busy road: headers that keep browsers safe, CORS for its own websites only, rate limits that make guessing hopeless, uploads it actually checks, and limits on everything it honestly controls.

But there's one attack that isn't an attack at all. Ada's phone goes into a tunnel just as she taps "Place order". The request reaches us, we create the order, but the answer never reaches her phone. Her app does what good apps do: it tries again. Now Ada has two orders, and in Payments and Webhooks 1, she'll have paid twice. No firewall stops this. The fix is making "place order" safe to repeat.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/032-idempotency-1|Idempotency 1: Keys and the Store]]. Which requests are already safe to repeat, the `Idempotency-Key` header, and the store that remembers each key.

## Related
<!-- bite: 2f125aa5-9972-49b6-80c3-55e2db502370 -->

- [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Previous: Security 1]]
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]] · [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]] — the ideas in any framework
- [[cybersecurity/index|Cybersecurity]] — the attacks in more depth

## About this lesson
<!-- bite: 62233e6b-8347-48f4-9e03-29f08b4a45cc -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2]] in FastAPI/Starlette idiom, and not run. Differences pinned: the body wall is a `Content-Length` middleware (chunked bodies are the proxy's problem, stated in-lesson); there is no uvicorn request/header timeout knob to set — slow-client defence is assigned to the proxy deliberately, unlike Express's `server.requestTimeout`; uploads use Starlette's spooled `UploadFile` with hand-written magic-byte sniffing for the three accepted types (no `file-type` equivalent needed); permission runs as a solved dependency parameter before any byte is read. The photo route adds one operation per mount, taking the OpenAPI contract pin from 60 to 63 (stated in the tree; regenerate and re-pin in-lesson). Migration added: `009_dish_photos.sql`. Live-check risks: multipart spooling behaviour and the permission-before-read claim, `StaticFiles` directory creation at import time, `response_model_exclude_none`/presenter `photo_url` wiring across mounts, and the chunked-body bypass behaving as described.
- **Level:** Intermediate → Advanced. Lesson 31, part 2 of 2 on security, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers body-size limits, where timeouts honestly live in a uvicorn deployment, safe photo uploads (permission before bytes, size limits, magic bytes, random names), and the everyday basics: HTTPS, secret-free logs, patched dependencies and least privilege.
