---
id: 2b218d5d-dbfb-44e1-81ae-f387517cf41e
---

# Security 1: Headers, CORS and Rate Limits

**Security, for a backend, is making every way in as hard to abuse as you can: telling browsers the safe rules, limiting how fast anyone can knock, refusing anything too big or too slow, and trusting nothing a client sends, not even a file's name.** Authentication and authorization (lessons 12 and 13) decide who may do what. This lesson is about everything around them: the attacks that don't need a password at all.

## Before you start
<!-- bite: 0ce520f2-d773-4653-ba01-63e2938613e0 -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/027-authorization-1|lesson 13]], so logins, roles and ownership checks all work.
2. Met the `http.Server` timeouts from [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|lesson 1]] and `MaxBytesReader` from [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|lesson 6]].

After this lesson you will be able to:

1. Send security headers, and explain what each one protects against.
2. Write CORS by hand, and explain what it does and what it doesn't.
3. Rate-limit with `golang.org/x/time/rate`: a general limit for everyone, and a strict one for logging in.
4. Find the real client address behind a proxy without letting clients fake it.
5. Accept dish photos safely: size, real type, image dimensions, and a file name we choose, written inside a folder they can't escape.

## Where we stopped
<!-- bite: ba3ae5bf-f805-4543-ba7a-96d4b00de9f8 -->

Lesson 13 ended with three attacks we haven't stopped:

1. **Password guessing.** Nothing stops someone trying 10,000 passwords against `ada@example.com`.
2. **Other websites calling our API.** A page on `evil.example` runs JavaScript in Ada's browser. Can it call our API as her?
3. **Uploads.** Mama wants a photo for each dish. A "photo" could be 2 GB, or an HTML page, or a tiny file that unpacks into a picture the size of a football field.

Some we already handle, from earlier lessons: request bodies are capped at 1 MB (lesson 6), and the server has timeouts, so a client that dribbles in one byte a minute is cut off (lesson 1). This lesson adds the rest, and tightens those.

## Think of it like this
<!-- bite: 2903d779-aaff-4a8f-bdf4-d7ca5e68ded7 -->

Mama Put's stand is now on a busy road, not in a quiet street. So she does what any sensible seller on a busy road does:

1. She puts up clear **signs**: "No smoking near the pots. Pay before you eat." (Security headers tell browsers the rules.)
2. She only takes **phone orders from numbers she knows**: her own shop's line and her sister's. (CORS.)
3. If one person asks for "just one more taste" fifty times, she stops serving them for a while. (Rate limiting.)
4. When a supplier brings a sack "of rice", she opens it and looks, and she doesn't accept sacks bigger than her store. (Upload checks.)
5. If someone stands at the counter for ten minutes saying nothing, she serves the next person. (Timeouts.)

**Where the picture stops working.** Mama can *see* a troublemaker. A server only sees requests, often thousands a second, and attackers change addresses. Each defence makes attacks slower and more expensive; none makes them impossible. That's why there are several, in layers.

## Terms used in this lesson
<!-- bite: 14c4ea3f-bed0-4432-896f-233b34648e93 -->

1. **Security header**: This is a response header that tells the browser how to treat our content safely, like "never guess this file's type" or "only ever talk to me over HTTPS".
2. **Origin**: This is a website's scheme, domain and port together, like `https://kitchen.mamaput.example`. Two pages have the same origin only if all three match.
3. **CORS**: This stands for **cross-origin resource sharing**. Browsers stop a page from one origin reading responses from another origin, unless that other server says it's allowed. CORS is how our server says so.
4. **Preflight**: This is the `OPTIONS` request a browser sends before some cross-origin requests, asking "may I send this?".
5. **Rate limiting**: This is capping how many requests one caller can make in a time, and answering **429 Too Many Requests** past the cap.
6. **Token bucket**: This is the way `x/time/rate` counts. Each caller has a bucket of tokens that refills at a steady rate; each request takes one; an empty bucket means "wait".
7. **Brute force**: This is guessing, again and again, until something works, like trying passwords one after another.
8. **Reverse proxy**: This is a server in front of ours, like nginx or a cloud load balancer, that receives requests from the internet and passes them on. It changes who our app thinks the caller is.
9. **Magic bytes**: These are the first few bytes of a file, which say what kind of file it really is. A JPEG always starts with `FF D8 FF`, whatever its name says.
10. **Path traversal**: This is an attack where a file name like `../../cmd/api/main.go` escapes the folder it was meant to stay in.

## What to install
<!-- bite: 411251db-ff7f-4d6b-9b16-376df2cb0cd1 -->

