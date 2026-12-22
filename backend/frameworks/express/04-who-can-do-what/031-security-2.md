---
id: 79b97ccf-43d6-419e-97fb-f8322ba74e6c
---

# Security 2: Limits, Uploads and the Boring Things

**A limit is a promise about what the server will put up with: how big a body may be, how long a request may take to arrive, how large a file may be.**

## Before you start
<!-- bite: aa97d3c4-6da5-4cc4-b45d-046d042187e6 -->

You should have helmet, CORS and the rate limits from [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1]].

After this lesson you will be able to:

1. Set limits and timeouts so slow or huge requests can't tie the server up.
2. Accept a photo upload safely: permission first, size limits, real type checks, safe names.
3. Name the everyday habits (HTTPS, secret-free logs, patched dependencies) that stop most attacks.

## What a limit is
<!-- bite: a7fa0b23-1de0-4554-862f-3915291d6024 -->

Headers, CORS and rate limits are in place. But one huge request, or one that dribbles in a byte a minute, can still tie the server up, and Mama wants photos uploaded by strangers. So how big may a request be, and how do you accept a file you can't trust? Every limit you don't choose is one an attacker chooses for you.

This is part 2 of 2. We set the limits, accept dish photos safely, and finish with the boring things that matter most.

## Where we stopped
<!-- bite: 321af6f3-0fb9-4939-9f53-36a89fe2ab82 -->

Part 1 stopped password guessing and other websites. Two attacks from the start of the lesson are left: requests that are huge or painfully slow, and "photos" that are really something else.

## Terms used in this lesson
<!-- bite: c69f5bb0-7f21-4971-b552-aebc50802a19 -->

1. **Magic bytes**: These are the first few bytes of a file, which say what kind of file it really is. A JPEG always starts with `FF D8 FF`, whatever its name says.

## Step 1: size limits and timeouts
<!-- bite: 4ec68c48-c304-4184-8a2b-05fc73de3369 -->

Every limit is a promise about what the server will put up with. Write them down on purpose instead of accepting defaults.

**Body size.** `express.json()` accepts 100 KB by default. A dish or an order is a few hundred bytes:

```ts
app.use(express.json({ limit: "20kb" }));
```

A bigger body gets the 413 problem from [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]], before any of our code runs.

**Time.** A slow client can open a connection and send one byte a minute, holding it open forever. Enough of those and the server runs out of connections. In `server.ts`:

```ts
const server = createApp(deps).listen(3000);
server.requestTimeout = 30_000;   // the whole request must arrive within 30 s
server.headersTimeout = 10_000;   // the headers within 10 s
```

A proxy in front usually has its own timeouts too. Ours are the backstop.

## Step 2: dish photos, uploaded safely
<!-- bite: c595fd71-2790-4d76-adc4-52756b54d3b4 -->

Mama wants a photo for each dish: `POST /v2/menu/:id/photo`, a normal form upload with one file called `photo`.

Uploads are where many apps get hurt. Every part of an upload is chosen by the person sending it: the file's name, the type it *claims* to be, its size, and what's actually inside. We trust none of it.

```ts
// src/menu/menu.photos.ts
import multer from "multer";
import { fileTypeFromBuffer } from "file-type";
import { randomUUID } from "node:crypto";
import { writeFile } from "node:fs/promises";
import { AppError } from "../shared/errors.ts";

export const photoUpload = multer({
  storage: multer.memoryStorage(),
  limits: { fileSize: 2 * 1024 * 1024, files: 1, fields: 0 },
}).single("photo");

const ALLOWED = { "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp" } as const;

export async function savePhoto(buffer: Buffer, folder: URL): Promise<string> {
  const type = await fileTypeFromBuffer(buffer);
  if (!type || !(type.mime in ALLOWED)) {
    throw new AppError("invalid", "unsupported-image", "The photo must be a JPEG, PNG or WebP image.");
  }
  const name = `${randomUUID()}.${ALLOWED[type.mime as keyof typeof ALLOWED]}`;
  await writeFile(new URL(name, folder), buffer);
  return name;
}
```

