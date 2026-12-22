---
id: 58bbb3ac-9d12-4201-a419-d839ea587bb5
---

# Security 1: Headers, CORS and Rate Limits

**Security for a backend means standing up to callers who are trying to break it: response headers tell browsers how to treat our answers, CORS says which other websites' pages may read them, and rate limits stop any one caller from guessing or flooding.**

## Before you start
<!-- bite: 5a30a4ec-b602-42f7-a5fb-d678a8eb2ed0 -->

You should have ownership checks, the admin route and the route audit from [[backend/frameworks/aspnet-core/04-who-can-do-what/031-authorization-2|031 — Authorization 2]], with $57$ files, migrations $001$–$008$ and the pin at $38$.

After this lesson you will be able to:

1. Add security headers from a small middleware of your own, and HSTS from ASP.NET's.
2. Explain what CORS does and doesn't do, and allow exactly the kitchen dashboard with ASP.NET's CORS middleware.
3. Add a general per-address rate limit with ASP.NET's rate limiter, and a per-email login guard that only counts failures.

## What security means here
<!-- bite: 77b9e9d2-220e-4af2-aa25-28b190371c41 -->

So far we assumed the caller was our own app. Out on the internet, people guess passwords, flood servers and call APIs from other websites. So what does an ASP.NET API do to stand up to callers who are trying to break it? Authorization 2 left four attacks open: **password guessing** (argon2id slows each guess but never says stop), **other websites** reading our API from Ada's browser, **floods** of a thousand requests a second, and **browsers guessing** that our JSON is HTML and running it.

This is part $1$ of $2$. Here we add security headers, CORS and rate limits. Part $2$ adds size limits and timeouts, safe photo uploads, and the boring habits that matter most.

## Think of it like this
<!-- bite: 3d01e816-96dc-43a6-9c77-de664670c90f -->

Mama Put's stand is on a busy road now, not a quiet street. So she does what any sensible seller on a busy road does:

1. She puts up clear **signs**: "No smoking near the pots." Security headers tell browsers the rules.
2. She only takes **phone orders from numbers she knows**: her own shop's line and her sister's. That is CORS.
3. If one person asks for "just one more taste" fifty times, she stops serving them for a while. That is rate limiting.

**Where the picture stops working.** Mama can *see* a troublemaker. A server only sees requests, often thousands a second, and attackers change addresses. Each defence makes attacks slower and dearer. None makes them impossible. That is why there are several, in layers.

## Terms used in this lesson
<!-- bite: 7ada0a9f-b493-4b80-82ed-8120dc437e04 -->

1. **Security header**: This is a response header that tells the browser how to treat our answer safely, like "never guess this file's type".
2. **Origin**: This is a website's scheme, domain and port together, like `https://kitchen.mamaput.example`. Two pages share an origin only if all three match.
3. **CORS**: This stands for **cross-origin resource sharing**. Browsers stop a page from one origin reading answers from another, unless that other server says it's allowed. CORS is how our server says so.
4. **Token bucket**: This is a bucket holding up to a fixed number of tokens, refilled on a timer. Each request takes one. An empty bucket answers **429 Too Many Requests** until it refills.
5. **Partition**: This is ASP.NET's word for "one bucket per key", such as one per address or one per email.
6. **Reverse proxy**: This is a server in front of ours, like nginx or a cloud load balancer. It changes who our app thinks the caller is.

## Step 1: security headers
<!-- bite: 6e24fe71-efa6-4c9a-81a2-421bbaf6369b -->

Express reaches for a package called helmet. ASP.NET has no helmet, but it ships one piece: **HSTS**, "only ever talk to me over HTTPS", in `UseHsts`. The rest is three headers, so we write a small middleware. `Shared/SecurityHeaders.cs`:

