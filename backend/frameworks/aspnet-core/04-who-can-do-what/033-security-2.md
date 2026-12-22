---
id: 8d424086-d9c7-4e9a-ace6-edc88add8f57
---

# Security 2: Limits, Uploads and the Boring Things

**A limit is a number you choose for how much the server will put up with, such as how big a request may be and how long it may take, because every limit you don't choose is one an attacker chooses for you.**

## Before you start
<!-- bite: eb777182-9ddd-415d-9464-c984b121c4e4 -->

You should have the security headers, CORS and both rate limits from [[backend/frameworks/aspnet-core/04-who-can-do-what/032-security-1|032 — Security 1]], with $60$ files, migrations $001$–$008$ and the pin at $38$.

After this lesson you will be able to:

1. Set Kestrel's body size and header time limits, and a request timeout, on purpose.
2. Accept a dish photo safely: permission first, size capped, type decided by its bytes, name chosen by us.
3. Move the pin from $38$ to $39$, and keep the boring habits that stop most real attacks.

## What a limit is
<!-- bite: e3ac4d78-7400-448b-ab23-af0f7d6ba2df -->

Headers, CORS and rate limits are in place. But one huge request, or one that dribbles in a byte a minute, can still tie the server up, and Mama wants photos uploaded by strangers. So how big may a request be, and how do you accept a file you can't trust? ASP.NET already has limits. The question is whether its defaults fit Mama Put.

This is part $2$ of $2$. We set the limits, accept dish photos safely, and finish with the boring things that matter most.

## Where we stopped
<!-- bite: ac291221-1f8e-487d-97fd-f767d9ea0ef7 -->

Part $1$ stopped password guessing, floods and other websites' pages. Two attacks are left: requests that are huge or painfully slow, and "photos" that are really something else.

## Terms used in this lesson
<!-- bite: 224abae5-7456-4a57-bc2e-98ec272ca8b0 -->

1. **Kestrel**: This is the web server built into ASP.NET. Its limits apply before our code sees a byte.
2. **Multipart**: This is the form encoding for file uploads, `multipart/form-data`. The request is split into parts, one per field, and a file arrives as one part. ASP.NET hands it to a handler as an `IFormFile`.
3. **Magic bytes**: These are the first few bytes of a file, which say what kind of file it really is. A JPEG always starts with `FF D8 FF`, whatever its name says.
4. **Antiforgery**: This is ASP.NET's defence against other sites submitting forms with a user's **cookies**. It matters for cookie logins, and step $2$ explains why ours doesn't need it.

## Step 1: size limits, on purpose
<!-- bite: 362090d5-af63-4964-ba32-8255bb29c6a0 -->

Kestrel's default body limit is $30{,}000{,}000$ bytes, about $28.6$ MiB, for every request. Mama Put's biggest honest body is one photo of at most $2$ MiB. So, in `Program.cs`:

```csharp
const long ThreeMiB = 3 * 1024 * 1024;
builder.WebHost.ConfigureKestrel(k =>
{
    k.Limits.MaxRequestBodySize = ThreeMiB;                    // was 30,000,000 bytes
    k.Limits.RequestHeadersTimeout = TimeSpan.FromSeconds(10); // was 30 seconds
    k.AddServerHeader = false;                                 // don't announce "Kestrel"
});
builder.Services.Configure<FormOptions>(o => o.MultipartBodyLengthLimit = ThreeMiB);
```

$3$ MiB leaves room around the one file part for the form's own wrapping, and no more.

**One honest difference from Spring Boot.** Spring has no one-line cap for a JSON body. ASP.NET does: `MaxRequestBodySize` bounds **every** body, JSON included. Our JSON doors are bounded tighter still by Validation's lengths, so names stay under $80$ characters whatever the cap.

A body over the cap makes Kestrel throw `BadHttpRequestException` with `StatusCode` $413$. Today the exception handler's second door turns every `BadHttpRequestException` into `400`. So the door gets one more arm, placed first:

```csharp
BadHttpRequestException { StatusCode: 413 } => (
    413, "payload-too-large", "Payload too large",
    "The request body is larger than this API accepts.", null),
```

`AppErrorKind` gains `PayloadTooLarge`, and `StatusFor` gains `PayloadTooLarge => 413`. As in part $1$, the compiler refuses to build until that arm exists.

