---
id: 62405d33-1750-4fae-87c2-65cfe7c82267
---

# Security 2: Limits, Uploads and the Boring Things

**A limit is a promise about what the server will put up with: how big a body may be, how long a request may take to arrive, how large a file may be.**

## Before you start
<!-- bite: 06350dd2-b036-4964-a3e8-614c1252d154 -->

You should have the security headers, CORS mapping and token buckets from [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]].

After this lesson you will be able to:

1. Set size limits and timeouts as Boot properties, so slow or huge requests can't tie the server up — and say honestly which door has no one-line equivalent here.
2. Accept a photo upload safely: permission first, size limits, real type checks by magic bytes, safe names.
3. Name the everyday habits (HTTPS, secret-free logs, patched dependencies) that stop most attacks.

## What a limit is
<!-- bite: 2433e25d-2c17-469a-91d0-4380113641b0 -->

Headers, CORS and rate limits are in place. But one huge request, or one that dribbles in a byte a minute, can still tie the server up, and Mama wants photos uploaded by strangers. So how big may a request be, and how do you accept a file you can't trust? Every limit you don't choose is one an attacker chooses for you.

This is part 2 of 2. We set the limits, accept dish photos safely, and finish with the boring things that matter most.

## Where we stopped
<!-- bite: 666a6161-7932-4d67-bea6-9cca67964a1f -->

Part 1 stopped password guessing and other websites. Two attacks from the start of the security lessons are left: requests that are huge or painfully slow, and "photos" that are really something else.

## Terms used in this lesson
<!-- bite: c22e7da2-7396-4e07-8676-e6d8ecc97113 -->

1. **Magic bytes**: These are the first few bytes of a file, which say what kind of file it really is. A JPEG always starts with `FF D8 FF`, whatever its name says.
2. **Multipart**: This is the form encoding for file uploads (`multipart/form-data`): the request is split into parts, one per form field, and a file arrives as one part. Spring hands each file part to the handler as a `MultipartFile`.

## Step 1: size limits and timeouts, as properties
<!-- bite: fdb5b39a-0198-44cf-9cee-e9aa883534ac -->

Every limit is a promise about what the server will put up with. Write them down on purpose instead of accepting defaults. In Boot these are properties, in `application.properties` beside the datasource lines — named here as settings to assert on the pinned line, which is on this batch's live-check list:

```properties
spring.servlet.multipart.max-file-size=2MB
spring.servlet.multipart.max-request-size=3MB
server.tomcat.connection-timeout=10s
```

**File size.** The upload below is capped at 2 MB (2,097,152 bytes), and the whole multipart request at 3 MB, so headroom around the one file part exists but a flood does not. A bigger upload is refused by the multipart machinery before handler code runs; if that refusal surfaces inside the dispatch (see Step 2's honesty note), one advice door answers it in the shared shape:

```java
    @ExceptionHandler(MultipartException.class)
    public ResponseEntity<Problem> multipartTooLarge(MultipartException ex) {
        return problem(413, "file-too-large", "File too large", "Photos can be at most 2 MB.");
    }
```

(with `import org.springframework.web.multipart.MultipartException;` in `ApiErrors`.) The `413` needs its kind beside it for the day a service raises it directly (Step 2 does): `ErrorKind` gains `PAYLOAD_TOO_LARGE(413)` — the second new constant this batch, each declared in the open with the lesson that first spends it.

**The honest Spring difference on JSON bodies.** Express's parser cap and Flask's `MAX_CONTENT_LENGTH` bound *every* body, JSON included. Boot has no one-line equivalent for a request body Jackson is streaming: there is no `spring.jackson` byte cap to set. Mama Put's JSON door is instead bounded field by field — the Bean Validation lengths from Input Validation 1 (names ≤80 characters, passwords ≤128, and so on through every door record) — and the multipart caps above bound the one door that carries files. A hard JSON-byte cap, if abuse ever demanded one, would be a filter of our own (Reading 034's cached-body filter shows the seam it would sit in); it is not smuggled in here as a property that does not exist.

