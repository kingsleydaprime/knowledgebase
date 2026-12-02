---
id: 03e182b3-b924-4ffd-9e81-f526b155fa12
---

# File Uploads 2: Signed URLs, Checking After, Serving Safely

**Uploads scale and stay safe when the bytes never pass through your API: the API signs a short-lived URL that allows one upload of one size and type, the phone sends the file straight to storage, the API checks the stored file afterwards, and files are served back from a separate domain in a way that can't run anything.**

## What a signed upload URL is
<!-- bite: d82f1dca-930b-4b9e-b117-71267e5caad4 -->

In [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads 1]], every photo came through Mama Put's API to be checked. A 2 MB photo from a phone on a 2 Mbit/s connection takes about 8 seconds to arrive, and for those 8 seconds the API holds a connection and the bytes. A hundred customers updating their photos at lunch is a hundred slow requests in the API, alongside the orders.

Object storage (S3, Google Cloud Storage, Azure Blob, or a MinIO server of your own) can take the bytes directly. The API's job shrinks to two quick decisions: *may this customer upload this?* before, and *is what arrived acceptable?* after. The permission is a **signed URL**: a link that says exactly what may be uploaded, until when, with a signature only the API could have made.

## Before you start
<!-- bite: cf7c12e5-32b4-45fa-80d2-3da4cf701a1d -->

You should have finished [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads 1]]: you have `checkPhoto`, which reads a file's signature and size.

After this lesson you will be able to:

1. Describe the five steps of a direct-to-storage upload.
2. Sign an upload URL that limits the key, size, type and time, and check it on the storage side.
3. Check a stored file after the upload, since the client controlled what it sent.
4. Serve uploaded files so they can't run in your customers' browsers.

## Where we stopped
<!-- bite: bfe2fb59-4792-4dc5-9ac9-f99b873c6229 -->

`api/uploads.ts` checks a photo the API has in hand. Today `api/signed.ts` signs upload URLs, checks them the way storage does, and sets the headers for serving files back.

## Think of it like this
<!-- bite: 8badd2c3-42c3-4797-a1af-9fde7ccd948c -->

Mama Put's photo wall is in a back room. Instead of every customer queuing at the counter so the cashier can carry their photo back, the cashier hands out passes: "Customer 7 may pin one photo, up to this size, in slot 3f1c, before 12:05", stamped with the manager's seal. The customer walks to the back room; the guard there checks the seal, the size and the time, and lets them pin it.

Afterwards the cashier goes and looks at what was actually pinned, because a pass can't see what's in the customer's hand.

**Where the picture stops working.** A forged seal on paper might fool a guard. A signature made with a secret key can't be forged without the key, and changing a single character on the pass breaks it.

## Terms used in this lesson
<!-- bite: 4bb2de9f-b1e2-4b8c-835f-7bbb6640c49b -->

1. **Object storage**: This is a service that stores files ("objects") under keys, and serves them, but never runs them.
2. **Signed URL, or presigned URL**: This is a URL carrying permission for one action, with a signature made from a secret key so it can't be altered.
3. **HMAC (hash-based message authentication code)**: This is a signature made by hashing a message together with a secret key. Anyone with the key can check it; nobody without the key can make one.
4. **Content-Disposition**: This is a response header that says whether a file should be shown in the page (`inline`) or downloaded (`attachment`).
5. **Multipart upload**: This is sending a large file in separate parts that storage joins at the end, so a failed part can be resent alone.

## Don't pass the bytes through your API
<!-- bite: ad72b2e9-4017-43d8-8aaa-e3a4fb401773 -->

```text
1. phone → API:      "I want to upload a 1.5 MB JPEG as my profile photo"
2. API:              check who's asking, sign a URL: this key, at most 2 MB, image/jpeg, for 5 minutes
3. phone → storage:  PUT the bytes to the signed URL
4. phone → API:      "done"
5. API:              read the stored file's first bytes, run checkPhoto's checks, then record it, or delete it
```

The API never holds the photo. It decides before, and checks after. **Step 5 is not optional**: between steps 2 and 4, the client controlled what was sent, so the API checks the stored object itself, never the client's word.

![Time the API spends on one 2 MB upload from a phone at 2 Mbit/s: passed through the API, about 8.4 seconds holding the connection; direct to storage, two short requests](../../images/bx-direct.svg)