```csharp
namespace MamaPutApi.Shared;

public static class SecurityHeaders
{
    public static IApplicationBuilder UseSecurityHeaders(this IApplicationBuilder app) =>
        app.Use(async (context, next) =>
        {
            context.Response.OnStarting(() =>
            {
                var headers = context.Response.Headers;
                headers["X-Content-Type-Options"] = "nosniff";  // believe our Content-Type, never guess
                headers["X-Frame-Options"] = "DENY";            // no other site may frame us
                headers["Referrer-Policy"] = "no-referrer";     // don't tell the next site where we were
                if (context.Request.Path.StartsWithSegments("/auth"))
                    headers.CacheControl = "no-store";          // tokens never sit in a shared cache
                return Task.CompletedTask;
            });
            await next(context);
        });
}
```

Why `OnStarting`, and not set the headers before `next`? When a handler throws, the exception handler **clears the response**, headers and all, before writing our problem. A callback registered with `OnStarting` runs just before the first byte goes out, so the headers land on error answers too.

`nosniff` matters most: without it, a browser might decide an uploaded "image" is really HTML and run it. `no-store` is only on `/auth`, because the menu is public and fine to cache. Left out on purpose: a blanket `Content-Security-Policy`. For a JSON API it adds little, and a strict one would blank the Swagger UI. If you add one, scope it to the docs route.

## Step 2: CORS, and what it isn't
<!-- bite: db6e96ba-1d8d-4156-a666-8c05bbfc7103 -->

The most important sentence about CORS: **CORS is not a lock on your API.** It only affects JavaScript running in a **browser**. `curl`, a phone app and an attacker's script ignore it. Authentication, authorization and rate limits must all work without it.

So what *is* it for? Browsers have a rule called the **same-origin policy**. A page from `evil.example` can *send* requests to `api.mamaput.example`, but it can't *read* the answers unless our server says that origin is allowed. That protects Ada: a random site she visits can't quietly read her orders through her browser.

Mama Put's phone app isn't a browser, so it needs no CORS. But the kitchen has a web dashboard at `https://kitchen.mamaput.example`, and that one does. ASP.NET ships CORS, so no package is needed. `Shared/SecuritySetup.cs` starts with it:

```csharp
public static IServiceCollection AddMamaPutSecurity(
    this IServiceCollection services, IConfiguration config)
{
    services.AddCors(o => o.AddDefaultPolicy(p => p
        .WithOrigins(config.GetSection("AllowedOrigins").Get<string[]>() ?? [])
        .WithMethods("GET", "POST", "PATCH", "DELETE")
        .WithHeaders("Authorization", "Content-Type", "Api-Version", "Idempotency-Key")
        .WithExposedHeaders("X-Request-Id", "Deprecation", "Sunset", "Retry-After")
        .SetPreflightMaxAge(TimeSpan.FromMinutes(10))));
    // ... the rate limiter, in step 3
    return services;
}
```

`appsettings.json` gains `"AllowedOrigins": ["https://kitchen.mamaput.example"]`. Staging and production set their own with `AllowedOrigins__0`, the double-underscore way `Jwt__Secret` already uses.

## Step 2, continued: reading the CORS policy
<!-- bite: 000fe424-508f-4f8f-b227-57962e7786ad -->

1. **`WithOrigins`**: an allow-list. A request with no `Origin` header is not from a browser page, so CORS doesn't apply and the normal checks run. A page from an origin not on the list gets no CORS headers, so its JavaScript can't read the answer.
2. **`WithHeaders`**: the request headers a page may send. `Authorization` carries tokens. `Idempotency-Key` is for the idempotency lessons ahead.
3. **`WithExposedHeaders`**: by default, browser code can read only a few response headers. We let the dashboard read the request ID, the deprecation headers and `Retry-After`.
4. **`SetPreflightMaxAge`**: before a request with `Authorization`, the browser sends an `OPTIONS` **preflight** asking "may I?". This lets it remember the answer for $10$ minutes instead of asking every time.