The route:

```ts
router.post("/:id/photo", requirePermission("menu:write"), photoUpload, async (req, res) => {
  const { id } = validate(DishIdSchema, req.params, "params");
  if (!req.file) throw new AppError("invalid", "photo-required", "Send the image in a field called 'photo'.");
  const fileName = await savePhoto(req.file.buffer, photosFolder);
  const dish = await menuService.setPhoto(req.user!, id, fileName);
  res.json({ data: version.presentDish(dish, req.user) });
});
```

(`photosFolder` is `new URL("../../uploads/photos/", import.meta.url)`, built in `server.ts` and passed to the router through `deps` like everything else. `menuService.setPhoto` stores the file name in a new `photo` column on `dishes`, from migration 011.)

Each line stops a real attack:

1. **`requirePermission` comes before `photoUpload`.** Otherwise anyone could make the server read 2 MB before being told no. Check who they are first, then accept their bytes.
2. **`fileSize: 2 MB`, `files: 1`, `fields: 0`**: no 2 GB "photos", no 500 files at once.
3. **`fileTypeFromBuffer` reads the magic bytes.** The client says `Content-Type: image/jpeg` and names it `jollof.jpg`. Both are just claims. An HTML page renamed to `.jpg` starts with `<html>`, not `FF D8 FF`, and is refused.
4. **We make the file name** with `randomUUID()`. A client-chosen name like `../../server.ts` could write *outside* the photos folder and overwrite our code. A random name can't, and nobody can guess other photos' names either.
5. **The extension comes from the real type**, not from what was uploaded.

Too-big files raise a multer error. Teach the error handler about it, next to the body-parser door from Errors and Structured Responses 2:

```ts
import multer from "multer";

if (err instanceof multer.MulterError) {
  const tooBig = err.code === "LIMIT_FILE_SIZE";
  sendProblem(res, tooBig ? 413 : 400, tooBig ? "file-too-large" : "bad-upload",
    tooBig ? "File too large" : "Bad upload",
    tooBig ? "Photos can be at most 2 MB." : "The upload was not in the expected shape.");
  return;
}
```

Serve the photos as plain files from their own folder: `app.use("/photos", express.static("uploads/photos"))`. Because of `nosniff`, a browser treats each one as exactly the image type the server says.

Two steps further, for later. Real systems **re-encode** every uploaded image (with a library like `sharp`), which throws away anything hidden inside it and strips the location data phones put in photos. And they store files in **object storage** (Amazon S3, Cloudflare R2, Google Cloud Storage), not on the server's own disk, so every copy of the app sees every photo. When we put the app in containers in [[backend/frameworks/express/08-production/087-production-config-and-docker-3|Production Config and Docker 3]], the local disk stops being a safe place for anything that must last.

## Seeing a photo checked
<!-- bite: 1dbae075-0950-4165-9fc7-5c5191a504a8 -->

The four checks a photo passes through, in order, and where each failure goes.

![A dish photo checked at every step: requirePermission before reading any bytes, multer limits of 2 MB, one file and no fields (a 3 MB photo gets 413), file-type reading the magic bytes for JPEG, PNG or WebP (an HTML file renamed .jpg gets 400 unsupported-image), then a random file name of our own](../../../images/ex-upload.svg)

## Step 3: the boring things that matter
<!-- bite: b55e579e-9313-44a2-ba6f-c487820b9c9a -->

