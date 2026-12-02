---
id: c0a58349-1eee-4284-9b14-da27927c3416
---

# File Uploads 1: What the File Really Is

**A file upload is where an outsider's bytes meet your storage, your bill and your image library; before keeping a file, check what its bytes say it is (not its name or the type the client claims), how big it is and how big it will be once opened, and store it under a name you chose.**

## What makes uploads dangerous
<!-- bite: d50b2d17-9495-4c30-930c-b6faaded0c42 -->

Mama Put lets customers add a profile photo. It sounds like the simplest feature in the app: take the file, save it, show it. The naive version is wrong in several separate ways at once.

A file's name is text the client chose. So is the `Content-Type` it sends with it. Neither tells you what's inside. Inside could be a script your server might run, a web page that runs in your customers' browsers, a file so large it fills your disk, or a tiny picture that needs 10 GB of memory to open. Each needs its own check.

## Before you start
<!-- bite: ce5a9e8a-097a-486f-9cdd-835add150de5 -->

You should have finished [[backend/08-cross-cutting/06-security-headers-and-cors-2/index|Security Headers and CORS 2]] and [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs 1]]: a file is input too, and gets parsed like any other.

After this lesson you will be able to:

1. Tell a file's type from its bytes, and say why its name and declared type prove nothing.
2. Limit both the file's size and the size of the picture inside it.
3. Store a file under a name you generate, never one built from the client's name.
4. Say what re-encoding a photo removes, and why it's worth doing.

## Where we stopped
<!-- bite: 8c5280a7-5ab3-470d-922f-9cc6c51f5bad -->

`api/` has parsing, config, errors and the browser's protections. Today `api/uploads.ts` decides whether a profile photo may be kept, and what it's called.

## Think of it like this
<!-- bite: a1443921-ca9f-4cdd-a8ad-6a6c123a6a7e -->

A customer hands Mama Put's cashier a sealed envelope labelled "PHOTO". A careless cashier pins it to the wall unopened. One envelope turns out to hold a note saying "the cashier must give this person the till". Another holds a folded map that, unfolded, covers the whole restaurant.

The careful cashier opens each envelope and looks: is this a photo? How big is it folded? How big will it be unfolded? If it's fine, she writes her own label on it ("customer 7, photo 3") and files it, ignoring what the customer wrote on the envelope.

**Where the picture stops working.** The cashier can unfold the map a little to see. Code that "just opens" an image to check it has already unfolded the whole map, so the size check has to come from the label inside, before opening.

## Terms used in this lesson
<!-- bite: 1f4de156-4f77-4dbb-9732-5259f971bfbb -->

1. **Magic number, or file signature**: This is the first few bytes of a file, which every format sets: a PNG always starts `89 50 4E 47`, a JPEG `FF D8 FF`.
2. **Allowlist**: This is the list of types you accept. Everything else is refused, including types you haven't heard of.
3. **Decompression bomb**: This is a small file that expands to something enormous when opened, such as a 64-byte image claiming 50,000 × 50,000 pixels.
4. **Path traversal**: This is using `../` in a name to reach outside the folder it was meant for.
5. **Re-encoding**: This is opening an image and saving a fresh copy, which keeps the pixels and drops everything else in the file.

## Why the obvious checks don't work
<!-- bite: 6e6e0d09-1205-4bf3-9424-cb54b56f266b -->

1. **The extension means nothing.** `photo.jpg` can hold PHP code; `menu.png` can hold an SVG with a script in it. The name is client text.
2. **The `Content-Type` header means nothing.** Also client text.
3. **The bytes do mean something.** Check the file's signature, and accept only types on an allowlist. A denylist ("not `.php`, not `.exe`") always misses one.
4. **Bytes on disk aren't the whole size.** A compressed image says how big it is in its header. Read that, and refuse anything too large, before any library decodes the pixels.