Never use `AllowAnyOrigin()` here. It would tell every website on earth that its pages may read this API, the opposite of an allow-list. We use bearer tokens, not cookies, so we never need `AllowCredentials()` either.

`UseCors()` goes after `UseRouting()` and before `UseAuthentication()`. A preflight carries no token, so CORS must answer it before authorization could refuse it.

## Seeing what CORS does
<!-- bite: 375a96f9-9538-4708-a29f-1ea38f92b485 -->

Three callers, one API. Only browser pages are affected.

![What CORS does and does not do: a page on evil.example can send a request from Ada's browser, but the browser hides the answer because our server does not list that origin; the kitchen dashboard's origin is listed, so its page can read the answer; the phone app and curl never ask about CORS, so only authentication and authorization decide for them.](../../../images/aspnet7-cors.svg)

## Step 3: a general limit, from ASP.NET's limiter
<!-- bite: 75052e83-d12a-4430-bc76-d527072c3636 -->

Two limits, for two dangers. Spring Boot's sibling hand-wrote a token bucket, because Spring ships none. **ASP.NET ships a rate limiter**, with token buckets and one bucket per key, so we use it: the framework's own library, on the subject's standing rule. The rest of `AddMamaPutSecurity`:

```csharp
services.AddRateLimiter(o =>
{
    o.GlobalLimiter = PartitionedRateLimiter.Create<HttpContext, string>(context =>
        RateLimitPartition.GetTokenBucketLimiter(
            context.Connection.RemoteIpAddress?.ToString() ?? "unknown",
            _ => new TokenBucketRateLimiterOptions
            {
                TokenLimit = 600,
                TokensPerPeriod = 40,
                ReplenishmentPeriod = TimeSpan.FromMinutes(1),
                QueueLimit = 0,
            }));
    o.OnRejected = (rejected, ct) =>
    {
        var known = rejected.Lease.TryGetMetadata(MetadataName.RetryAfter, out TimeSpan wait);
        return new ValueTask(AppExceptionHandler.WriteAsync(rejected.HttpContext,
            new AppError(AppErrorKind.TooManyRequests, "too-many-requests",
                "You're sending requests too quickly. Wait a little and try again.")
            { RetryAfter = known ? wait : null }, ct));
    };
});
```

Each address gets a bucket of $600$, refilled $40$ a minute. A phone app browsing the menu never meets it. A flood does, within seconds. `QueueLimit = 0` means "refuse now", never "make them wait in a queue".

## Step 3, continued: one new kind, one new header
<!-- bite: c342e20e-f040-4b7e-b997-cb8ea2eee862 -->

`AppErrorKind` gains `TooManyRequests`, and `StatusFor` gains `TooManyRequests => 429`. Leave that arm out and the build stops: `StatusFor` is a switch over an enum, and lesson $030$ made a missing name an error. The compiler setting guards the error kinds too.

`AppError` gains one optional property, `TimeSpan? RetryAfter { get; init; }`. `WriteAsync` gains one line beside 029's `WWW-Authenticate`: when it is set, write `Retry-After` in whole seconds, rounded up. One writer, every header rule in one place.

In `Program.cs`, the limiter sits early, just inside the logger, so a flood is refused before routing, token checks or the database cost anything. HSTS joins too, set to one year with `builder.Services.AddHsts(o => { o.MaxAge = TimeSpan.FromDays(365); o.IncludeSubDomains = true; })`. `UseHsts` only sends on HTTPS and never for `localhost`, so plain-HTTP development is untouched:

```csharp
app.UseExceptionHandler();
if (!app.Environment.IsDevelopment()) app.UseHsts();   // NEW
app.Use(/* the logger */);
app.UseSecurityHeaders();      // NEW
app.UseRateLimiter();          // NEW: global, per address
app.UseApiVersionHeader();
app.UseRouting();
app.UseCors();                 // NEW
app.UseAuthentication();
app.UseAuthorization();
```