## Step 1, continued: time limits
<!-- bite: c34e12c8-3237-4669-b0a9-30c4fb84d96f -->

A slow client can open a connection and send one byte a minute, holding a connection open. Enough of those and the server runs out. Three limits work together:

1. **Headers must arrive in $10$ seconds.** That is `RequestHeadersTimeout`, set above.
2. **A body must keep moving.** Kestrel's default `MinRequestBodyDataRate` is $240$ bytes a second after $5$ seconds of grace. Slower than that, and Kestrel drops the connection. We keep the default.
3. **The whole request must finish in time.** The floor in (2) still lets a $2$ MiB upload take hours, as worked example $1$ shows. ASP.NET's request timeouts close that gap:

```csharp
builder.Services.AddRequestTimeouts(o =>
    o.DefaultPolicy = new RequestTimeoutPolicy { Timeout = TimeSpan.FromSeconds(30) });
// ...
app.UseRouting();
app.UseRequestTimeouts();   // NEW: after routing, so a route can ask for its own
```

Past $30$ seconds the request is cancelled and answers `504`. The photo route asks for $60$. A proxy in front usually has timeouts too. Ours are the backstop, and part $1$'s rate limit bounds how many slow connections one address can hold.

## Step 2: dish photos, stored safely
<!-- bite: 98bfd372-4462-43db-a860-61c215fed807 -->

Mama wants a photo for each dish: `POST /v2/menu/{dishId}/photo`, gated by `menu:write`. **v2 only, decided out loud.** v1 is deprecated with a sunset date, and a retiring version gains no new features. Spring Boot's sibling added the route to all three mounts. We add it to one.

`migrations/009_dish_photos.sql`:

```sql
ALTER TABLE dishes ADD COLUMN photo text;
```

`Dish` gains `string? Photo`, read by the repository's column list, and `DishV2` gains `string? Photo`, presented as `/photos/<name>` or `null`. Every part of an upload is chosen by the sender: the name, the type it *claims*, the size, and what's inside. We trust none of it. `Features/Menu/PhotoStorage.cs`:

```csharp
public sealed class PhotoStorage(IConfiguration config)
{
    public const long MaxBytes = 2 * 1024 * 1024;
    private static readonly byte[] Jpeg = [0xFF, 0xD8, 0xFF];
    private static readonly byte[] Png = [0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A];

    public string Folder { get; } = Path.GetFullPath(config["PhotoFolder"] ?? "uploads/photos");

    public async Task<string> SaveAsync(IFormFile photo, CancellationToken ct)
    {
        if (photo.Length > MaxBytes)
            throw new AppError(AppErrorKind.PayloadTooLarge, "file-too-large", "Photos can be at most 2 MB.");
        using var buffer = new MemoryStream();
        await photo.CopyToAsync(buffer, ct);
        var bytes = buffer.ToArray();
        var extension = Sniff(bytes) ?? throw new AppError(AppErrorKind.Invalid,
            "unsupported-image", "The photo must be a JPEG, PNG or WebP image.");
        Directory.CreateDirectory(Folder);
        var name = $"{Guid.NewGuid():N}.{extension}";
        await File.WriteAllBytesAsync(Path.Combine(Folder, name), bytes, ct);
        return name;
    }

    public static string? Sniff(ReadOnlySpan<byte> b) =>
        b.StartsWith(Jpeg) ? "jpg"
        : b.StartsWith(Png) ? "png"
        : b.Length >= 12 && b[..4].SequenceEqual("RIFF"u8) && b[8..12].SequenceEqual("WEBP"u8) ? "webp"
        : null;
}
```

Register it with `builder.Services.AddSingleton<PhotoStorage>();`.

## Step 2, continued: the route
<!-- bite: fed373cb-6722-40a8-bf5f-0096290900a9 -->

