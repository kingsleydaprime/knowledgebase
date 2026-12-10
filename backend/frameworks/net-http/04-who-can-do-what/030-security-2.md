---
id: f28e2837-28ec-49f9-be0d-b4667cae4ba1
---

# Security 2: Limits, Uploads and the Boring Things

**This lesson carries on from [[backend/frameworks/net-http/04-who-can-do-what/029-security-1|Security 1: Headers, CORS and Rate Limits]].**

## Step 5: size limits and timeouts
<!-- bite: 1dfe1d8f-23e6-479d-983b-93ecf6434b94 -->

Every limit is a promise about what the server will put up with. Write each one down on purpose, instead of accepting a default.

**Body size.** Lesson 6 capped JSON bodies at 1 MB. A dish or an order is a few hundred bytes, and a sign-up a little more, so tighten it. In `internal/httpx/json.go`:

```go
const maxBodyBytes = 64 << 10 // 64 KB
```

**Header size.** Go's server accepts up to 1 MB of headers by default. A real request's headers are a few kilobytes, even with a long token. In `run`'s `http.Server`:

```go
MaxHeaderBytes: 32 << 10, // 32 KB
```

**Time.** Lesson 1 already set the four timeouts, and they're worth reading again now, knowing what they stop:

```go
ReadHeaderTimeout: 5 * time.Second,   // slowloris: headers sent one byte at a time
ReadTimeout:       10 * time.Second,  // a body sent one byte at a time
WriteTimeout:      30 * time.Second,  // a client that reads our answer very slowly
IdleTimeout:       120 * time.Second, // kept-alive connections doing nothing
```

A proxy in front usually has its own timeouts too. Ours are the backstop. What none of these limit is how long **our** code takes: a slow database query holds a goroutine and a connection from the pool. That's a context deadline on each call, which is lesson 26.

## Step 6: dish photos, uploaded safely
<!-- bite: d5c9d9e6-ca0a-4d40-a880-8e5ad51ff6b3 -->

Mama wants a photo for each dish: `POST /v2/menu/{id}/photo`, a normal form upload with one file in a field called `photo`.

Uploads are where many apps get hurt. Every part of an upload is chosen by the person sending it: the file's name, the type it *claims* to be, its size, and what's actually inside. We trust none of it.

`migrations/009_dish_photos.sql`:

```sql
ALTER TABLE dishes ADD COLUMN photo text;
```

`internal/menu/photos.go`:

```go
package menu

import (
	"bytes"
	"crypto/rand"
	"errors"
	"fmt"
	"image"
	_ "image/jpeg" // these blank imports teach image.DecodeConfig each format
	_ "image/png"
	"io"
	"net/http"
	"os"
	"regexp"

	_ "golang.org/x/image/webp"

	"mamaput/internal/apperr"
)

const (
	maxPhotoBytes  = 2 << 20 // 2 MB
	maxPhotoPixels = 4000
)

var photoTypes = map[string]string{"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}

var (
	ErrUnsupportedImage = apperr.New(apperr.Invalid, "unsupported-image", "The photo must be a JPEG, PNG or WebP image.")
	ErrImageTooLarge    = apperr.New(apperr.Invalid, "image-too-large", "Photos can be at most 4000 pixels wide and high.")
	ErrPhotoRequired    = apperr.New(apperr.Invalid, "photo-required", "Send the image in a form field called 'photo'.")
	ErrFileTooLarge     = apperr.New(apperr.TooLarge, "file-too-large", "Photos can be at most 2 MB.")
)

// Photos stores dish photos inside one folder, and nowhere else.
type Photos struct {
	root *os.Root
}

func OpenPhotos(dir string) (*Photos, error) {
	if err := os.MkdirAll(dir, 0o750); err != nil {
		return nil, err
	}
	root, err := os.OpenRoot(dir)
	if err != nil {
		return nil, fmt.Errorf("open photos folder: %w", err)
	}
	return &Photos{root: root}, nil
}

// ReadUpload reads the one "photo" file from a multipart form, at most 2 MB.
func ReadUpload(w http.ResponseWriter, r *http.Request) ([]byte, error) {
	r.Body = http.MaxBytesReader(w, r.Body, maxPhotoBytes+64<<10) // the photo plus the form's own lines
	mr, err := r.MultipartReader()
	if err != nil {
		return nil, ErrPhotoRequired
	}
	part, err := mr.NextPart()
	if err != nil || part.FormName() != "photo" {
		return nil, ErrPhotoRequired
	}
	data, err := io.ReadAll(io.LimitReader(part, maxPhotoBytes+1))
	var tooBig *http.MaxBytesError
	if errors.As(err, &tooBig) || len(data) > maxPhotoBytes {
		return nil, ErrFileTooLarge
	}
	if err != nil {
		return nil, fmt.Errorf("read upload: %w", err)
	}
	return data, nil
}

// Save checks the bytes are really a small enough image, and writes them
// under a name we choose. It returns that name.
func (p *Photos) Save(data []byte) (string, error) {
	ext, ok := photoTypes[http.DetectContentType(data)]
	if !ok {
		return "", ErrUnsupportedImage
	}
	cfg, _, err := image.DecodeConfig(bytes.NewReader(data))
	if err != nil {
		return "", ErrUnsupportedImage
	}
	if cfg.Width > maxPhotoPixels || cfg.Height > maxPhotoPixels {
		return "", ErrImageTooLarge
	}

	name := rand.Text() + "." + ext
	f, err := p.root.OpenFile(name, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o640)
	if err != nil {
		return "", fmt.Errorf("create photo: %w", err)
	}
	if _, err := f.Write(data); err != nil {
		f.Close()
		return "", fmt.Errorf("write photo: %w", err)
	}
	return name, f.Close()
}

var photoName = regexp.MustCompile(`^[A-Z2-7]{26}\.(jpg|png|webp)$`)

// Serve sends one photo, by the name Save gave it.
func (p *Photos) Serve(w http.ResponseWriter, r *http.Request) {
	name := r.PathValue("name")
	if !photoName.MatchString(name) {
		http.NotFound(w, r)
		return
	}
	w.Header().Set("Cache-Control", "public, max-age=31536000, immutable")
	http.ServeFileFS(w, r, p.root.FS(), name)
}
```

`ErrFileTooLarge` uses a new kind, `apperr.TooLarge`. Add it to the kinds, and `apperr.TooLarge: http.StatusRequestEntityTooLarge` (413) to `statusFor`. While you're there, give lesson 6's JSON decoding the same treatment: when the error is an `*http.MaxBytesError`, return a `TooLarge` error (`body-too-large`) instead of the general 400, so a too-big JSON body is a 413 as well.

Every line there stops a real attack:

1. **`MaxBytesReader` and `LimitReader`.** No 2 GB "photos". We read the stream part by part with `MultipartReader`, rather than `r.ParseMultipartForm`, which would accept every field and spill big files to temporary files on disk before we'd looked at anything.
2. **Only the first part, and it must be `photo`.** No 500 files in one request.
3. **`http.DetectContentType` reads the magic bytes.** The client says `Content-Type: image/jpeg` and names it `jollof.jpg`. Both are just claims, and we never even read them. An HTML page renamed to `.jpg` starts with `<html>`, not `FF D8 FF`, and is refused. It's the standard library's own sniffer, the same one the server would use if you forgot to set a type.
4. **`image.DecodeConfig` reads only the image's header**, its width and height, without decoding the pixels. That catches files that *start* like a JPEG but aren't one, and it stops a **decompression bomb**: a 50 KB PNG that claims to be 100,000 by 100,000 pixels would need 40 GB of memory to open. We refuse it from its header, before anything tries.
5. **We choose the file name**, with `crypto/rand.Text()`, the same random text as lesson 7's request IDs. A client-chosen name like `../../cmd/api/main.go` could write *outside* the photos folder. A random name can't, and nobody can guess other photos' names either.
6. **`os.Root` makes escaping impossible anyway.** New in Go 1.24, `os.OpenRoot(dir)` gives a handle that can only reach files **inside** that folder. Ask it for `../anything`, or follow a symbolic link that points outside, and it refuses. Our names are already safe, so this is the second lock: if some later change lets a bad name through, it still can't escape.
7. **`O_EXCL`** means "fail if a file with this name already exists". Random names never collide in practice; if one ever did, we'd rather fail than overwrite a photo.
8. **The extension comes from the real type**, not from the upload.
9. **`Serve` checks the name against the exact shape `Save` makes**, before it touches the disk. And it uses `http.ServeFileFS` on the root, not `http.FileServer`, which would happily list every file in the folder if asked for the folder itself.