## Step 4: a strict guard for logging in
<!-- bite: e9a21b60-ca5f-4e9d-916f-32a17534fd2d -->

The general limit is far too loose for passwords: $600$ guesses at once. Logging in needs its own guard, and it **cannot be middleware**. Middleware runs before the outcome is known, so it can't tell a failed login from a good one. So the guard lives inside `AuthService.LoginAsync`, where the outcome is known. It **checks** before verifying, spending nothing, and **records** after a failure. `Features/Auth/LoginGuard.cs`:

```csharp
using System.Threading.RateLimiting;

public sealed class LoginGuard : IDisposable
{
    private readonly PartitionedRateLimiter<string> _failures =
        PartitionedRateLimiter.Create<string, string>(email =>
            RateLimitPartition.GetTokenBucketLimiter(email, _ => new TokenBucketRateLimiterOptions
            {
                TokenLimit = 5, TokensPerPeriod = 1,
                ReplenishmentPeriod = TimeSpan.FromMinutes(3), QueueLimit = 0,
            }));

    public void Check(string email)
    {
        using var look = _failures.AttemptAcquire(Key(email), 0);   // 0: look, spend nothing
        if (!look.IsAcquired)
            throw new AppError(AppErrorKind.TooManyRequests, "too-many-requests",
                "Too many failed logins. Wait a little and try again.")
            { RetryAfter = TimeSpan.FromMinutes(3) };
    }

    public void RecordFailure(string email) => _failures.AttemptAcquire(Key(email), 1).Dispose();

    private static string Key(string email) => email.Trim().ToLowerInvariant();

    public void Dispose() => _failures.Dispose();
}
```

## Step 4, continued: wiring the guard in
<!-- bite: e429bd19-4ead-4661-85c7-5707655d124c -->

Register it once, `builder.Services.AddSingleton<LoginGuard>();`, because the buckets must outlive any one request. `AuthService` takes it in its constructor, and `LoginAsync` gains two lines around 028's dummy-hash check:

```csharp
guard.Check(input.Email);                                   // NEW
var user = await users.FindByEmailAsync(input.Email.Trim());
var check = passwords.Check(input.Password, user?.PasswordHash ?? dummy.Value);
if (user is null || check == PasswordCheck.Wrong)
{
    guard.RecordFailure(input.Email);                       // NEW
    throw WrongLogin();
}
```

Four choices, each on purpose:

1. **Keyed on the email, not the address.** Attackers spread guesses across many addresses. One account gets $5$ failures per window, wherever they come from.
2. **Only failures spend.** Ada's good logins never lock her out.
3. **An email with no account spends too.** Otherwise the guard would answer differently for real and unreal emails, and 028's dummy hash would have been for nothing.
4. **`Retry-After` says $3$ minutes**, one refill period: the longest the next token can take.

## Seeing the two limits
<!-- bite: 0be7f2fd-7279-475b-870b-6ff36a9749f9 -->

The two buckets, with Mama Put's numbers.