1. **HTTPS everywhere.** Tokens and passwords travel in every request. In production, the proxy handles HTTPS, and HSTS (from helmet) keeps browsers on it.
2. **Never log secrets.** No `Authorization` headers, no passwords, no refresh tokens in logs. When we add a real logger in Observability 1, we'll tell it to hide those fields.
3. **Keep dependencies patched.** `npm audit` lists packages with known holes. Most attacks on small companies use bugs that already have fixes. In CI and Deployment 3, a bot opens a pull request when an update is available.
4. **Commit the lockfile.** `package-lock.json` makes sure production installs exactly what you tested, not "whatever's newest today".
5. **Give each part the least power it needs.** The app's database user should not be allowed to drop tables. (Production Config and Docker 2 does this with a separate migration user.)

## The TypeScript in this lesson
<!-- bite: 17f21d73-2a16-408d-942f-7c682881d641 -->

1. **`server.requestTimeout = 30_000`**: `listen()` returns Node's `http.Server`, and you set its options as fields.
2. **`multer({...}).single("photo")`**: Builds one middleware that reads exactly one file from the form field called `photo` and puts it on `req.file`. multer adds `file` to Express's `Request` type for you, through the same declaration merging you used for `req.user`.
3. **`2 * 1024 * 1024`**: Two megabytes in bytes (a kilobyte is 1024 bytes in this kind of limit).
4. **`type.mime in ALLOWED`**: `in` checks whether the object has that key. It's how we ask "is this one of the allowed types?".
5. **`ALLOWED[type.mime as keyof typeof ALLOWED]`**: `keyof typeof ALLOWED` is `"image/jpeg" | "image/png" | "image/webp"`. We've just checked `type.mime` is one of them, so we tell TypeScript, and get the right extension.
6. **`err instanceof multer.MulterError`**: multer's errors are their own class, so the error handler can recognise them, exactly like `AppError`.

## Your project so far
<!-- bite: 96598b12-7426-42ef-88c2-5a763545088b -->

```text
mama-put-api/
├── .env · .env.example · .gitignore · tsconfig.json
├── package.json                  ← helmet, cors, express-rate-limit, multer, file-type
├── migrations/
│   ├── 001 … 010
│   └── 011_dish_photos.sql       ← NEW: dishes.photo text (the file name)
├── uploads/
│   └── photos/                   ← NEW: uploaded photos (git-ignored; object storage later)
├── openapi/      v1.json · v2.json (429, 413 and the photo upload documented)
└── src/
    ├── server.ts                 ← requestTimeout and headersTimeout
    ├── app.ts                    ← trust proxy, helmet, cors, generalLimit, json 20kb, /photos
    ├── api.ts · types/express.d.ts
    ├── auth/                     ← auth.routes.ts uses loginLimit on /login
    ├── admin/ · docs/ · db/ · orders/
    ├── menu/
    │   ├── menu.photos.ts        ← NEW: photoUpload, savePhoto (magic bytes, random names)
    │   └── menu.routes.ts        ← POST /:id/photo
    └── shared/
        ├── rate-limits.ts        ← NEW: generalLimit, loginLimit, the 429 problem
        └── error-handler.ts      ← now also handles multer errors (413 / 400)
```

## Common mistakes
<!-- bite: bbfae43d-2a93-43f8-aaf4-3ca0aded0e77 -->

1. **Trusting an upload's name, size or claimed type.** Check the magic bytes, set limits, and make your own name.
2. **Accepting an upload before checking permission.** Check who they are, then read their bytes.
3. **Saving uploads where the app serves code, or with the client's file name.** That's how files get overwritten or run.
4. **Logging tokens or passwords.** Logs get shared, copied and leaked far more casually than databases.
5. **No limits at all, "because the defaults are fine".** Choose every limit on purpose.

## Check your understanding
<!-- bite: 148f9120-3f39-4de4-8ecf-f7c7e92fc806 -->

Try each one before you open the answer.

1. <!-- q: open id="17f12128" -->
   Someone uploads `photo.jpg` with `Content-Type: image/jpeg`, but the file is an HTML page. Which check stops it, and what would have happened without `nosniff`?

   <details><summary>Answer</summary>

   `fileTypeFromBuffer` finds no image signature in the first bytes, so `savePhoto` refuses it with `unsupported-image`. Without that check *and* without `nosniff`, a browser opening the "photo" might sniff it as HTML and run any script inside it, on our domain.

   </details>