**Time.** A slow client can open a connection and send one byte a minute, holding a Tomcat thread hostage. Enough of those and the thread pool is gone. `server.tomcat.connection-timeout` above bounds how long the connector waits for a request to arrive complete; a proxy in front usually has its own timeouts too, and ours are the backstop. (Which phases of a dribble this property actually cuts, on the pinned line, is a live-check item — the setting is printed as a setting, and the rate limits from Security 1 bound how many such connections one caller can hold meanwhile.)

## Step 2: dish photos, uploaded safely
<!-- bite: ca4e8b36-34c9-4cda-98f7-644cff38df0d -->

Mama wants a photo for each dish: `POST /menu/{dishId}/photo` — on **every** menu mount (legacy, `/v1`, `/v2`), permission-gated by `menu:write` like every other menu write. The file name lands in a new column, migration `V008` continuing this subject's Flyway sequence:

```sql
ALTER TABLE dishes ADD COLUMN photo text;
```

The `Dish` record gains the nullable column as its last component, both row mappers (PostgreSQL and in-memory) read and write it, and both view records gain the same component — `DishV2View` shown, `DishV1View` identically, each with its existing viewer-aware factory threading the value through:

```java
public record DishV2View(
        long id, String name, Money price, boolean available,
        @JsonInclude(JsonInclude.Include.NON_NULL) Integer portionsLeft,
        String photo) {
```

Uploads are where many apps get hurt. Every part of an upload is chosen by the person sending it: the file's name, the type it *claims* to be, its size, and what's actually inside. We trust none of it. The storage seam — sniff by magic bytes, name it ourselves, write it under our folder — in one small component:

```java
package com.mamaput.mamaput.menu;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class PhotoStorage {

    private static final byte[] JPEG = {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF};
    private static final byte[] PNG = {
            (byte) 0x89, 'P', 'N', 'G', '\r', '\n', 0x1A, '\n'};

    private final Path folder;

    public PhotoStorage(@Value("${mama.put.photo-folder:uploads/photos}") String folder) {
        this.folder = Path.of(folder);
    }

    public String save(byte[] data) throws IOException {
        String extension = sniffExtension(data);
        if (extension == null) {
            throw new UnsupportedImageException();
        }
        Files.createDirectories(folder);
        String name = UUID.randomUUID() + "." + extension;
        Files.write(folder.resolve(name), data);
        return name;
    }

    /** The real type, from the first bytes. WebP must show both halves of its signature. */
    static String sniffExtension(byte[] data) {
        if (startsWith(data, JPEG)) {
            return "jpg";
        }
        if (startsWith(data, PNG)) {
            return "png";
        }
        if (data.length >= 12 && data[0] == 'R' && data[1] == 'I' && data[2] == 'F'
                && data[3] == 'F' && data[8] == 'W' && data[9] == 'E' && data[10] == 'B'
                && data[11] == 'P') {
            return "webp";
        }
        return null;
    }

    private static boolean startsWith(byte[] data, byte[] prefix) {
        if (data.length < prefix.length) {
            return false;
        }
        for (int i = 0; i < prefix.length; i++) {
            if (data[i] != prefix[i]) {
                return false;
            }
        }
        return true;
    }
}
```

with its refusal in the established shape (`menu/UnsupportedImageException.java`: kind `INVALID`, code `unsupported-image`, "The photo must be a JPEG, PNG or WebP image.").

`MenuService.setPhoto` does the policy-and-size half and stores the name through a new `MenuRepository.setPhoto(dishId, fileName)` (one guarded `UPDATE ... RETURNING` in PostgreSQL, the record replaced in the in-memory twin):

```java
    public Dish setPhoto(AuthUser actor, long dishId, byte[] data) throws IOException {
        if (!policy.can(actor, Action.MENU_WRITE)) {
            throw new NotAllowedException();
        }
        if (data.length > 2_000_000) {
            throw new FileTooLargeException();
        }
        String fileName = photoStorage.save(data);
        return menuRepository.setPhoto(dishId, fileName)
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }
```

(`FileTooLargeException` is kind `PAYLOAD_TOO_LARGE` — this lesson's new `ErrorKind` constant — code `file-too-large`, "Photos can be at most 2 MB." The 2,000,000 is `2 * 1024 * 1024`'s decimal cousin, kept under the multipart cap whichever trips first; both doors answer the same problem.)