Go's standard library already has most of what this lesson needs: there's no helmet or cors package to add, because the code is short enough to write and read yourself. Two packages from the Go team fill the gaps: a rate limiter, and a WebP image reader (the standard library reads JPEG and PNG, but not WebP).

```bash
go get golang.org/x/time/rate
go get golang.org/x/image
```

And `govulncheck`, the Go team's tool for finding known security holes in your dependencies, as a tool in `go.mod`, the way lesson 11 added oapi-codegen:

```bash
go get -tool golang.org/x/vuln/cmd/govulncheck@latest
```

## Step 1: security headers
<!-- bite: d1eb20d8-78a9-485b-840e-f3f636d58f48 -->

In Express, the `helmet` package sets a dozen headers at once. In Go, it's a middleware you write, and it's short. `internal/httpx/security.go`:

```go
package httpx

import "net/http"

// apiCSP is for JSON: nothing on our responses should ever run or load anything.
const apiCSP = "default-src 'none'; frame-ancestors 'none'"

func SecurityHeaders(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		h := w.Header()
		h.Set("X-Content-Type-Options", "nosniff")
		h.Set("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
		h.Set("Content-Security-Policy", apiCSP)
		h.Set("X-Frame-Options", "DENY")
		h.Set("Referrer-Policy", "no-referrer")
		h.Set("Cross-Origin-Resource-Policy", "same-site")
		next.ServeHTTP(w, r)
	})
}
```

The headers are set **before** `next` runs, because once a handler writes its status, headers can't change (lesson 1). A handler that needs a different value just sets its own, which replaces ours. That's exactly what the docs page does, below.

What each one says to the browser:

1. **`X-Content-Type-Options: nosniff`**: "Don't guess what this is; believe my `Content-Type`." Without it, a browser might decide an uploaded "image" is really HTML, and run the script inside it.
2. **`Strict-Transport-Security`**: "For the next year, only ever talk to me over HTTPS." After one visit, the browser refuses plain HTTP, so nobody on the café Wi-Fi can read tokens off the wire. It only counts when it arrives over HTTPS, so it's harmless on `localhost`.
3. **`Content-Security-Policy`**: "Only run scripts and load things from these places." For JSON, the answer is "nowhere": `default-src 'none'`. It matters most for HTML pages.
4. **`X-Frame-Options: DENY`** and **`frame-ancestors 'none'`**: "Don't let other sites put me in a frame." This stops **clickjacking**, where your page is hidden under someone else's button. The first is for old browsers, the second for new ones.
5. **`Referrer-Policy: no-referrer`**: "When someone follows a link from my page, don't tell the other site where they came from." URLs can carry IDs or cursors that are nobody else's business.
6. **`Cross-Origin-Resource-Policy: same-site`**: "Other websites may not embed my responses", so a page elsewhere can't use our photos or JSON as if they were its own.

Notice what's **not** there. Express adds `X-Powered-By: Express` to every response, and step one of helmet is removing it. Go's server never sends one, nor a `Server` header with its version. There's nothing to take away.

**The docs page is HTML**, and it loads Swagger UI from a CDN (lesson 11). Under `default-src 'none'`, the browser would refuse the script and show a blank page. So the docs handler sets its own, looser policy, naming exactly what it needs:

```go
const docsCSP = "default-src 'none'; " +
	"script-src https://cdn.jsdelivr.net 'unsafe-inline'; " +
	"style-src https://cdn.jsdelivr.net; " +
	"img-src 'self' data:; " +
	"connect-src 'self'; " +
	"frame-ancestors 'none'"

mux.HandleFunc("GET /docs", func(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Security-Policy", docsCSP)
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	w.Write(docsPage)
})
```

`'unsafe-inline'` is needed because the page has one small `<script>` block of its own. It's acceptable on a page with no user content. Loosen the policy for the one page that needs it, never for the whole API.

## Step 2: CORS, and what it isn't
<!-- bite: de753031-ab1d-4dca-9786-8ce53317bd05 -->

First, the most important sentence about CORS: **CORS is not a lock on your API.** It only affects JavaScript running in a **browser**. `curl`, a phone app, Postman and an attacker's script ignore it entirely. Every real protection (authentication, authorization, rate limits) must work without it.

So what *is* it for? Browsers have a rule called the **same-origin policy**: a page from `evil.example` can *send* requests to `api.mamaput.example`, but it can't *read* the responses, unless our server says that origin is allowed. That protects Ada: if she's logged in to a Mama Put website, a random site she visits can't quietly read her orders through her browser.

Mama Put's phone app isn't a browser, so it needs no CORS at all. But the kitchen has a web dashboard at `https://kitchen.mamaput.example`, and that one does. `internal/httpx/cors.go`:

```go
package httpx

import (
	"net/http"
	"slices"
	"strings"
)

type CORSPolicy struct {
	Origins []string // exact origins, like "https://kitchen.mamaput.example"
}

var (
	corsMethods = "GET, POST, PATCH, DELETE"
	corsHeaders = "Authorization, Content-Type, Idempotency-Key, Api-Version"
	corsExpose  = "X-Request-Id, Deprecation, Sunset, Link, Retry-After"
)

func CORS(p CORSPolicy) func(http.Handler) http.Handler {
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			w.Header().Add("Vary", "Origin")
			origin := r.Header.Get("Origin")
			allowed := origin != "" && slices.Contains(p.Origins, origin)

			if allowed {
				w.Header().Set("Access-Control-Allow-Origin", origin)
				w.Header().Set("Access-Control-Expose-Headers", corsExpose)
			}

			// A preflight: answer it here. The mux would answer 405, since no route has OPTIONS.
			if r.Method == http.MethodOptions && r.Header.Get("Access-Control-Request-Method") != "" {
				w.Header().Add("Vary", "Access-Control-Request-Method, Access-Control-Request-Headers")
				if allowed {
					w.Header().Set("Access-Control-Allow-Methods", corsMethods)
					w.Header().Set("Access-Control-Allow-Headers", corsHeaders)
					w.Header().Set("Access-Control-Max-Age", "600")
				}
				w.WriteHeader(http.StatusNoContent)
				return
			}
			next.ServeHTTP(w, r)
		})
	}
}

func originsFrom(list string) []string { return strings.Fields(strings.ReplaceAll(list, ",", " ")) }
```

Read it as the browser's conversation:

1. **No `Origin` header**: the request isn't from a browser page on another site. It's `curl`, the phone app, or a page on our own origin. CORS doesn't apply; the request carries on to the normal checks.
2. **An origin on the list**: we answer with `Access-Control-Allow-Origin` set to **that exact origin**, so the browser lets that page's JavaScript read the response. `Expose-Headers` lets it read the request ID and the deprecation headers too; by default, browser code can see only a handful of response headers.
3. **An origin not on the list**: we add nothing. The request still runs (CORS never stops a request reaching you; that's authorization's job), but the browser hides the response from the page.
4. **A preflight**: before a request with `Authorization` or a JSON body, the browser asks first with `OPTIONS`. We answer with which methods and headers are allowed, and `Max-Age: 600` lets the browser remember the answer for 10 minutes instead of asking before every request.

Two Go details:

1. **The preflight must be answered before the mux.** Our routes are `POST /v2/orders`, `GET /v2/menu` and so on. An `OPTIONS` request matches none of them, so Go 1.22's mux would answer **405 Method Not Allowed**, and the browser would give up. That's why `CORS` is a middleware in the chain, outside the mux, and returns without calling `next` for preflights.
2. **`Vary: Origin`**: The answer now depends on the `Origin` header, so caches must keep a separate copy per origin. Without it, a cache could hand the kitchen's "allowed" answer to `evil.example`. It's the same reason as `Vary` in lesson 10's header versioning.

Never answer `Access-Control-Allow-Origin: *` on an API that uses logins. And never **echo back** whatever `Origin` arrives without checking it against the list; that's `*` with extra steps.