The handler and route, in the menu package:

```go
mux.Handle("POST "+p+"/menu/{id}/photo", staff(httpx.HandlerFunc(h.uploadPhoto)))
mux.HandleFunc("GET /photos/{name}", h.photos.Serve)
```

```go
func (h *Handler) uploadPhoto(w http.ResponseWriter, r *http.Request) error {
	id, err := httpx.PathID(r, "id")
	if err != nil {
		return err
	}
	data, err := ReadUpload(w, r)
	if err != nil {
		return err
	}
	name, err := h.photos.Save(data)
	if err != nil {
		return err
	}
	dish, err := h.svc.SetPhoto(r.Context(), id, name)
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, h.version.Present(dish, viewFor(r)))
}
```

**The permission check comes before the upload is read.** `staff` (lesson 13's `RequirePermission(auth.MenuWrite)`) wraps the handler, so a customer is refused before the server reads a single byte of their file. Check who they are first, then accept their bytes.

`SetPhoto` is an `UPDATE dishes SET photo = $2 WHERE id = $1 RETURNING ...` in the store, and `Dish` gets a `Photo string`. v2's presenter sends `"photoUrl": "/photos/<name>"` when there is one (add it to the spec as an optional field). `menu.NewHandler` takes the `*Photos`, built in `run` with `menu.OpenPhotos(getenv("PHOTOS_DIR"))` (`PHOTOS_DIR=./uploads/photos` in `.env`, and `uploads/` in `.gitignore`).

The served photos get `SecurityHeaders` too, so `nosniff` tells the browser to treat each one exactly as the image type `ServeFileFS` says. `immutable` caching is safe because a photo's name never points at different bytes: a new photo is a new name.

Try it:

```bash
curl -s -X POST localhost:8080/v2/menu/1/photo -H "Authorization: Bearer $STAFF" \
  -F "photo=@jollof.jpg"
# {"data":{...,"photoUrl":"/photos/K7Q3...ZQ.jpg"}}

echo '<script>alert(1)</script>' > fake.jpg
curl -s -X POST localhost:8080/v2/menu/1/photo -H "Authorization: Bearer $STAFF" \
  -F "photo=@fake.jpg" | grep -o '"code":"[^"]*"'
# "code":"unsupported-image"
```

`-F "photo=@jollof.jpg"` makes `curl` send a form upload, with the file `jollof.jpg` in the field `photo`.

Two steps further, for later. Real systems **re-encode** every uploaded image (decode it fully and save a fresh copy), which throws away anything hidden inside it and strips the location data phones put in photos. And they store files in **object storage** (Amazon S3, Cloudflare R2, Google Cloud Storage), not on the server's own disk, so every copy of the app sees every photo. When we put the app in containers in lesson 28, the local disk stops being a safe place for anything that must last. `Photos` is the one type that would change.

## Step 7: the boring things that matter
<!-- bite: cce37a6d-8a92-419c-a316-9e0b20a360aa -->

1. **HTTPS everywhere.** Tokens and passwords travel in every request. In production, the proxy handles HTTPS, and `Strict-Transport-Security` keeps browsers on it.
2. **Never log secrets.** No `Authorization` headers, passwords or refresh tokens in logs. Our request logger only logs the method, path, status and time; keep it that way. Lesson 27 adds a `slog` setting that blanks out any field called `password` or `token`, in case someone logs one by accident.
3. **Check dependencies for known holes.** Run:

   ```bash
   go tool govulncheck ./...
   ```

   `govulncheck` is smarter than most tools of its kind: it checks whether your code actually **calls** the broken function, not only whether the package is in `go.mod`, so it rarely cries wolf. Most attacks on small companies use bugs that already have fixes. Lesson 29 runs it on every push.
4. **Commit `go.sum`.** It holds a checksum for every module version you use, so a build anywhere gets exactly the code you tested, and a module that changed after you first downloaded it fails the build instead of quietly running.
5. **Give each part the least power it needs.** The app's database user should not be allowed to drop tables. Lesson 28 does this with a separate user for migrations.

The full chain in `app.New`, outermost first:

```go
return httpx.Chain(httpx.MuxProblems(mux),
	httpx.RequestID,
	httpx.LogRequests(d.Logger),
	httpx.RecoverPanic,
	httpx.SecurityHeaders,
	httpx.CORS(d.CORS),
	httpx.RateLimit(d.GeneralLimit, d.ClientIP),
	auth.Authenticate(d.Tokens),
)
```

Read why each is where it is. Security headers go on **every** response, even errors and 429s, so they come early. CORS answers preflights before the rate limit, so a browser's "may I?" doesn't use up a token; and before `Authenticate`, because a preflight never carries a token. The rate limit comes before `Authenticate`, so a flood of bad tokens is stopped cheaply, before we spend time checking signatures.

## The Go in this lesson
<!-- bite: c8aa810b-1ef3-4976-b87a-61540e650343 -->

1. **Setting headers before `next.ServeHTTP`**: Middleware can only add headers before the handler writes its status. A handler that sets the same header later replaces the middleware's value.
2. **`w.Header().Add("Vary", ...)`** versus **`Set`**: `Add` appends another value, keeping the ones already there; `Set` replaces them all. `Vary` can be set by several middleware, so it uses `Add`.
3. **`rate.NewLimiter(rate.Every(per), burst)`**: A token bucket. `rate.Every(3*time.Minute)` turns "one every 3 minutes" into a rate per second. `Allow()` takes a token or says no; `Tokens()` looks without taking.
4. **A struct holding a mutex and a map**: `Limiters` is the lesson 2 pattern: lock, use the map, unlock with `defer`. A `*rate.Limiter` itself is already safe to share.
5. **`delete(l.buckets, k)` while ranging**: Removing keys from a map during `range` over it is allowed.
6. **`r.Header.Values("X-Forwarded-For")`**: All the values of a header that may appear more than once. `Get` would give only the first.
7. **`net.SplitHostPort`**: Splits `"203.0.113.7:51234"` into host and port, and handles IPv6's `"[2001:db8::1]:51234"` form correctly. Never split on `:` yourself.
8. **`netip.ParseAddr`**, **`addr.Unmap()`** and **`addr.Prefix(64)`**: The modern address type. `Unmap` turns an IPv4 address written in IPv6 form back into plain IPv4; `Prefix(64)` gives the /64 block an IPv6 address belongs to.
9. **Blank imports, `_ "image/png"`**: Import a package only for what it does when it loads. Each image package **registers** its format with `image` as it loads, so `image.DecodeConfig` can recognise it. Without the import, PNGs would be "unknown format".
10. **`r.MultipartReader()`** and **`part.FormName()`**: Reads a form upload as a stream of parts, one at a time, so nothing is accepted before you've looked at it.
11. **`io.LimitReader(part, n+1)`**: Reads at most `n+1` bytes. If you get `n+1`, it was too big. That's the standard trick for "read up to the limit and know if it went over".
12. **`http.DetectContentType(data)`**: The standard library's sniffer. It looks at up to the first 512 bytes and names the type.
13. **`os.OpenRoot(dir)`**, **`root.OpenFile`** and **`root.FS()`** (Go 1.24): A handle on a folder that can't be escaped with `..` or symbolic links. `FS()` gives an `fs.FS` of the same folder for serving.
14. **`os.O_WRONLY|os.O_CREATE|os.O_EXCL`** and **`0o640`**: Flags combined with `|`: write only, create, fail if it exists. `0o640` is the file's permissions written in octal: the owner can read and write, the group can read, everyone else nothing.
15. **`http.ServeFileFS(w, r, fsys, name)`** (Go 1.22): Sends one file from an `fs.FS`, with the right `Content-Type`, `Last-Modified` and range support.
16. **`go tool govulncheck ./...`**: Runs a tool listed in `go.mod`, like lesson 11's oapi-codegen.

## Your project so far
<!-- bite: 6ca4f782-5807-418c-a95c-baeed894706d -->

```text
mama-put/
├── .env                           ← CORS_ORIGINS, TRUSTED_PROXY_HOPS, PHOTOS_DIR
├── .env.example                   ← the same three, with safe examples
├── .gitignore                     ← uploads/
├── go.mod                         ← x/time, x/image; govulncheck as a tool
├── migrations/
│   └── 009_dish_photos.sql        ← NEW: dishes.photo
├── uploads/photos/                ← photos land here (never committed)
├── cmd/
│   └── api/main.go                ← limiters, ClientIP(hops), CORS policy, OpenPhotos, MaxHeaderBytes
└── internal/
    ├── apperr/
    │   └── apperr.go              ← TooLarge kind; RetryAfter on Error
    ├── app/
    │   └── app.go                 ← the full chain; /docs sets its own CSP
    ├── auth/
    │   └── handlers.go            ← login limited by address and by email, failures only
    ├── httpx/
    │   ├── security.go            ← NEW: SecurityHeaders
    │   ├── cors.go                ← NEW: CORS, answers preflights before the mux
    │   ├── ratelimit.go           ← NEW: Limiters (per-key buckets, swept), RateLimit, WriteTooMany
    │   ├── clientip.go            ← NEW: ClientIP(hops), IPv6 grouped by /64
    │   ├── errors.go              ← TooLarge → 413; Retry-After from the error
    │   └── json.go                ← bodies capped at 64 KB
    └── menu/
        ├── photos.go              ← NEW: ReadUpload, Save (sniff, dimensions, random name, os.Root), Serve
        ├── handlers.go            ← POST /v2/menu/{id}/photo, GET /photos/{name}
        ├── postgres.go            ← SetPhoto; photo column
        └── versions.go            ← v2 shows photoUrl
```

## Common mistakes
<!-- bite: 94cd1247-9b5a-4d14-9b68-318b60af6487 -->

1. **Thinking CORS protects the API.** It only stops browsers *reading* answers. Anything that isn't a browser ignores it.
2. **Echoing any `Origin` back.** That allows every website. Check it against the list.
3. **Forgetting preflights.** With Go's mux, an `OPTIONS` request gets 405 unless the CORS middleware answers it first.
4. **Rate-limiting on `RemoteAddr` behind a proxy.** Everyone shares one bucket. Count your proxies and use `ClientIP`.
5. **Trusting the first `X-Forwarded-For` address.** The client wrote it. Trust only the ones your proxies added, from the right.
6. **A map of buckets that's never cleaned.** Memory grows with every address that ever called. Sweep it.
7. **Keying IPv6 on the full address.** One phone has billions. Group by /64.
8. **Believing the upload's name or `Content-Type`.** Sniff the bytes; choose the name.
9. **Decoding a whole image to check it.** A decompression bomb takes all your memory. Check the dimensions with `DecodeConfig` first.
10. **`http.FileServer` on an upload folder.** It lists the folder's files. Serve one checked name at a time.
11. **Reading the upload before checking permission.** Put the guard on the route, so a refused caller's bytes are never read.
12. **Turning the security policy off for the whole API because one HTML page needs a looser one.** Loosen it on that page only.

## Check your understanding
<!-- bite: 490cd64e-f5f5-489d-89a1-2b7ee5f07a7d -->

1. A script on `evil.example` calls `GET /v2/orders` in Ada's browser, with no token. Our CORS doesn't list `evil.example`. Does the request reach our handler? What does the script see? What actually protects Ada's orders?
2. Our app runs behind one load balancer with `TRUSTED_PROXY_HOPS=0`. What goes wrong? And with `TRUSTED_PROXY_HOPS=2`?
3. Why does the login limiter only take a token when the password was wrong?
4. Someone uploads `menu.png`: a real, valid PNG of 300 bytes that says it's 60,000 by 60,000 pixels. Which line stops it, and what would happen without that line?
5. `Save` makes its own random names, so why use `os.Root` as well?
6. Why does `CORS` come before `RateLimit` in the chain, and why does `RateLimit` come before `Authenticate`?

<details>
<summary>Answers, after your attempt</summary>

1. Yes, it reaches the handler: CORS never stops a request arriving. With no token, `RequireUser` answers 401. Even if it had worked, the browser would hide the answer from the script, because there's no `Access-Control-Allow-Origin` for `evil.example`. But what really protects the orders is that the token is in a header the page can't add, and that `GET /v2/orders` needs a login and is scoped to the caller. CORS is a second wall for browsers, not the main one.
2. With 0, every request seems to come from the load balancer, so all customers share one bucket, and a busy minute gets everyone 429s. With 2, we take the second address from the right, which is one the **client** wrote, so an attacker can fake their address and get a fresh bucket each time.
3. So that Ada's own successful logins never count against her, and so the limit measures exactly what it's there to stop: wrong guesses.
4. The `cfg.Width > maxPhotoPixels` check, after `image.DecodeConfig` reads only the header. Without it, anything that later opens the image fully (a thumbnail maker, the re-encoding step) would need about 14 GB of memory for its pixels, and the server would crash or be killed.
5. Defence in depth. Today the names are safe because we make them. If a later change ever lets a client influence the name, or a symbolic link appears in the folder, `os.Root` still refuses to touch anything outside it. Two locks, so one mistake isn't a breach.
6. A browser's preflight carries no token and shouldn't cost the user a rate-limit token, so CORS answers it first. And checking a rate limit is a map lookup, far cheaper than checking a JWT's signature, so a flood of bad tokens is turned away before we spend effort on each one.

</details>

## Practice
<!-- bite: d93d4abe-4ecc-47f8-a209-597942b7fc32 -->

1. Finish the `Retry-After` work from step 3: a `RetryAfter time.Duration` field on `apperr.Error`, `WriteError` setting the header when it's there, and `tooManyLogins`. Check with `curl -i` after six wrong logins.
2. Write `TestClientIP` as a table test: no proxy; one proxy with a client-written fake address on the left; two proxies; an IPv6 address grouped into its /64; and a `RemoteAddr` with no port.
3. Write `TestCORS` with `httptest`: an allowed origin gets `Access-Control-Allow-Origin`; an unknown one doesn't; a preflight gets 204 and never reaches the mux; and every response has `Vary: Origin`.
4. Re-encode photos: decode JPEGs and PNGs fully with `image.Decode` (after the dimension check), and save a fresh copy with `jpeg.Encode` at quality 85. Compare the sizes before and after, and notice that a phone photo's location data is gone.
5. Add `DELETE /v2/menu/{id}/photo`, which clears the column and removes the file with `root.Remove(name)`.

**Done when** `curl -sI localhost:8080/v2/menu` shows the security headers; the kitchen dashboard's origin gets CORS headers and others don't; the seventh wrong login in a row gets 429 with `Retry-After`; a fake photo gets `unsupported-image`; `go tool govulncheck ./...` reports no vulnerabilities your code calls; and `make test` passes.

## Before moving on
<!-- bite: 840ab09b-2573-4176-bc7a-d06004351c69 -->

Mama Put API is now much harder to abuse. Browsers get the safe rules, other websites can't read our answers, guessing passwords is hopelessly slow, the real client address can't be faked, nothing too big or too slow gets in, and photos are checked down to their pixels and kept in a folder they can't escape.

One danger is left from the real world, and it's not an attacker at all. Ada taps "Pay" on a slow network. Nothing seems to happen, so she taps again. Or her phone retries by itself. Did she just order, and pay, twice? That's idempotency, the next lesson.

## Related
<!-- bite: b0cd39df-160b-49db-89f7-b7d0624c3734 -->

- [[backend/frameworks/net-http/04-who-can-do-what/031-idempotency-1|Next: Idempotency]]
- [[backend/frameworks/express/04-who-can-do-what/029-security-1|The same lesson in Express]] — helmet, cors, express-rate-limit and multer
- [[cybersecurity/index|Cybersecurity]] — the attacks behind each defence
- [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Lesson 6]] — where the body limit started

## About this lesson
<!-- bite: cc5a92be-8b89-41b5-a3db-2ea51ec54b11 -->

**Level:** Intermediate → Advanced. Lesson 14 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later (`os.Root`, `crypto/rand.Text`), with `golang.org/x/time/rate`, `golang.org/x/image/webp` and govulncheck. Covers hand-written security headers and CORS (including preflights before the mux), per-key token buckets with sweeping, failure-only login limits by address and by email, trusting a fixed number of proxies in `X-Forwarded-For`, IPv6 grouping, body and header limits, and safe uploads: streaming multipart, magic-byte sniffing, dimension checks against decompression bombs, random names and `os.Root`.

Split from the old lesson *Security* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/net-http/04-who-can-do-what/029-security-1|Security 1: Headers, CORS and Rate Limits]].