And one representative handler — `MenuV2Controller` shown; the legacy and v1 controllers gain the identical handler under their mounts, with their own view factories:

```java
    @PostMapping(value = "/{dishId}/photo", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<DishV2View> uploadPhoto(AuthUser currentUser,
                                            @PathVariable long dishId,
                                            @RequestParam("photo") MultipartFile photo)
            throws IOException {
        if (photo == null || photo.isEmpty()) {
            throw new PhotoRequiredException();
        }
        Dish dish = menuService.setPhoto(currentUser, dishId, photo.getBytes());
        boolean kitchenViewer = currentUser
                .map(user -> policy.can(user, Action.MENU_WRITE))
                .orElse(false);
        return new Envelope<>(DishV2View.of(dish, kitchenViewer), null);
    }
```

(`PhotoRequiredException`: kind `INVALID`, code `photo-required`, "Send the image in a field called 'photo'." The `throws IOException` is honest plumbing: reading the uploaded bytes is file work, and if it fails the advice's catch-all logs it and answers 500 `internal-error`.)

Each line stops a real attack:

1. **Permission is checked before any byte is read by our code.** `@RequiresPermission` is read by the gate interceptor in `preHandle`, which runs before handler argument resolution hands anyone a `MultipartFile` — so a customer is refused 403 before `photo.getBytes()` is ever called, and `setPhoto` asks the policy a second time inside the service (Authorization 2's defence in depth). The honesty note, stated plainly: whether the container has already *spooled* the part to a temp file by the time the gate refuses is Boot-and-Tomcat behaviour on the pinned line (live-check list) — this subject's promise is refusal-before-read, and the 2 MB cap bounds the worst case either way.
2. **Size is capped twice, on purpose:** the multipart properties (413 before our code runs, when the refusal surfaces in the dispatch) and the explicit check in `setPhoto`, so the limit survives even if someone later raises the properties for another feature.
3. **Magic bytes decide the type.** The client says `Content-Type: image/jpeg` and names it `jollof.jpg`. Both are just claims. An HTML page renamed to `.jpg` starts with `<`, not `0xFF 0xD8`, and `sniffExtension` returns `null`. WebP needs both halves of its signature (`RIFF` at byte 0, `WEBP` at offset 8), which is why that branch checks twelve bytes, not four.
4. **We make the file name** with `UUID.randomUUID()`. A client-chosen name like `../../Application.java` could write *outside* the photos folder and overwrite our code. A random name can't, and nobody can guess other photos' names either.
5. **The extension comes from the real type**, not from what was uploaded.

Serve them back from the same folder with a resource handler in `WebConfig` (`/photos/**` is machinery, mounted once, serving files our code named — because of `nosniff` from Security 1, a browser treats each one as exactly the image type the server says):

```java
    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        registry.addResourceHandler("/photos/**")
                .addResourceLocations("file:uploads/photos/");
    }
```

(The folder path is relative to the working directory the app starts in — the same `uploads/photos` the `PhotoStorage` bean writes. Object storage replaces the disk in Scaling Out 2.)

The pin moves with the route table, derived in the open: **36 + 3 (one photo operation per menu mount) = 39** — the contract test's count moves in this same change:

```java
        assertEquals(39, countOperations(document));   // 36 (Authorization 2) + 3 photo operations
```

and the route audit's permission set grows by its three photo mappings in the same commit (21 permission handlers in all now; the login set is unchanged at 5, every handler still classified exactly once out of 39). The static `/photos/` handler is excluded from the pin for the same stated reason springdoc's own routes were — it is machinery serving files, not an API operation.

Two steps further, for later. Real systems **re-encode** every uploaded image (with a library like Thumbnailator or TwelveMonkeys), which throws away anything hidden inside it and strips the location data phones put in photos. And they store files in **object storage** (Amazon S3, Cloudflare R2, Google Cloud Storage), not on the server's own disk, so every copy of the app sees every photo. When we put the app in containers in Production Config and Docker 3, the local disk stops being a safe place for anything that must last.

## Seeing a photo checked
<!-- bite: d3c40d5c-b624-4824-abd8-ba1aa9432ff4 -->

The four checks a photo passes through, in order, and where each failure goes.

![A dish photo checked at every step: the permission gate refuses before any bytes are read, the 2 MB cap answers 413, magic-byte sniffing decides the real type so an HTML file renamed .jpg is refused 400 unsupported-image, and the photo is saved under a random name of our own with the extension from the real type.](../../../images/sb6-upload.svg)

## Step 3: the boring things that matter
<!-- bite: 029ce3bc-1c8d-44ac-b9a7-2139d2cc321d -->

1. **HTTPS everywhere.** Tokens and passwords travel in every request. In production, the proxy handles HTTPS, and HSTS (from Security 1) keeps browsers on it.
2. **Never log secrets.** No `Authorization` headers, no passwords, no refresh tokens in logs. Our logger from Middleware prints method, path, status, duration and request ID — and nothing else — by construction; it never sees a header or a body. When Observability 1 adds fields, they get redacted there. (LoginGuard's bucket counts are the model: a count and an email the caller already sent, never a password.)
3. **Keep dependencies patched.** Maven's versions plugin (`versions-maven-plugin`'s `display-dependency-updates` goal) lists dependencies with newer versions available; Boot's parent manages most of ours in one place, so an upgrade is usually one parent line. Most attacks on small companies use bugs that already have fixes. In CI and Deployment 3, a bot opens a pull request when an update is available.
4. **Pin what you ship — the honest Maven version.** There is no lockfile in Maven-land: `pom.xml` plus Boot's parent pinning plus the wrapper's Maven version are the partial equivalent (the parent's managed versions are the lock for framework libraries; the wrapper pins the tool). State it as the difference it is, rather than claiming a lockfile this build system doesn't have.
5. **Give each part the least power it needs.** The app's database user should not be allowed to drop tables. (Production Config and Docker 2 does this with a separate migration user.)

## Trying it
<!-- bite: 01a920ed-7276-4f11-8b20-d522ee5d010e -->

```bash
# a real JPEG, from a customer token, and from a staff token:
curl -s -X POST http://localhost:8080/v2/menu/1/photo \
  -H "Authorization: Bearer $TOKEN" -F photo=@rice.jpg
# customer: 403 not-allowed (STAFF_TOKEN: 200, the dish JSON now carrying "photo")
printf '<html>not a photo</html>' > fake.jpg
curl -s -X POST http://localhost:8080/v2/menu/1/photo \
  -H "Authorization: Bearer $STAFF_TOKEN" -F photo=@fake.jpg
# 400 unsupported-image
```

## The Java in this lesson
<!-- bite: cf00c4e7-4b05-4d9c-8354-589282a1d7a6 -->

1. **`@RequestParam("photo") MultipartFile photo`**: Boot's multipart support hands the handler one part as a `MultipartFile` — the bytes, the claimed content type and the claimed name, all three still untrusted claims until `sniffExtension` speaks.
2. **`photo.getBytes()`**: Reads the part's bytes into memory in one call. Fine at a 2 MB cap (the cap is what makes the simple version safe); the `throws IOException` on the handler is the honest signature of file work.
3. **`(byte) 0xFF` in a `byte[]` literal**: Java bytes are signed, so the JPEG signature's `0xFF` needs the cast; the comparison in `startsWith` is byte-for-byte, which is exactly the magic-byte test.
4. **`UUID.randomUUID() + "." + extension`**: A random 128-bit name. Unguessable, collision-proof at our volumes, and containing no client input whatsoever — the extension is from the snapped real type.
5. **`Files.createDirectories(folder)` before `Files.write`**: The uploads folder is created by the app's own code, so a fresh checkout (or a fresh container) works without anyone pre-making the directory by hand.
6. **`registry.addResourceHandler("/photos/**")`**: MVC's static-resource seam pointed at our folder — the Boot-shaped equivalent of a static mount, excluded from the operations pin as machinery.

## Your project so far
<!-- bite: 985fe6bb-fba0-4454-94bb-5535a1504133 -->

```text
mama-put/
├── uploads/photos/                     ← NEW: uploaded photos (git-ignored; object storage later)
├── src/main/resources/
│   ├── db/migration/
│   │   └── V008__dish_photos.sql       ← NEW: dishes.photo
│   └── application.properties          ← + multipart caps, connection timeout, photo folder
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   ├── ErrorKind.java              ← + PAYLOAD_TOO_LARGE(413)
    │   ├── ApiErrors.java              ← + MultipartException door (413 file-too-large)
    │   └── WebConfig.java              ← + addResourceHandlers (/photos/**)
    └── menu/
        ├── Dish.java                   ← + nullable photo (last component)
        ├── DishV1View.java · DishV2View.java ← + photo component
        ├── PhotoStorage.java           ← NEW: magic-byte sniff, random names, folder writes
        ├── UnsupportedImageException.java · PhotoRequiredException.java · FileTooLargeException.java ← NEW
        ├── MenuRepository.java         ← + setPhoto (Pg UPDATE...RETURNING; in-memory twin)
        ├── MenuService.java            ← + setPhoto(actor, dishId, bytes): policy, size, store
        └── MenuController.java · v1/ · v2/ ← POST /{dishId}/photo on all three mounts (pin 39)
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 4bf70eeb-151c-4d78-b200-ebdfa3527b41 -->

1. **Trusting an upload's name, size or claimed type.** Check the magic bytes, set limits twice, and make your own name.
2. **Accepting an upload before checking permission.** The gate refuses in `preHandle`, before argument resolution reads the part; the service asks again. (Whether the container spooled bytes meanwhile is named, not hidden.)
3. **Saving uploads where the app serves code, or with the client's file name.** That's how files get overwritten or run.
4. **Logging tokens or passwords.** Logs get shared, copied and leaked far more casually than databases. Our logger's field list is the defence, by construction.
5. **No limits at all, "because the defaults are fine".** Choose every limit on purpose, as a property with a reason.
6. **Claiming a JSON body cap that Boot doesn't have.** There is no `spring.jackson` byte limit; the door is Bean Validation's field lengths, and a byte cap would be a filter. Say which door each limit lives behind.

## Check your understanding
<!-- bite: dec85bd5-f511-46c5-b5cd-e3e764d961ff -->

Try each one before you open the answer.

1. <!-- q: open id="21ecc23d" -->
   Someone uploads `photo.jpg` with `Content-Type: image/jpeg`, but the file is an HTML page. Which check stops it, and what would have happened without `nosniff`?

   <details><summary>Answer</summary>

   `sniffExtension` finds no image signature in the first bytes, so `PhotoStorage.save` refuses it with `unsupported-image`. Without that check *and* without `nosniff`, a browser opening the "photo" might sniff it as HTML and run any script inside it, on our domain.

   </details>

2. <!-- q: exact id="160b65b7" answer="2097152" accept="2,097,152" -->
   The photo cap is 2 MB, as `2 * 1024 * 1024` bytes. How many bytes is the multipart `max-file-size` in this lesson's properties?

   <details><summary>Answer</summary>

   2 × 1024 × 1024 = 2,097,152 bytes (the service's decimal twin, 2,000,000, sits just under it).

   </details>

3. <!-- q: exact id="b7567862" answer="413" -->
   Mama uploads a 3 MB photo with a staff token. What status does she get?

   <details><summary>Answer</summary>

   413 `file-too-large` — from the multipart cap's advice door when the refusal surfaces inside the dispatch, or from `setPhoto`'s own check; both doors answer the same problem.

   </details>

4. <!-- q: mcq id="3954efc2" -->
   Why does the photo route check permission before `photo.getBytes()` is called?

   - [x] So strangers can't make the server read their bytes at all — the gate refuses in preHandle, before argument resolution
   - [ ] Because MultipartFile needs the current user
   - [ ] Because permission checks are faster after uploads
   - [ ] It doesn't matter which comes first

   <details><summary>Answer</summary>

   Check who they are, then accept their bytes. The gate interceptor reads `@RequiresPermission` before MVC resolves handler arguments, so a customer gets 403 before `getBytes()` runs; the service's own `can()` check is the second lock.

   </details>

5. <!-- q: mcq id="2c4d38ba" -->
   Why save each photo as `<random uuid>.jpg` instead of the name the client sent?

   - [x] The client's name could overwrite files, clash, or carry a dangerous extension
   - [ ] Random names are shorter
   - [ ] Browsers can't show files with spaces
   - [ ] So the photo can't be found

   <details><summary>Answer</summary>

   The client's name could overwrite another file (`../../Application.java`), clash with another dish's photo, or carry an extension that runs. Our own name, with an extension from the real type, avoids all three.

   </details>

6. <!-- q: exact id="359913a1" answer="39" -->
   The pin was 36 operations after Authorization 2, and Security 1 added no routes. This lesson adds one photo operation on each of the three menu mounts. What does the contract test assert now?

   <details><summary>Answer</summary>

   39 = 36 + 3. The count moves in the same change that adds the handlers, derived from the mount table — and idempotency next adds none.

   </details>

## Practice
<!-- bite: 2a6adb3a-e401-4a25-94ad-6e12598c3e26 -->

1. Move the photo size, the folder path and the connection timeout into the environment (the properties already read defaults), and run the three `curl`s from Trying it against your settings.
2. Run `./mvnw versions:display-dependency-updates` (declaring the plugin first if your build asks) and read what it reports. Update nothing yet; write down what it would change.

**Done when** a renamed HTML file is refused as `unsupported-image` from a staff token, a customer gets 403 before any of that, a 3 MB photo gets 413, and the pin reads 39 with the audit's permission set at 21.

## Before moving on
<!-- bite: 8184d1ca-61cc-4800-9157-d4541d801540 -->

Mama Put API can now stand on a busy road: headers that keep browsers safe, CORS for its own websites only, rate limits that make guessing hopeless, uploads it actually checks, and limits on everything.

But there's one attack that isn't an attack at all. Ada's phone goes into a tunnel just as she taps "Place order". The request reaches us, we create the order, but the answer never reaches her phone. Her app does what good apps do: it tries again. Now Ada has two orders, and in Payments and Webhooks 1, she'll have paid twice. No firewall stops this. The fix is making "place order" safe to repeat.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Idempotency 1: Keys and the Store]]. Which requests are already safe to repeat, the `Idempotency-Key` header, and the store that remembers each key.

## Related
<!-- bite: 53f37aad-9e08-49a2-adde-e5f4969f2ba2 -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Previous: Security 1]]
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]] · [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]] — the ideas in any framework
- [[cybersecurity/index|Cybersecurity]] — the attacks in more depth

## About this lesson
<!-- bite: ac513506-de8b-4c3c-8ca5-ec52b60e69ea -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2: Limits, Uploads and the Boring Things]]. Written from that lesson in Spring idiom (multipart caps and a Tomcat connection timeout as Boot properties, with the missing JSON-byte-cap door taught honestly instead of invented, hand-rolled magic-byte sniffing with random UUID names and permission-before-read by gate-interceptor order, `PAYLOAD_TOO_LARGE(413)` added to `ErrorKind`, static serving of `/photos/**` through `addResourceHandlers`, and the pin moving 36 → 39 derived from the three photo mounts), against the post-Security-1 state, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the signature checks, byte arithmetic and pin derivation were modelled in the batch diagram script (`scripts/diagrams/spring_batch6.py`, asserted before drawing) — but no Maven resolution, no multipart parsing, no spooling behaviour, no resource-handler serving and no HTTP answer was observed, there being no Spring jars locally and no network installs; the `spring.servlet.multipart.*` and `server.tomcat.connection-timeout` property spellings, whether a too-large part surfaces as `MultipartException` inside the dispatch, and the versions-plugin goal spelling head this batch's live-check list. Lessons pin `postgres:17`. The SQL for `V008` was also run on a labelled scratch `postgres:16-alpine` (the official `postgres:17` run is queued live).
- **Level:** Intermediate → Advanced. Lesson 33, part 2 of 2 on security, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers body and file size limits, connection timeouts, safe photo uploads (permission before bytes, magic bytes, random names, real extensions), the 413 doors, static photo serving, and the everyday basics: HTTPS, secret-free logs, patched dependencies and least privilege.