2. <!-- q: exact id="45889fed" answer="2097152" accept="2,097,152" -->
   The photo limit is `fileSize: 2 * 1024 * 1024`. How many bytes is that?

   <details><summary>Answer</summary>

   2 × 1024 × 1024 = 2,097,152 bytes.

   </details>

3. <!-- q: exact id="62787412" answer="413" -->
   Mama uploads a 3 MB photo. What status does she get?

   <details><summary>Answer</summary>

   413: multer stops at the 2 MB limit and the error handler turns its error into `body-too-large`.

   </details>

4. <!-- q: mcq id="fd486684" -->
   Why does the photo route check `requirePermission` before multer reads the file?

   - [x] So strangers can't make the server read their bytes at all
   - [ ] Because multer needs req.user
   - [ ] Because permission checks are faster after uploads
   - [ ] It doesn't matter which comes first

   <details><summary>Answer</summary>

   Check who they are, then read their bytes. Otherwise anyone, logged in or not, can make the server read and hold 2 MB per request.

   </details>

5. <!-- q: mcq id="38c0c5a2" -->
   Why save each photo as `<random uuid>.jpg` instead of the name the client sent?

   - [x] The client's name could overwrite files, clash, or carry a dangerous extension
   - [ ] Random names are shorter
   - [ ] Browsers can't show files with spaces
   - [ ] So the photo can't be found

   <details><summary>Answer</summary>

   The client's name could overwrite another file (`../app.ts`), clash with another dish's photo, or carry an extension that runs. Our own name, with an extension from the real type, avoids all three.

   </details>

## Practice
<!-- bite: 3ce2e466-76e1-44d1-87a7-c54ca3aa9297 -->

1. Move `ALLOWED_ORIGINS`, the rate limit numbers and the upload size into `.env`, read in `server.ts` and passed in through `createApp`.
2. Run `npm audit`. Read what it reports, and update anything it can fix without breaking changes.

**Done when** the settings come from `.env`; a renamed HTML file is refused as `unsupported-image`; a 3 MB photo gets 413; and `npm audit` reports nothing it can fix safely.

## Before moving on
<!-- bite: 27109b3c-2f4f-4fed-b14c-bb608b6ee191 -->

Mama Put API can now stand on a busy road: headers that keep browsers safe, CORS for its own websites only, rate limits that make guessing hopeless, uploads it actually checks, and limits on everything.

But there's one attack that isn't an attack at all. Ada's phone goes into a tunnel just as she taps "Place order". The request reaches us, we create the order, but the answer never reaches her phone. Her app does what good apps do: it tries again. Now Ada has two orders, and in Payments and Webhooks 1, she'll have paid twice. No firewall stops this. The fix is making "place order" safe to repeat.

**Next:** [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency 1]]. Which requests are already safe to repeat, the `Idempotency-Key` header, and the store that remembers each key.

## Related
<!-- bite: c16c2234-77d3-4c2f-92f4-f3e894110a21 -->

- [[backend/frameworks/express/04-who-can-do-what/030-security-1|Previous: Security 1]]
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]] · [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]] — the ideas in any framework
- [[cybersecurity/index|Cybersecurity]] — the attacks in more depth

## About this lesson
<!-- bite: 91f67c23-49ff-4e6b-ac0b-4a9c34f9b05b -->

**Level:** Intermediate → Advanced. Lesson 31, part 2 of 2 on security, in [[backend/frameworks/express/index|Express]]. Covers body size limits, request and header timeouts, safe photo uploads with multer (limits, magic bytes with file-type, random names, permission before bytes), multer errors, and the everyday basics: HTTPS, secret-free logs, patched dependencies and least privilege. Split from the single "Security" lesson on 2026-12-09.