![The first bytes of three files: a PNG starts 89 50 4E 47 0D 0A 1A 0A, a JPEG starts FF D8 FF, and a "photo.jpg" that's really PHP starts 3C 3F 70 68 70, the text "<?php"](../../images/bx-magic.svg)

## Step 1: uploads.ts
<!-- bite: 71f390c8-a22b-4bff-bb28-201394f5b6fa -->

Create `api/uploads.ts`:

```ts
import { randomUUID } from "node:crypto";

export type Kind = "jpeg" | "png";
export const LIMITS = { maxBytes: 2 * 1024 * 1024, maxPixels: 25_000_000 };   // 2 MB; 25 megapixels
export type Upload = { name: string; declaredType: string; bytes: Uint8Array };
export type Checked = { ok: true; kind: Kind; width: number; height: number; key: string } | { ok: false; errors: string[] };

// What the bytes say the file is, from its first few bytes, the file's signature ("magic number").
export function sniff(b: Uint8Array): Kind | null {
  const startsWith = (...xs: number[]) => xs.every((x, i) => b[i] === x);
  if (startsWith(0xff, 0xd8, 0xff)) return "jpeg";
  if (startsWith(0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a)) return "png";
  return null;
}

// Width and height, read from the file's header before anything decodes its pixels.
export function dimensions(b: Uint8Array, kind: Kind): { width: number; height: number } | null {
  const v = new DataView(b.buffer, b.byteOffset, b.byteLength);
  if (kind === "png") return b.length >= 24 ? { width: v.getUint32(16), height: v.getUint32(20) } : null;
  for (let i = 2; i + 9 < b.length; i += 2 + v.getUint16(i + 2)) {       // JPEG: walk the segments to the frame header
    if (b[i] !== 0xff) return null;
    if (b[i + 1] >= 0xc0 && b[i + 1] <= 0xc2) return { height: v.getUint16(i + 5), width: v.getUint16(i + 7) };
  }
  return null;
}

// Everything a profile photo must pass before it's stored. The client's file name and type decide nothing,
// and aren't repeated in the errors either, since they're text an attacker chose.
export function checkPhoto(u: Upload, customer: number): Checked {
  const errors: string[] = [];
  if (u.bytes.length > LIMITS.maxBytes) errors.push(`the file is ${(u.bytes.length / 1048576).toFixed(1)} MB; the limit is 2 MB`);
  const kind = sniff(u.bytes);
  if (!kind) return { ok: false, errors: [...errors, "the file isn't a JPEG or PNG image, whatever its name or type says"] };
  const size = dimensions(u.bytes, kind);
  if (!size) errors.push("the image's size can't be read");
  else if (size.width * size.height > LIMITS.maxPixels)
    errors.push(`the image is ${size.width.toLocaleString("en")}×${size.height.toLocaleString("en")}, ${Math.round(size.width * size.height / 1e6).toLocaleString("en")} megapixels; the limit is 25`);
  if (errors.length || !size) return { ok: false, errors };
  // Our own name for it: never a path built from the client's file name.
  const key = `uploads/customers/${customer}/${randomUUID()}.${kind === "jpeg" ? "jpg" : "png"}`;
  return { ok: true, kind, ...size, key };
}
```

1. **`sniff`** reads the signature and knows only the two types Mama Put accepts.
2. **`dimensions`** reads width and height from the header: fixed places in a PNG, a short walk to the frame header in a JPEG.
3. **`checkPhoto`** checks size, type and pixel count, collects the errors, and never repeats the client's file name back.
4. **The key** is made by the server: customer id, a random id, and the extension of the type the bytes proved.

**Done when** `api/uploads.ts` exists.

## Step 2: a real photo with a hostile name
<!-- bite: 812505ff-6f73-4b08-b8f7-444137d6a684 -->

Check a 1,200 × 900 PNG uploaded as `../../etc/cron.d/evil.png`, and an 800 × 600 JPEG.

<details><summary>What you should see</summary>

Both are accepted, with their real sizes. The PNG is stored as `uploads/customers/7/` followed by a random id and `.png`. The name `../../etc/cron.d/evil.png` was never used: built into a path, it would have written into the folder of scheduled jobs. Keep the original name only as data, to show back, escaped, like any other text.

</details>

**Done when** the key had no trace of the client's name.

## Step 3: four bad files
<!-- bite: bf90813a-cef1-4d16-9782-3dd87942f476 -->

Run four files past the obvious check (an image extension and an `image/` type) and past `checkPhoto`: PHP named `photo.jpg`; an SVG with a script named `menu.png`; a 3 MB JPEG; and a 64-byte PNG claiming 50,000 × 50,000 pixels.

<details><summary>What you should see</summary>

| File | Obvious check | `checkPhoto` |
|---|---|---|
| PHP named `photo.jpg` | accepts | refused: not a JPEG or PNG |
| SVG named `menu.png` | accepts | refused: not a JPEG or PNG |
| 3 MB JPEG | accepts | refused: 3.0 MB, the limit is 2 MB |
| 64-byte PNG, 50,000 × 50,000 | accepts | refused: 2,500 megapixels, the limit is 25 |

The obvious check let all four in; `checkPhoto` refused all four. SVG is left out on purpose: it's a picture format that can carry scripts, so accepting it needs its own care (Part 2).

</details>

**Done when** `checkPhoto` refused all four.

## Step 4: the bomb
<!-- bite: e59c3ac8-0de4-40e9-86db-b4e6448f4bfc -->

Work out how much memory the 64-byte PNG needs once opened.

<details><summary>What you should see</summary>

$50{,}000 \times 50{,}000 = 2.5$ billion pixels, at 4 bytes each (red, green, blue, transparency): 10 GB. The server falls over, and with it every request it was serving. Checking only the upload's size (64 bytes, tiny) doesn't help. That's why `checkPhoto` reads the size from the header and refuses before anything decodes, and why the image library should be given a pixel limit too, in case something else opens the file.

</details>

![A decompression bomb: the file is 64 bytes; opened, the picture inside needs 10,000,000,000 bytes of memory](../../images/bx-bomb.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py file-uploads-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** you can say why a 64-byte file needs 10 GB.

## Re-encode what you keep
<!-- bite: 5c454940-7037-4b2b-a828-bf752152ca15 -->

Once a photo passes, open it (with the pixel limit set) and save a fresh JPEG or PNG at a sensible size. That one step:

1. **Drops anything hidden in the file**, such as a script appended after the image data, or a file that's valid as two formats at once.
2. **Removes the metadata**, including EXIF location: a photo taken at home carries the GPS position of the customer's house.
3. **Makes every stored photo the same format and size**, which makes them cheaper to store and to show.

Node has no image library built in; `sharp` is the usual one. Do it in a background job rather than during the request ([[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]]).

## Storing them
<!-- bite: d3a9c3b6-d6ac-4b39-818d-4377eeb1ebd6 -->

1. **Never write to a path built from the client's name**: `../` leaves the folder, and names like `CON` break on Windows.
2. **Never store uploads where the web server runs files.** The classic takeover is uploading `shell.php` into a folder the server executes. Object storage, which never runs anything, avoids this entirely.
3. **Keep the original name as data**, in the database, and escape it whenever it's shown.

## Your turn
<!-- bite: 56386d32-5def-475a-b367-b888a09a2392 -->

On your own, without the lab: Mama Put adds receipts that staff upload as PDFs. Extend the checks: what's a PDF's signature, what size limit makes sense, and what does a PDF risk that a photo doesn't?

<details><summary>What you should see</summary>

A PDF starts with `%PDF-` (bytes `25 50 44 46 2D`), so add `"pdf"` to the allowlist for this endpoint only, not for profile photos: each upload endpoint has its own list. A limit of 5–10 MB covers scanned receipts. PDFs can contain JavaScript, links, embedded files and forms, and PDF readers have had many security bugs, so: never open them on the server except with a sandboxed, patched tool; serve them for download (`Content-Disposition: attachment`) from a separate domain; scan them for malware if staff open each other's files; and, if you only need the picture, convert each page to an image.

</details>

**Done when** your PDF check uses the signature and its own size limit.

## Check your understanding
<!-- bite: 4513b050-f0fd-49d0-8ddb-37c662e29689 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8e725b66" -->
   A file is uploaded as `selfie.jpg` with `Content-Type: image/jpeg`. What tells you it's really a JPEG?

   - [ ] the `.jpg` extension
   - [ ] the `Content-Type` header
   - [x] its first bytes are `FF D8 FF`
   - [ ] its size is under 2 MB

   <details><summary>Answer</summary>

   The name and the header are both text the client chose. The signature is part of the file itself.

   </details>

2. <!-- q: exact id="f4ca9956" answer="400" -->
   An upload is a PNG claiming 10,000 × 10,000 pixels, at 4 bytes a pixel. How many megabytes (millions of bytes) does it need once opened?

   <details><summary>Answer</summary>

   $10{,}000 \times 10{,}000 \times 4 = 400{,}000{,}000$ bytes, 400 MB, whatever the file's size on disk.

   </details>

3. <!-- q: mcq id="9e1d3330" -->
   Why is the stored file named `uploads/customers/7/<random id>.png` rather than after the customer's file name?

   - [ ] random names compress better
   - [x] a client's name can contain `../` and reach other folders, or collide with another customer's file
   - [ ] file names can't contain spaces
   - [ ] the customer might rename the file later

   <details><summary>Answer</summary>

   The server's own name can't escape its folder, can't clash, and says nothing the client chose.

   </details>

4. <!-- q: mcq id="e9aa5e38" -->
   What does re-encoding an accepted photo remove?

   - [ ] the need for a size check
   - [x] hidden extra content and metadata such as the GPS location
   - [ ] the photo's colours
   - [ ] the need to store it

   <details><summary>Answer</summary>

   Only the pixels survive. Re-encode after the checks, not instead of them: opening a bomb to re-encode it is the very thing to avoid.

   </details>

5. <!-- q: open id="7a9efb1a" -->
   A developer checks uploads with `if (file.name.endsWith(".jpg") || file.name.endsWith(".png")) save(file.name, bytes)`. List three separate problems and the fix for each.

   <details><summary>Answer</summary>

   The extension proves nothing, so PHP, HTML or SVG gets in under an image name; fix by checking the signature against an allowlist. The name is used as the path, so `../../` writes anywhere and two customers' `photo.jpg` overwrite each other; fix with a server-made key. Nothing limits size, so a 5 GB file or a decompression bomb gets through; fix by limiting the upload's bytes and the header's width × height before decoding. Also: re-encode the image, and store it somewhere that never executes files.

   </details>

## Before moving on
<!-- bite: 103bb0bc-2a87-4fd5-8872-609b27cd34fb -->

`checkPhoto` decides whether to keep a file, but every byte still passes through Mama Put's API to get checked. [[backend/08-cross-cutting/08-file-uploads-2/index|File Uploads 2]] sends the bytes straight to storage with a signed URL, checks them afterwards, and serves them back safely.

## Related
<!-- bite: a3f979ab-0ea4-4165-8145-841afb5020d3 -->

- [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]]: an HTML "photo" and a 20 MB upload thrown at an API.
- [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|Input validation and output encoding]]: the security view.
- [[devops/08-cloud/03-object-storage-and-direct-uploads|Object storage and direct uploads]]: where uploaded files live.

## About this lesson
<!-- bite: 3169f940-89d5-4174-9972-d88b3a74cd85 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 08, part 1 of 2 on file uploads.
- **Checked (once run):** the lab builds file headers byte by byte and asserts: a 1,200 × 900 PNG named `../../etc/cron.d/evil.png` is accepted as `uploads/customers/7/<uuid>.png`, and an 800 × 600 JPEG's size is read; PHP named `photo.jpg`, an SVG named `menu.png`, a 3 MB JPEG and a 64-byte PNG claiming 50,000 × 50,000 all pass the obvious check and are all refused by `checkPhoto`; the bomb would need 10,000,000,000 bytes. Re-encoding isn't in the lab (it needs an image library).
- **History:** rewritten to the course standard on 2026-12-01 from the first half of the August 2026 note "File Uploads".