`MenuService.SetPhotoAsync(actor, dishId, photo, ct)` asks the policy again (Authorization 2's defence in depth), calls `GetAsync(dishId)` so a missing dish is `404` **before** any file is written, saves, then runs one `UPDATE dishes SET photo = @name WHERE id = @id RETURNING ...`. The route, in `MapMenuV2`:

```csharp
menu.MapPost("/{dishId:int}/photo", async Task<Ok<Envelope<DishV2>>> (
        int dishId, IFormFile photo, MenuService svc, AuthUser actor, CancellationToken ct) =>
    TypedResults.Ok(new Envelope<DishV2>(
        DishV2.From(await svc.SetPhotoAsync(actor, dishId, photo, ct), kitchen: true))))
    .WithName("SetDishPhotoV2")
    .RequirePermission(Permission.MenuWrite)
    .DisableAntiforgery()
    .WithRequestTimeout(TimeSpan.FromSeconds(60))
    .ProducesProblem(400).ProducesProblem(401).ProducesProblem(403)
    .ProducesProblem(404).ProducesProblem(413);
```

**Why `.DisableAntiforgery()`?** ASP.NET adds an antiforgery check to any minimal API that reads a form. That check defends **cookie** logins, where a browser attaches the cookie to any site's form. We use bearer tokens, which another site's form cannot attach. So the check guards nothing here, and we turn it off for this one route, with the reason in the code review.

A request with no `photo` field fails binding, and the handler's second door answers `400 invalid-request`, as every binding failure does.

## Step 2, continued: what each line stops
<!-- bite: 9656f67c-70ef-46ce-a829-96ca7384a8ea -->

1. **Permission is checked before our code reads a byte.** The authorization middleware refuses a customer `403` before binding ever reads the form.
2. **Size is capped twice, on purpose.** Kestrel's $3$ MiB and the form limit stop a flood before our code. `MaxBytes` stops a $2.5$ MiB photo inside it. The limit survives if someone raises Kestrel's for another feature.
3. **Magic bytes decide the type.** The client says `image/jpeg` and names it `jollof.jpg`. Both are claims. An HTML page renamed `.jpg` starts with `<`, not `FF D8`, and `Sniff` returns `null`. WebP needs both halves: `RIFF` at byte $0$ and `WEBP` at byte $8$.
4. **We choose the name.** A client name like `../../Program.cs` could write *outside* the folder. A `Guid` can't, and nobody can guess other photos' names.
5. **The extension comes from the real type**, not from the upload.

Serve them back from the same folder, in `Program.cs`, before `UseRouting()`:

```csharp
var photos = app.Services.GetRequiredService<PhotoStorage>();
Directory.CreateDirectory(photos.Folder);
app.UseStaticFiles(new StaticFileOptions
{
    FileProvider = new PhysicalFileProvider(photos.Folder),
    RequestPath = "/photos",
});
```

Static files are machinery, not operations, so they stay out of the pin, the documents and the route audit. Thanks to part $1$'s `nosniff`, a browser treats each one as exactly the image type we say. `.gitignore` gains `uploads/`.

## Seeing a photo checked
<!-- bite: fe945544-d713-4b10-9a6b-0ab194637ecc -->

The checks a photo passes, in order, and where each failure goes.

![A dish photo checked at every step: the authorization middleware refuses a customer 403 before the form is read; Kestrel refuses a body over 3 MiB with 413; the service refuses a missing dish 404 before writing anything and a photo over 2 MiB with 413 file-too-large; magic bytes decide the real type, so an HTML page renamed .jpg is 400 unsupported-image; a real image is saved under a new Guid name with the extension of its real type.](../../../images/aspnet7-photo-checks.svg)

## Step 3: the boring things that matter
<!-- bite: 7cf8eea3-d441-4cec-8259-a5d4069fb33c -->

1. **HTTPS everywhere.** Tokens and passwords travel in every request. In production the proxy handles HTTPS, and part $1$'s HSTS keeps browsers on it.
2. **Never log secrets.** Middleware's logger prints method, path, status, time and request ID, and never a header or a body. The login guard keeps counts, never passwords.
3. **Keep packages patched.** `dotnet list package --vulnerable` lists packages with known holes. `dotnet list package --outdated` lists newer versions. Most attacks on small companies use bugs that already have fixes.
4. **Lock what you ship.** Add `<RestorePackagesWithLockFile>true</RestorePackagesWithLockFile>` to the `.csproj`. The next restore writes `packages.lock.json`, which records every package's exact version, including the ones your packages pull in. Commit it, and CI restores with `dotnet restore --locked-mode`, which fails rather than quietly pick a different version. Spring Boot's Maven has no real lockfile. NuGet does, so we use it.
5. **Give each part the least power it needs.** The app's database user should not be able to drop tables. Production Config and Docker gives migrations their own user.

Two steps for later. Real systems **re-encode** every uploaded image, which throws away anything hidden inside it and strips the location data phones put in photos. And they keep files in **object storage**, like Amazon S3 or Cloudflare R2, so every copy of the app sees every photo. The local folder lasts until Scaling Out.

## Step 4: the pin, in the open
<!-- bite: d1fb5957-df30-4dd9-8060-e058788aa250 -->

One new operation: `POST /v2/menu/{dishId}/photo`, a write answering $200$.

Before: $38$, with $15$ reads and $23$ writes, statuses $200 \times 29$, $201 \times 5$, $204 \times 4$. After: $39$, with $15$ reads and $24$ writes, statuses $200 \times 30$, $201 \times 5$, $204 \times 4$.

It is in v2's group only, so v2 moves from $(22, 0)$ to $(23, 0)$ and v1 stays $(30, 16)$. `ContractTests` and the regenerated `openapi/` files change in the same commit. The route audit moves from $(38, 23)$ to $(39, 24)$.

## Worked example 1: how slow an upload may be
<!-- bite: 1cd11c1b-b39f-4226-bd14-d857f6ea830e -->

**Formula.** $\text{time} = \dfrac{\text{size}}{\text{speed}}$, so the slowest speed that finishes in time is $\text{speed} = \dfrac{\text{size}}{\text{time}}$.

**Knowns.** A full photo is $2 \times 1{,}048{,}576 = 2{,}097{,}152$ bytes. Kestrel's floor is $240$ bytes a second. The photo route allows $60$ seconds. **Unknowns:** time at the floor $= ?$, slowest speed that finishes $= ?$

$$\begin{aligned}
\text{time at the floor} &= \frac{2{,}097{,}152}{240} \approx \mathbf{8{,}738} \text{ seconds} \approx 2.4 \text{ hours} \\
\text{slowest speed} &= \frac{2{,}097{,}152}{60} \approx \mathbf{34{,}953} \text{ bytes a second}
\end{aligned}$$

So the floor alone would let one upload hold a connection for over two hours. The $60$-second timeout means a photo needs about $35$ KB a second, which any phone has.

## Worked example 2: the pin across the batch
<!-- bite: d849e56f-6624-4713-8102-284e68f0b346 -->

**Formula.** $\text{pin} = \text{reads} + \text{writes}$, and $\text{distinct} = |\text{v1}| + |\text{v2}| - |\text{shared}|$.

**Knowns.** Reads $15$, writes $23 + 1$. v1 $30$, v2 $22 + 1$, shared $14$. **Unknown:** pin $= ?$

$$\begin{aligned}
\text{pin} &= 15 + 24 = \mathbf{39} \\
\text{distinct} &= 30 + 23 - 14 = 53 - 14 = \mathbf{39}
\end{aligned}$$

Across the four lessons the pin went $37$, $37$, $38$, $38$, $39$: one admin route, one photo route, and two lessons that only labelled what was there.

![The pin across authorization and security: 030 labels the 37 routes, 22 gated and 15 open; 031 adds the admin role route, 38; 032 adds no operation; 033 adds the v2 photo route, 39, with 15 reads and 24 writes, and the documents v1 30 and v2 23 sharing 14.](../../../images/aspnet7-pin-counts.svg)

## Trying it
<!-- bite: 64395927-7614-4b7f-acf4-7f7a8dede7cf -->

With the cook's staff token, Ada's customer token, a real `jollof.jpg` and an HTML file renamed `fake.jpg`:

```bash
curl -s -X POST http://localhost:5000/v2/menu/1/photo -H "Authorization: Bearer $ADA" \
  -F "photo=@jollof.jpg"
# 403 not-allowed
curl -s -X POST http://localhost:5000/v2/menu/1/photo -H "Authorization: Bearer $COOK" \
  -F "photo=@jollof.jpg"
# 200, "photo":"/photos/3f9c...e1.jpg"
curl -s -X POST http://localhost:5000/v2/menu/1/photo -H "Authorization: Bearer $COOK" \
  -F "photo=@fake.jpg"
# 400 unsupported-image
```

Use the port your app prints. Then open the `/photos/...` address in a browser, and send a $4$ MiB file to see `413`.

## The C# in this lesson
<!-- bite: af532055-6a5f-4695-ac12-1170e96d0aa8 -->

1. **`builder.WebHost.ConfigureKestrel(k => ...)`**: Sets Kestrel's own options, like `Limits.MaxRequestBodySize`.
2. **`BadHttpRequestException { StatusCode: 413 }`**: A property pattern. It matches only that exception with that status.
3. **`IFormFile`**: One uploaded file. `Length` is its size, and `CopyToAsync` reads it.
4. **`"RIFF"u8`**: A UTF-8 string literal, giving the bytes of `RIFF` with no conversion at run time.
5. **`b[8..12]`**: A range, the bytes from index $8$ up to but not including $12$.
6. **`Guid.NewGuid():N`**: A new random id, written as $32$ hex digits with no dashes.

## Your project so far
<!-- bite: 6911b19f-8c19-4ccd-b9ae-4f301c2c9ff1 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── MamaPutApi.csproj         ← RestorePackagesWithLockFile
    ├── packages.lock.json        ← NEW: exact package versions, committed
    ├── .gitignore                ← uploads/
    ├── Program.cs                ← Kestrel limits, FormOptions, request timeouts, PhotoStorage, /photos
    ├── openapi/                  ← regenerated: v2 23
    ├── migrations/
    │   └── 009_dish_photos.sql   ← NEW
    ├── Features/
    │   └── Menu/
    │       ├── PhotoStorage.cs   ← NEW: size, magic bytes, our own name
    │       └── (Dish, DishV2, MenuService, MapMenuV2) ← Photo; SetPhotoAsync; the route
    └── Shared/                   ← PayloadTooLarge kind; 413 arm in the second door
```

Files $60 + 3 = 63$, migrations $8 \to 9$, pin $38 \to 39$.

## Common pitfalls
<!-- bite: a830c881-35df-466c-9511-58700dcc6001 -->

1. **Trusting the file's name or `Content-Type`.** Both are typed by the sender. Read the bytes.
2. **Saving under the client's file name.** `../` walks out of the folder. Make your own name.
3. **Writing the file before checking the dish.** A missing dish leaves an orphan file. Check first.
4. **Turning antiforgery off for the whole app.** Turn it off on the one route that reads a form, with the reason.
5. **Leaving Kestrel's $30$ MB default.** Every JSON door would accept $30$ MB of anything.
6. **No whole-request timeout.** The data-rate floor alone lets one upload hold a connection for hours.

## Check your understanding
<!-- bite: 5311a27a-8235-446b-b27c-0df05bb67ffe -->

Try each one before you open the answer.

1. <!-- q: mcq id="7b3c4d10" -->
   An HTML page is renamed `jollof.jpg` and sent as `image/jpeg` by the cook. What answers?

   - [x] `400 unsupported-image`, because its first bytes are not a JPEG's
   - [ ] `200`, because the name and type say JPEG
   - [ ] `403 not-allowed`
   - [ ] `413 file-too-large`

   <details><summary>Answer</summary>

   The cook may write the menu, so the gate passes. `Sniff` reads the first bytes, finds `<` instead of `FF D8 FF`, and returns `null`.

   </details>

2. <!-- q: open id="8c4d5e21" -->
   Why is it safe to call `.DisableAntiforgery()` on the photo route?

   <details><summary>Answer</summary>

   Antiforgery defends logins that ride on cookies, which a browser attaches to any site's form. Mama Put uses bearer tokens in a header, which another site's form cannot send. The check would guard nothing.

   </details>

3. <!-- q: open id="9d5e6f32" -->
   Why does the photo route exist on v2 only?

   <details><summary>Answer</summary>

   v1 is deprecated with a sunset date. A retiring version gains no new features, so clients that want photos move to v2.

   </details>

4. <!-- q: gap id="ae6f7043" answers="MaxRequestBodySize" -->
   The Kestrel limit that caps every request body, JSON included, is `Limits.___`.

   <details><summary>Answer</summary>

   `MaxRequestBodySize`. Its default is $30{,}000{,}000$ bytes, and Mama Put sets $3$ MiB.

   </details>

5. <!-- q: mcq id="bf708154" -->
   Which command makes CI fail if a restore would pick a package version different from the one recorded?

   - [x] `dotnet restore --locked-mode`
   - [ ] `dotnet list package --outdated`
   - [ ] `dotnet list package --vulnerable`
   - [ ] `dotnet build --no-restore`

   <details><summary>Answer</summary>

   Locked mode restores exactly what `packages.lock.json` records, and fails otherwise.

   </details>

## Check your understanding: worked problems
<!-- bite: 930a7270-a3ce-489c-aea4-5ac618938b5f -->

1. <!-- q: exact id="c0819265" answer="10" -->
   A $600{,}000$-byte file uploads at $60{,}000$ bytes a second. How many seconds does it take?

   <details><summary>Answer</summary>

   $\frac{600{,}000}{60{,}000} = 10$ seconds.

   </details>

2. <!-- q: exact id="d192a376" answer="20000" -->
   A route allows $1{,}000{,}000$-byte files and a $50$-second timeout. What is the slowest speed, in bytes a second, that still finishes?

   <details><summary>Answer</summary>

   $\frac{1{,}000{,}000}{50} = 20{,}000$ bytes a second.

   </details>

3. <!-- q: exact id="e2a3b487" answer="44" -->
   An API has $17$ reads and $26$ writes. One upload route is added on one version. How many operations does it have now?

   <details><summary>Answer</summary>

   $17 + (26 + 1) = 17 + 27 = 44$.

   </details>

## Practice
<!-- bite: 8675ad6a-252a-4db7-b456-5ea6edfaad84 -->

Re-encode every photo, so nothing hidden survives:

1. Add an image library to the project, such as `SixLabors.ImageSharp`, and check its licence terms for your use first.
2. In `SaveAsync`, after `Sniff`, load the bytes as an image, resize it to at most $1{,}200$ pixels wide, and save it as a fresh JPEG. Save that, not the upload.
3. Write a test that uploads a JPEG with location data in it, and asserts the saved file has none.

**Done when** the test passes, and a PNG upload comes back as a `.jpg`.

## Before moving on
<!-- bite: d61d6e51-66b4-463c-8f75-3e00db011056 -->

Every limit is now one Mama Put chose: $3$ MiB bodies, $10$ seconds for headers, $30$ seconds a request ($60$ for photos). Dish photos are checked for permission, size and real type, and saved under names we make. Packages are locked, and the boring habits are written down. The pin is $39$.

That finishes who-can-do-what's security. But networks fail: a phone on a bad connection sends "place my order" twice, and Ada pays twice.

**Next:** [[backend/frameworks/aspnet-core/04-who-can-do-what/034-idempotency-1|034 — Idempotency 1: Keys and the Store]].

## Related
<!-- bite: d0b55bb2-e0d2-4638-a5df-7aea7bb6a974 -->

- [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2 in Express]]: multer, body-parser limits and the same habits
- [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Security 2 in Spring Boot]]: multipart properties, no JSON body cap, and no lockfile
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/023-versioning-1|023 — Versioning 1]]: the promise that keeps new features off v1

## About this lesson
<!-- bite: 108c5e0c-a83c-4c65-b087-c33ffd988619 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the Kestrel and form limits, the `413` property pattern, `AddRequestTimeouts` and `WithRequestTimeout`, `IFormFile` binding with `DisableAntiforgery`, refusal before the form is read, `Sniff`, static photo serving, migration $009$, the lock file and every `curl` answer are what they should do, modelled in `scripts/diagrams/aspnet_batch7.py` (pin $15 + 24 = 39$, $200 \times 30$, $201 \times 5$, $204 \times 4$; documents $30 + 23 - 14 = 39$; $2{,}097{,}152 / 240 \approx 8{,}738$ and $2{,}097{,}152 / 60 \approx 34{,}953$; files $60 + 3 = 63$, migrations $9$), asserted there before drawing, not observed. LIVE entry $175$ queues them.
- **Level:** Intermediate. Lesson $033$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $2$ of $2$ on security — size and time limits, safe dish photos, and the boring habits.
- **Sources:** this stub's topic list (size limits and timeouts, safe dish photo uploads, the everyday habits), the Express and Spring Boot Security 2 lessons read for this batch, and lessons $011$, $023$, $031$ and $032$ here for the second door, the v1 promise, the presenters and the security pipeline. Divergences stated in the open: ASP.NET caps every body where Spring Boot cannot cap JSON, the photo route on v2 only where Spring Boot added it to every mount, and NuGet's real lock file where Maven has none.