## Step 1: signed.ts
<!-- bite: b048f3d4-c760-4245-bc55-6aff9b8e3f4a -->

Create `api/signed.ts`:

```ts
import { createHmac, timingSafeEqual } from "node:crypto";

export type Grant = { key: string; maxBytes: number; contentType: string; expires: number };
const sign = (secret: string, query: string) => createHmac("sha256", secret).update(query).digest("base64url");

// The API's half: after checking who's asking, sign permission for exactly one upload. The phone then sends the
// bytes straight to storage; the API never holds them.
export function signUpload(secret: string, g: Grant): string {
  const query = new URLSearchParams({ key: g.key, max: String(g.maxBytes), type: g.contentType, expires: String(g.expires) }).toString();
  return `https://uploads.mamaput.example/put?${query}&sig=${sign(secret, query)}`;
}

// Storage's half: check the signature before taking a single byte, then each limit the API signed.
export function acceptUpload(secret: string, url: string, sent: { contentType: string; contentLength: number }, now: number): string {
  const u = new URL(url);
  const sig = u.searchParams.get("sig") ?? "";
  u.searchParams.delete("sig");
  const expected = sign(secret, u.searchParams.toString());
  if (sig.length !== expected.length || !timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return "refused: the signature doesn't match";
  if (now > Number(u.searchParams.get("expires"))) return "refused: the URL has expired";
  const max = Number(u.searchParams.get("max"));
  if (sent.contentLength > max) return `refused: ${sent.contentLength.toLocaleString("en")} bytes is more than the ${max.toLocaleString("en")} allowed`;
  if (sent.contentType !== u.searchParams.get("type")) return `refused: ${sent.contentType} isn't ${u.searchParams.get("type")}`;
  return `stored as ${u.searchParams.get("key")}`;
}

// Headers for handing a stored file back, from uploads.mamaput.example, never the app's own domain. Only
// checked images are shown in the page; anything else is a download, and nothing in it may run.
export function servingHeaders(kind: "jpeg" | "png" | null, originalName: string): Record<string, string> {
  const safeName = originalName.replace(/[^A-Za-z0-9._-]/g, "_").slice(0, 100);
  return {
    "Content-Type": kind ? `image/${kind}` : "application/octet-stream",
    "Content-Disposition": kind ? "inline" : `attachment; filename="${safeName}"`,
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": "default-src 'none'; sandbox",
  };
}
```

1. **`signUpload`** puts the key, the size limit, the type and the deadline in the URL, and signs all four together.
2. **`acceptUpload`** is what storage does: signature first, before reading any bytes, then the deadline, the size and the type.
3. **`servingHeaders`** is for the way back out.

Real storage services do the same thing with their own signature format; S3's is called Signature Version 4. Writing a small one yourself shows what's inside.

**Done when** `api/signed.ts` exists.

## Step 2: the upload it was made for
<!-- bite: a336f63d-d989-4134-8e69-9b0e5ae61279 -->

Sign a URL for `uploads/customers/7/3f1c9a.jpg`, up to 2 MB, `image/jpeg`, for 5 minutes. Upload a 1.5 MB JPEG 30 seconds later.

<details><summary>What you should see</summary>

The URL carries `key`, `max=2097152`, `type=image%2Fjpeg`, `expires` and `sig`, and the upload is stored as `uploads/customers/7/3f1c9a.jpg`. The URL is a password for one upload: send it only to the customer who asked, and keep it short-lived.

</details>

**Done when** the upload was stored.

## Step 3: changing the URL
<!-- bite: 5dc0fef3-ed88-463f-b04c-f75599f51f8b -->

Change the key to customer 8's folder. Then, separately, change the limit to 5 GB and send 5 GB.

<details><summary>What you should see</summary>

Both are refused: "the signature doesn't match". The signature covers every field, so changing one character of any of them breaks it, and making a new signature needs the API's secret. That's what lets the API hand the URL to a stranger's phone.

</details>

**Done when** both changed URLs were refused.

## Step 4: the URL's own limits
<!-- bite: 2b4de085-844c-4977-bdd4-c16b1a2043a0 -->

With the real URL, send 5 GB, then an HTML file, then wait 6 minutes and send a small JPEG.

<details><summary>What you should see</summary>

5 GB: refused, more than the 2,097,152 bytes allowed. HTML: refused, `text/html` isn't `image/jpeg`. 6 minutes later: refused, expired. Without the size limit in the signature, a URL issued for a 2 MB photo would take 5 GB, and you'd pay to store it. Real services check the declared size and also stop reading once the limit is passed.

The type check is only the type the phone *declared*. That's why step 5 of the flow, reading the stored bytes, still has to happen.

</details>

**Done when** all three were refused for the right reason.

## Serving files back
<!-- bite: 2fd8f8e9-530b-422e-aecc-08fa8a96471a -->

Uploaded files are content strangers made, so serve them as if they're hostile:

1. **From a separate domain**, `uploads.mamaput.example`, never the app's own. A stored HTML or SVG file opened on the app's domain could run with the app's cookies.
2. **With an explicit `Content-Type`** and `X-Content-Type-Options: nosniff`, so the browser doesn't decide a "photo" is a web page.
3. **Only checked images `inline`**; everything else as a download (`attachment`), with the name made safe.
4. **With `Content-Security-Policy: default-src 'none'; sandbox`**, so even a file that is HTML can't run a script.

SVG is a picture format that can carry scripts. Refuse it, convert it to PNG, or serve it only as a download.

## Step 5: serving headers
<!-- bite: d477dae9-9a30-4302-b367-4a8413132e15 -->

Get the serving headers for a checked JPEG named `me.jpg`, and for a file that isn't a checked image, named `"><script>alert(1)</script>.html`.

<details><summary>What you should see</summary>

The photo: `image/jpeg`, `inline`. The other: `application/octet-stream`, `attachment; filename="___script_alert_1___script_.html"`, and the sandbox policy. Every character outside letters, digits, `.`, `_` and `-` became `_`, so the name can't break out of the header or the page that shows it.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py file-uploads-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the hostile name came back harmless.

## Large files
<!-- bite: 14934587-cff5-4eaa-8aa1-6a77bb2ac72d -->

A 2 GB video can't be one request: a dropped connection at 1.9 GB means starting again. Use a **multipart upload**: the API signs a URL for each part, the phone sends the parts (several at once if it likes) and resends only the ones that fail, and storage joins them. tus is an open standard for resumable uploads; S3 and the others have their own multipart APIs.

Keep track of uploads in progress so a phone can resume, and **expire unfinished ones**: abandoned multipart uploads are billed, and don't show in the bucket's file list, which surprises people on their cloud bill.

## After the upload
<!-- bite: 0fbc67b0-a356-4f39-b07e-4985737fdb18 -->

1. **Process in the background**: re-encoding, thumbnails and virus scans go in a job, not the request ([[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]]).
2. **Scan for malware** when customers can download each other's files. ClamAV is the usual start.
3. **Decide how files get deleted, before you build.** A stored file whose database row was rolled back stays forever; a job should compare the two now and then and remove orphans. And deleting a customer means deleting their files too, which data protection law (Nigeria's NDPA, Europe's GDPR) requires.

## The checklist
<!-- bite: b15c88b7-47e7-4989-a64e-db38734a4e9f -->

1. Direct to storage with a signed URL, not through the API.
2. Check who's asking before signing; check the stored file after.
3. Types by signature, from an allowlist, not by name or declared type.
4. Size limits in the proxy, the app, and the signed URL.
5. Pixel limits before decoding; re-encode images and drop their metadata.
6. Keys made by the server; the original name kept only as data.
7. Served from a separate domain, with `nosniff`, an explicit type and a sandbox.
8. SVG handled on purpose.
9. Processing in the background; unfinished uploads expired.
10. A plan for deleting files and finding orphans.

## Your turn
<!-- bite: a44d0503-5b61-48aa-9874-424c200b7286 -->

On your own, without the lab: write step 5 of the flow, `confirmUpload(key, customer)`. It runs when the phone says "done". Say what it reads from storage, what it checks, and what it does when a check fails.

<details><summary>What you should see</summary>

It first checks the key is in the customer's own folder (`uploads/customers/7/…` for customer 7) and that the API signed it recently, so a customer can't confirm someone else's file. It reads the object's size from storage's metadata and its first few kilobytes (a ranged `GET`), enough for `sniff` and `dimensions`, without downloading the whole file. It runs `checkPhoto`'s rules on those bytes. If they pass, it records the key on the customer's row and queues the re-encode job; if not, it deletes the object and answers 422 with the reasons. If the phone never says "done", a cleanup job deletes objects in the uploads folder that no row points to after a day.

</details>

**Done when** your `confirmUpload` reads the stored bytes rather than trusting the phone.

## Check your understanding
<!-- bite: 9ce70d33-0a7f-4957-aee7-d584036110d6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0a0273ce" -->
   Why send uploads straight to storage instead of through the API?

   - [ ] storage checks file types itself
   - [x] the API doesn't spend seconds holding each slow upload, so it stays free for orders
   - [ ] it's the only way to use HTTPS
   - [ ] the client can't be trusted with the API's address

   <details><summary>Answer</summary>

   The API only signs before and checks after; storage, built for it, takes the slow part.

   </details>

2. <!-- q: mcq id="1af8d3a6" -->
   A customer edits a signed URL, changing `max=2097152` to `max=5368709120`. What happens?

   - [ ] the upload accepts 5 GB
   - [x] storage refuses it, because the signature no longer matches the URL
   - [ ] the API is asked again
   - [ ] storage uses the smaller number

   <details><summary>Answer</summary>

   The signature covers every field. Making a new one needs the API's secret key.

   </details>

3. <!-- q: mcq id="71d6313b" -->
   The signed URL allowed `image/jpeg`. Why must the API still read the stored file after the upload?

   - [x] the type in the URL is only what the phone declared; the bytes could be anything
   - [ ] the upload might have been too fast
   - [ ] storage changes the file
   - [ ] to count the customer's uploads

   <details><summary>Answer</summary>

   The signature limits what the phone may claim, not what it actually sends. Only the bytes prove the type.

   </details>

4. <!-- q: exact id="ab6da918" answer="300" -->
   A signed URL is made at 12:00:00 and should work for 5 minutes. How many seconds after it was made does it expire?

   <details><summary>Answer</summary>

   300 seconds, at 12:05:00.

   </details>

5. <!-- q: open id="23b028a0" -->
   Mama Put serves uploaded files from `https://mamaput.example/uploads/…`, the same domain as the app. Someone uploads an SVG containing a script. Explain the attack and two fixes.

   <details><summary>Answer</summary>

   When anyone opens the file's link, the browser shows the SVG as a page on `mamaput.example`, and its script runs as Mama Put: it can read the page, make requests with the visitor's cookies, change their profile or place orders. Fixes: serve uploads from a separate domain (`uploads.mamaput.example`), where a script has no access to the app's cookies; don't accept SVG, or convert it to PNG; serve anything that isn't a checked image as `attachment`, with `nosniff` and `Content-Security-Policy: default-src 'none'; sandbox`, so nothing in it runs.

   </details>

## Before moving on
<!-- bite: dd9278be-a29a-4d67-8ba3-1e4beac5d2c2 -->

That's the end of section 08: every request is parsed, every response shaped, settings checked at startup, errors sent through one place, browsers told what to block, and files checked and kept apart. Section 09, [[backend/09-caching/index|Caching]], makes the API fast.

## Related
<!-- bite: 22be5335-b917-4fa4-93a4-9f7e48435d25 -->

- [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads 1]]: the checks run in step 5.
- [[devops/08-cloud/03-object-storage-and-direct-uploads|Object storage and direct uploads]]: the cloud side.
- [[backend/13-cloud-and-infrastructure/08-a-cloud-provider/index|A Cloud Provider]]: storage buckets in a real account.

## About this lesson
<!-- bite: 228a48cf-bac1-4561-a694-d7fe7da38b87 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 08, part 2 of 2 on file uploads.
- **Checked (once run):** the lab asserts: a URL signed for customer 7's key, 2 MB, `image/jpeg` and 5 minutes stores a 1.5 MB JPEG; changing the key to customer 8 or the limit to 5 GB breaks the signature; with the real URL, 5 GB is "more than the 2,097,152 allowed", HTML isn't `image/jpeg`, and 6 minutes later it has expired; a checked JPEG is served `inline` and a hostile name becomes `___script_alert_1___script_.html` as an attachment. The 8.4-second upload time is worked out (2 MB at 2 Mbit/s) and asserted by the diagram script.
- **History:** written on 2026-12-01 from the second half of the August 2026 note "File Uploads".