(There's a well-used package, `github.com/rs/cors`, that does all this with more options. Our version is small enough to read in a minute, and you now know what any CORS package is doing inside.)

The allowed origins come from settings, since staging and production have different websites. In `.env`:

```text
CORS_ORIGINS=http://localhost:5173
```

and in `run`, `httpx.CORSPolicy{Origins: originsFrom(getenv("CORS_ORIGINS"))}` goes into `app.Deps`. (Move `originsFrom` next to `run` if you prefer; lesson 28 gathers every setting into one validated config.)

**What about CSRF?** **Cross-site request forgery** tricks a browser into *sending* a request that rides on the cookies it already has. It's the big danger for cookie sessions. Our API doesn't use cookies: the token is in a header that the app adds itself, and a page on another site can't make Ada's browser add it. So CSRF doesn't reach us. If you ever move to cookie sessions, Go 1.25 added `http.NewCrossOriginProtection()`, a middleware that refuses cross-site form posts using headers that modern browsers send.

## Step 3: rate limiting
<!-- bite: 217c4374-5d8d-4996-a7c6-4bb8d0981118 -->

Two limits, for two different dangers: a **general limit** so one caller can't flood the API, and a **strict login limit** so password guessing becomes hopeless.

`x/time/rate` gives us one bucket: `rate.NewLimiter(r, b)` makes a bucket that holds `b` tokens and refills at `r` tokens a second. `lim.Allow()` takes a token if there is one and says yes, or says no. But we need one bucket **per caller**, so we keep a map of them. `internal/httpx/ratelimit.go`:

```go
package httpx

import (
	"net/http"
	"strconv"
	"sync"
	"time"

	"golang.org/x/time/rate"

	"mamaput/internal/apperr"
)

// Limiters keeps one token bucket per key (an address, an email).
type Limiters struct {
	mu        sync.Mutex
	every     rate.Limit
	burst     int
	buckets   map[string]*bucket
	lastSweep time.Time
}

type bucket struct {
	lim      *rate.Limiter
	lastSeen time.Time
}

// NewLimiters allows burst requests at once, then one every `per`.
func NewLimiters(burst int, per time.Duration) *Limiters {
	return &Limiters{every: rate.Every(per), burst: burst, buckets: map[string]*bucket{}}
}

func (l *Limiters) For(key string) *rate.Limiter {
	l.mu.Lock()
	defer l.mu.Unlock()

	now := time.Now()
	if now.Sub(l.lastSweep) > time.Minute {
		for k, b := range l.buckets {
			if now.Sub(b.lastSeen) > 30*time.Minute {
				delete(l.buckets, k)
			}
		}
		l.lastSweep = now
	}

	b, ok := l.buckets[key]
	if !ok {
		b = &bucket{lim: rate.NewLimiter(l.every, l.burst)}
		l.buckets[key] = b
	}
	b.lastSeen = now
	return b.lim
}

// RetryAfter is how long until one more request is allowed.
func (l *Limiters) RetryAfter() time.Duration {
	return time.Duration(float64(time.Second) / float64(l.every))
}

var ErrTooManyRequests = apperr.New(apperr.TooManyRequests, "too-many-requests",
	"You're sending requests too quickly. Wait a little and try again.")

func WriteTooMany(w http.ResponseWriter, r *http.Request, wait time.Duration) {
	w.Header().Set("Retry-After", strconv.Itoa(int(wait.Seconds()+0.999)))
	WriteError(w, r, ErrTooManyRequests)
}

// RateLimit is the general limit, per client address.
func RateLimit(l *Limiters, clientIP func(*http.Request) string) func(http.Handler) http.Handler {
	return func(next http.Handler) http.Handler {
		return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			if !l.For(clientIP(r)).Allow() {
				WriteTooMany(w, r, l.RetryAfter())
				return
			}
			next.ServeHTTP(w, r)
		})
	}
}
```

Three things in there are easy to get wrong:

1. **The map is shared by every request's goroutine**, so `For` locks it. Each `rate.Limiter` is safe to use from many goroutines by itself; it's only our map that needs the mutex. Lesson 2's rule: shared data needs a lock.
2. **The map would grow for ever.** Every new address adds a bucket. An attacker sending from a million addresses would fill our memory with buckets. So once a minute, `For` sweeps out buckets nobody has used for 30 minutes. A bucket left alone that long is full again anyway, so forgetting it loses nothing.
3. **`Retry-After`** tells a well-behaved client how many seconds to wait. Good clients slow down by themselves; the phone team's HTTP library reads it.

In `run`, the general limit allows a burst of 60, then one more a second, per address:

```go
general := httpx.NewLimiters(60, time.Second)
```

**The login limit is different**, in two ways. It should count only **failed** logins, so Ada isn't locked out by her own good ones. And it must key on two things: the address, and the **email** being tried. Attackers spread guesses across thousands of addresses, so a per-address limit alone gives them 5 guesses per address per account; a per-email limit caps the guesses on Ada's account, however many addresses they use.

In `internal/auth/handlers.go`, the `Handler` gets two `*httpx.Limiters` and the client-address function, and `login` becomes:

```go
func (h *Handler) login(w http.ResponseWriter, r *http.Request) error {
	in, err := httpx.Decode[Login](w, r)
	if err != nil {
		return err
	}
	byIP := h.loginByIP.For(h.clientIP(r))
	byEmail := h.loginByEmail.For(normalEmail(in.Email))
	if byIP.Tokens() < 1 || byEmail.Tokens() < 1 {
		return tooManyLogins(h.loginByEmail.RetryAfter())
	}

	s, err := h.svc.Login(r.Context(), in)
	if errors.Is(err, ErrWrongLogin) {
		byIP.Allow() // only failures use up a token
		byEmail.Allow()
	}
	if err != nil {
		return err
	}
	return httpx.WriteData(w, http.StatusOK, presentSession(s))
}
```

`Tokens()` looks into the bucket without taking anything. We take a token only when the password was wrong. With both limiters made by `httpx.NewLimiters(5, 3*time.Minute)`, that's 5 wrong tries straight away, then one more every 3 minutes: about 480 guesses a day on any one account. Against a 10-character password, that's nothing.

`tooManyLogins` returns an error, so it fits the handler pattern. The `Retry-After` header needs setting too; give `apperr.Error` a `RetryAfter time.Duration` field, and have `WriteError` set the header when it's there. Write both; the practice checks them.

(Returning 429 when the *email's* bucket is empty also means an attacker can lock Ada out of logging in, by failing on purpose. That's the trade every login limit makes. The 3-minute refill keeps the lockout short, and Ada still has her refresh token, so her phone stays logged in.)

**These buckets live in this app's memory.** Run two copies of the app and each counts separately, so the real limit is double; restart, and the counts reset. That's fine for now. In lesson 19, with Redis running, the limits move to a shared store.

## Step 4: who is the client, really?
<!-- bite: 1a2c7362-4640-4173-bd4d-9acf72552749 -->

Every limit above is keyed on "the client's address". Getting that right is harder than it looks.

`r.RemoteAddr` is the address of whatever opened the TCP connection to us, as `"ip:port"`. On your laptop, that's the client. In production, there's almost always a **reverse proxy** in front (nginx, a cloud load balancer), and then `RemoteAddr` is the **proxy**, for every request. Key the limits on that, and *everyone shares one bucket*: one busy minute locks out every customer.

The proxy writes the real address in the `X-Forwarded-For` header. But here's the trap: **the client can send `X-Forwarded-For` too.** If we believe the first address in it, an attacker sends a fresh fake one with every request, and gets a fresh bucket every time. The limits become useless.

The safe rule: each proxy **adds** the address it saw to the **end** of the list. So only the entries added by proxies *we* run can be trusted, and we know how many of those there are. `internal/httpx/clientip.go`:

```go
package httpx

import (
	"net"
	"net/http"
	"net/netip"
	"strings"
)

// ClientIP returns a function that finds the caller's address, trusting
// exactly `hops` proxies in front of us (0 on your laptop).
func ClientIP(hops int) func(*http.Request) string {
	return func(r *http.Request) string {
		ip := remoteIP(r)
		if hops > 0 {
			var all []string
			for _, h := range r.Header.Values("X-Forwarded-For") {
				for _, part := range strings.Split(h, ",") {
					all = append(all, strings.TrimSpace(part))
				}
			}
			if len(all) >= hops {
				ip = all[len(all)-hops]
			}
		}
		return limitKey(ip)
	}
}

func remoteIP(r *http.Request) string {
	host, _, err := net.SplitHostPort(r.RemoteAddr)
	if err != nil {
		return r.RemoteAddr
	}
	return host
}

// limitKey groups IPv6 addresses by their /64, which usually means one household or phone.
func limitKey(ip string) string {
	addr, err := netip.ParseAddr(ip)
	if err != nil {
		return "unknown"
	}
	if addr.Is4() || addr.Is4In6() {
		return addr.Unmap().String()
	}
	prefix, _ := addr.Prefix(64)
	return prefix.String()
}
```

With one proxy (`hops` = 1), we take the **last** address in the list, the one our proxy added: the address it actually saw. Anything the client wrote is further to the left, and ignored. With two proxies, the second from the end, and so on.

**IPv6** needs one more thought. A single phone or home internet connection is usually given a whole block of IPv6 addresses (a "/64", which is 18 billion billion of them), and can pick a new one whenever it likes. Keying on the full address would give an attacker a fresh bucket per request, all from one phone. So we key IPv6 on the /64 block. `netip` is the modern standard-library package for addresses: small, fast values that can be compared and used as map keys.

`hops` comes from settings, because it depends on where the app runs:

```text
TRUSTED_PROXY_HOPS=0
```

Zero on your laptop. On a server behind one load balancer, 1. Get it wrong in the "too trusting" direction (2 when there's 1), and clients can fake their address again. Get it wrong in the other direction (0 when there's 1), and everyone shares the proxy's bucket. Count your proxies; it's a setting worth writing a comment next to.

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/030-security-2|Security 2: Limits, Uploads and the Boring Things]].

## About this lesson
<!-- bite: 642c1ded-e243-4553-a3c1-9e0a1fac868f -->

Part 1 of 2 of the old lesson *Security*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/04-who-can-do-what/030-security-2|Security 2: Limits, Uploads and the Boring Things]] until it is brought to the standard.