![Two token buckets: every address shares one bucket of 600 refilled 40 a minute, checked before routing; login failures spend from a bucket of 5 per email refilled one every 3 minutes, so the sixth wrong password inside the window answers 429 too-many-requests with Retry-After 180; with no proxy in front yet, the address is the peer's own.](../../../images/aspnet7-rate-limits.svg)

Two honesty notes bind these numbers:

1. **Where the address comes from.** Behind a reverse proxy, every request seems to come from the proxy, so *everyone* shares one bucket. ASP.NET's answer is `UseForwardedHeaders`, trusting `X-Forwarded-For` only from proxies you name in `ForwardedHeadersOptions.KnownProxies`. **Today the honest setting is none of it.** No proxy exists until the gateway lesson in part $6$, so the peer *is* the client. Trusting forwarded headers now would let an attacker invent a fresh address, and a fresh bucket, per request. The gateway lesson turns it on, with real proxy addresses.
2. **The buckets live in this process's memory.** Run three copies of the app and each counts on its own, so the real limit is up to three times the written one. Restart, and the counts reset. Caching with Redis 2 is the written trigger to move them to a shared store. One thing the framework does handle: it drops a bucket that has refilled and sat idle, so the per-email buckets don't grow forever.


## Worked example 1: guesses per day
<!-- bite: f5e25afa-17f4-469b-b5ae-af47428ae2c0 -->

**Formula.** $\text{guesses per day} = \text{start} + \dfrac{\text{minutes per day}}{\text{minutes per token}}$, for one account under steady guessing.

**Knowns.** Start $5$ tokens. One token every $3$ minutes. A day is $24 \times 60 = 1{,}440$ minutes. **Unknown:** guesses $= ?$

$$\begin{aligned}
\text{guesses} &= 5 + \frac{1{,}440}{3} \\
&= 5 + 480 = \mathbf{485}
\end{aligned}$$

After the first day the start is spent, so it is $480$ a day. Against a $10$-character password, that is nothing.

## Worked example 2: the general bucket's first fifteen minutes
<!-- bite: b4f16d7d-ca64-417f-bd61-8a63a4fc77f0 -->

**Formula.** $\text{most requests} = \text{token limit} + \text{refill per minute} \times \text{minutes}$.

**Knowns.** Limit $600$. Refill $40$ a minute. Window $15$ minutes. **Unknown:** most requests $= ?$

$$\begin{aligned}
\text{most} &= 600 + 40 \times 15 \\
&= 600 + 600 = \mathbf{1{,}200}
\end{aligned}$$

So one address can burst $600$, then keep $40$ a minute. Steady, that is $600$ per $15$ minutes.

![The general bucket over fifteen minutes: an address starts with 600 tokens and can spend them all at once, then gets 40 more each minute, so in its first 15 minutes it can send at most 600 plus 600, 1,200 requests.](../../../images/aspnet7-general-bucket.svg)

## Trying it
<!-- bite: 99468691-395e-4c79-b068-811a08351d85 -->

```bash
for i in 1 2 3 4 5 6; do
  curl -s -o /dev/null -w "%{http_code} " -X POST http://localhost:5000/auth/login \
    -H "Content-Type: application/json" -d '{"email":"ada@example.com","password":"wrong-guess-1"}'
done
# 401 401 401 401 401 429

curl -sI http://localhost:5000/v2/menu | grep -i "nosniff\|frame\|referrer"
curl -si -X OPTIONS http://localhost:5000/v2/menu -H "Origin: https://evil.example" \
  -H "Access-Control-Request-Method: POST" | grep -i access-control
# nothing: evil.example is not on the list
```

Use the port your app prints. Repeat the preflight with `Origin: https://kitchen.mamaput.example` and see `Access-Control-Allow-Origin` come back.

## The C# in this lesson
<!-- bite: 2936c793-157b-4afd-829a-17d8bfa6b94b -->

1. **`context.Response.OnStarting(...)`**: Runs a callback just before the response's first byte, after any reset.
2. **`AddCors` / `UseCors`**: ASP.NET's CORS policy and the middleware that applies it.
3. **`AddRateLimiter` / `UseRateLimiter`**: ASP.NET's rate limiter. `GlobalLimiter` applies to every request.
4. **`PartitionedRateLimiter.Create<TKey, TPartition>(...)`**: One limiter per key, made on first use.
5. **`AttemptAcquire(key, 0)`**: Asks for zero permits, which only answers "is there one?" and spends nothing.
6. **`new AppError(...) { RetryAfter = wait }`**: An object initialiser sets an `init` property right after the constructor.

## Your project so far
<!-- bite: 274c40b2-0ba4-413a-8824-b73ebb9e40d5 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── Program.cs                ← AddHsts, AddMamaPutSecurity, LoginGuard singleton;
    │                                UseHsts, UseSecurityHeaders, UseRateLimiter, UseCors
    ├── appsettings.json          ← AllowedOrigins
    ├── Features/
    │   └── Auth/
    │       ├── LoginGuard.cs     ← NEW: 5 failures per email, one back every 3 minutes
    │       └── AuthService.cs    ← Check before, RecordFailure after a wrong login
    └── Shared/
        ├── SecurityHeaders.cs    ← NEW: nosniff, DENY, no-referrer, no-store on /auth
        ├── SecuritySetup.cs      ← NEW: CORS allow-list and the global limiter
        ├── AppError.cs           ← TooManyRequests kind, RetryAfter property
        └── AppExceptionHandler.cs← 429 in StatusFor; Retry-After written when set
```

Files $57 + 3 = 60$, migrations still $8$, pin still $38$: no operation was added.

## Common pitfalls
<!-- bite: febd5ac0-7d04-4e39-9746-f957e28da100 -->

1. **Thinking CORS protects the API.** It only stops browser pages reading answers. `curl` walks straight past.
2. **`AllowAnyOrigin()` "to make the error go away".** Now every website's pages may read the API.
3. **A login limit in middleware.** It can't see the outcome, so it counts good logins and locks Ada out.
4. **Keying the login guard on the address.** A botnet has thousands. Key on the email.
5. **Trusting `X-Forwarded-For` with no proxy.** Every request can claim a new address and get a fresh bucket.
6. **Setting headers before `next` only.** The exception handler's reset strips them from error answers.

## Check your understanding
<!-- bite: 8b1f43c2-49b7-4096-b0f6-506c0ccc9bb8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7a0e5b21" -->
   A page on `evil.example` sends `GET /orders` from Ada's browser with her token. What does CORS change?

   - [x] The browser hides the answer from the page's JavaScript, because our server doesn't list that origin
   - [ ] The server refuses the request with `403`
   - [ ] The request is never sent
   - [ ] Nothing, because the token is valid

   <details><summary>Answer</summary>

   CORS works in the browser. The server answers as usual, but without `Access-Control-Allow-Origin` for `evil.example`, so the browser won't let that page read it.

   </details>

2. <!-- q: open id="8b1f6c32" -->
   Why is the login guard inside `LoginAsync` instead of in a middleware?

   <details><summary>Answer</summary>

   Only failures should spend, and only the service knows whether the password was right. Middleware runs before the outcome, so it would have to count every login, good ones included.

   </details>

3. <!-- q: open id="9c207d43" -->
   Why doesn't this lesson call `UseForwardedHeaders`?

   <details><summary>Answer</summary>

   There is no proxy yet, so the peer address is the real caller. Trusting `X-Forwarded-For` now would let any caller claim a new address per request and dodge the limit. It is turned on in the gateway lesson, trusting only named proxies.

   </details>

4. <!-- q: gap id="ad318e54" answers="OnStarting" -->
   Our security headers are set in a `Response.___` callback, so they survive the exception handler clearing the response.

   <details><summary>Answer</summary>

   `OnStarting`. It runs just before the first byte goes out.

   </details>

5. <!-- q: mcq id="be429f65" -->
   Which header lets the kitchen dashboard's JavaScript read how long to wait after a `429`?

   - [x] `Retry-After`, listed in `WithExposedHeaders`
   - [ ] `Api-Version`, listed in `WithHeaders`
   - [ ] `Authorization`, listed in `WithHeaders`
   - [ ] `Cache-Control`, set on `/auth`

   <details><summary>Answer</summary>

   Browser code can read only a few response headers by default. `WithExposedHeaders` adds `Retry-After` to them.

   </details>

## Check your understanding: worked problems
<!-- bite: 9ff6e03d-65b8-4b2a-a2ea-de422c2f09d8 -->

1. <!-- q: exact id="cf53a076" answer="292" -->
   A login guard starts with $4$ tokens and refills one every $5$ minutes. How many guesses can one account get in its first day of steady guessing?

   <details><summary>Answer</summary>

   $4 + \frac{24 \times 60}{5} = 4 + \frac{1{,}440}{5} = 4 + 288 = 292$.

   </details>

2. <!-- q: exact id="d064b187" answer="900" -->
   A bucket holds $300$ tokens and refills $60$ a minute. What is the most one address can send in its first $10$ minutes?

   <details><summary>Answer</summary>

   $300 + 60 \times 10 = 300 + 600 = 900$.

   </details>

3. <!-- q: exact id="e175c298" answer="1800" -->
   A general limit is $600$ per address. Three copies of the app run behind a load balancer, each with its own in-memory buckets, and requests are spread evenly. About how many requests can one address burst before every copy refuses?

   <details><summary>Answer</summary>

   Each copy has its own bucket of $600$, so $600 \times 3 = 1{,}800$.

   </details>

## Practice
<!-- bite: 6b5c1afb-2c65-4fd4-9b07-51b89efa4364 -->

Test the login guard without waiting:

1. Give `LoginGuard` a second constructor taking `TokenBucketRateLimiterOptions`, so a test can set `AutoReplenishment = false`.
2. In a test, record $5$ failures for `ada@example.com` and assert `Check` throws with `RetryAfter` of $3$ minutes. Assert `Check("ADA@example.com ")` throws too.
3. Assert `Check("bola@example.com")` does not throw. Then call `TryReplenish()` on Ada's limiter and assert one more failure is allowed.

**Done when** all three pass in under a second, with no `Thread.Sleep`.

## Before moving on
<!-- bite: 03c16c68-464c-46cb-a807-01aa5ec89592 -->

Browsers now get clear rules from our headers, only the kitchen dashboard's pages may read our answers, every address has a bucket of $600$, and each account gets $5$ wrong passwords before it waits. The framework's own CORS and rate limiter did the heavy work. The pin is still $38$.

Two attacks from the start of this lesson pair are left: requests that are huge or painfully slow, and "photos" that are really something else.

**Next:** [[backend/frameworks/aspnet-core/04-who-can-do-what/033-security-2|033 — Security 2: Limits, Uploads and the Boring Things]].

## Related
<!-- bite: 6dff42ed-a022-4506-b7b9-1e7bcb781cd4 -->

- [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1 in Express]]: helmet, the cors package and express-rate-limit
- [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1 in Spring Boot]]: a hand-written token bucket, since Spring ships none
- [[backend/frameworks/aspnet-core/04-who-can-do-what/028-authentication-2|028 — Authentication 2]]: the login this lesson guards, and its dummy hash

## About this lesson
<!-- bite: 4b86b160-2e84-4d32-b3c8-85252e4f5b4e -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so `OnStarting` headers surviving the exception handler's reset, `UseHsts` skipping `localhost`, the CORS preflight answers, `UseCors` placement, the global limiter's `RetryAfter` metadata, `AttemptAcquire(key, 0)` spending nothing, idle partitions being dropped, and every `curl` answer are what they should do, modelled in `scripts/diagrams/aspnet_batch7.py` (guesses $5 + 1{,}440 / 3 = 485$; first $15$ minutes $600 + 40 \times 15 = 1{,}200$; files $57 + 3 = 60$; pin held $38$), asserted there before drawing, not observed. LIVE entry $175$ queues them.
- **Level:** Intermediate. Lesson $032$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $1$ of $2$ on security — headers, CORS, a general rate limit, a login guard, and trusting the proxy.
- **Sources:** this stub's topic list (security headers, what CORS is and isn't, general and login rate limits, trusting the proxy), the Express and Spring Boot Security 1 lessons read for this batch, and lessons $011$, $024$, $028$ and $029$ here for the problem writer, the version header, the login and the pipeline order. Divergences stated in the open: ASP.NET's own rate limiter where Spring Boot hand-wrote a bucket, refill per period rather than continuously, and no forwarded-header trust until a proxy exists.
