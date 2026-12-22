---
id: a7e55184-4e21-43f9-ae08-6a3b8ad53af8
---

# Security 1: Headers, CORS and Rate Limits

**Security, for a backend, means making sure the API still behaves correctly when the people calling it are trying to break it: guessing passwords, flooding it with requests, calling it from someone else's website, or sending "files" that are really attacks.**

## Before you start
<!-- bite: 5055f6e7-329f-4cb3-8c3d-c4c434e75aa3 -->

You should have authentication and authorization from [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Add the security headers every API should send, with one filter of your own (there is no helmet in Spring-land, and the security starter this subject declined in Authentication 1 stays declined).
2. Explain what CORS is (and isn't), and allow only Mama Put's own websites, with Spring MVC's built-in CORS support.
3. Rate-limit the whole API, and failed logins much more strictly, with token buckets you can unit-test — and say honestly where the client address comes from while no proxy stands in front of us yet.

## What security means for a backend
<!-- bite: 9deb6889-feff-40d7-b33b-c2d49d6b60b0 -->

Everything so far assumed our own app was the one calling. Out on the internet, people guess passwords, flood servers and call APIs from other websites. So what does a Spring Boot API do to stand up to callers who are trying to break it? Everything so far assumed our own app was the caller. Now the internet is.

This is part 1 of 2. Here we add security headers, CORS and rate limits. Part 2 adds size limits and timeouts, safe photo uploads, and the boring habits that matter most.

## Where we stopped
<!-- bite: 33cbf8b5-ce73-46d5-9a56-c3c22f4b2b97 -->

Authorization 2 ended with three attacks we haven't stopped:

1. **Password guessing.** Nothing stops someone trying 10,000 passwords against `ada@example.com` — except the hashing cost from Authentication 1, which slows each guess but never says stop.
2. **Other websites calling our API.** A page on `evil.example` runs JavaScript in Ada's browser. Can it call our API as her?
3. **Uploads.** Mama wants a photo for each dish. A "photo" could be 2 GB, or an HTML page, or a program.

And a few we haven't even mentioned: requests that dribble in one byte a minute to hold connections open, and responses that let a browser guess what kind of content they are.

## Think of it like this
<!-- bite: fa32cde3-90e0-4ed9-8220-6836bebd84fc -->

Mama Put's stand is now on a busy road, not in a quiet street. So she does what any sensible seller on a busy road does:

1. She puts up clear **signs**: "No smoking near the pots. Pay before you eat." (Security headers tell browsers the rules.)
2. She only takes **phone orders from numbers she knows**: her own shop's line and her sister's. (CORS.)
3. If one person asks for "just one more taste" fifty times, she stops serving them for a while. (Rate limiting.)
4. When a supplier brings a sack "of rice", she opens it and looks, and she doesn't accept sacks bigger than her store. (Upload checks — next lesson.)
5. If someone stands at the counter for ten minutes saying nothing, she serves the next person. (Timeouts — next lesson.)

**Where the picture stops working.** Mama can *see* a troublemaker. A server only sees requests, often thousands a second, and attackers rotate addresses. Each defence makes attacks slower and more expensive; none makes them impossible. That's why there are several, layered.

## Terms used in this lesson
<!-- bite: 507d636a-ee19-4b2d-9875-45a04c3b40cd -->

1. **Security header**: This is a response header that tells the browser how to treat our content safely, like "never guess this file's type" or "only ever talk to me over HTTPS".
2. **Origin**: This is a website's scheme, domain and port together, like `https://kitchen.mamaput.example`. Two pages have the same origin only if all three match.
3. **CORS**: This stands for **cross-origin resource sharing**. Browsers stop a page from one origin reading responses from another origin, unless that other server says it's allowed. CORS is how our server says so.
4. **Token bucket**: This is a bucket that holds up to a fixed number of tokens and refills continuously. Each request takes one token if there is one; past the cap, the answer is **429 Too Many Requests** until the bucket refills.
5. **Brute force**: This is guessing, again and again, until something works, like trying passwords one after another.
6. **Reverse proxy**: This is a server in front of ours, like nginx or a cloud load balancer, that receives requests from the internet and passes them on. It changes who our app thinks the caller is.

## Step 1: security headers, from a filter of our own
<!-- bite: 7804bfdc-0bb9-46e7-a74b-a098f13496d6 -->

Express reaches for a package called helmet. Spring Boot's honest equivalent splits in two, and the split is worth saying out loud: the famous one-liner (`spring-boot-starter-security`'s header defaults) arrives *inside* the security starter — the filter chain this subject deliberately did not adopt in [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|Authentication 1]], because it would own identity in a thread-local. Adding the starter now just for headers would undo that decision. So, as with the password encoder and the JOSE library, this subject borrows the *shape* and writes the small filter itself — it is twelve lines, and Middleware already taught the home:

```java
package com.mamaput.mamaput.shared;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(2)
public class SecurityHeadersFilter extends OncePerRequestFilter {

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        response.setHeader("X-Content-Type-Options", "nosniff");
        response.setHeader("X-Frame-Options", "DENY");
        response.setHeader("Referrer-Policy", "no-referrer");
        if (request.isSecure()) {
            response.setHeader("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
        }
        if (request.getRequestURI().startsWith("/auth/")) {
            response.setHeader("Cache-Control", "no-store");
        }
        chain.doFilter(request, response);
    }
}
```

And the ordering becomes a stated contract, because Middleware's lesson warned that this subject's one filter would need its number the day real work arrived. `LogRequestsFilter` gains exactly that — `@Order(1)`, so it stays outermost and its `finally` log line still sees (and logs, with method, path, status, duration and request ID, never a header or a body) answers written by inner filters like the rate limiter below:

```java
@Component
@Order(1)
public class LogRequestsFilter extends OncePerRequestFilter {
```

(with `import org.springframework.core.annotation.Order;` added.) Now compare the headers before and after with `curl -sI http://localhost:8080/v2/menu`:

1. **`X-Content-Type-Options: nosniff`**: "Don't guess what this is; believe my `Content-Type`." Without it, a browser might decide an uploaded "image" is really HTML and run it.
2. **`Strict-Transport-Security`**: "For the next year, only ever talk to me over HTTPS" — set only when the request itself arrived over a secure connection (`request.isSecure()`), so plain-HTTP development doesn't teach browsers a rule about a host that isn't listening that way yet.
3. **`X-Frame-Options: DENY`**: "Don't let other sites put me in a frame", which stops tricks where your page is hidden under someone else's button.
4. **`Cache-Control: no-store` on `/auth/`**: token answers must never sit in a shared cache. Scoped to the auth paths deliberately — the menu is public and cacheable.

Deliberately absent: a blanket `Content-Security-Policy`. For a JSON API its value is low, and a strict policy would blank the Swagger UI (which loads its own scripts). If you add one, scope it to the docs route. Don't turn a policy off wholesale to make a page render; scope it. (What banner, if any, the embedded Tomcat sends by default — and whether it can be removed from a filter — is cosmetic and on this batch's live-check list; the headers above are the ones this app promises.)

## Step 2: CORS, and what it isn't
<!-- bite: 4b90ceec-0ba2-49cf-a2e6-8a1353b47962 -->

First, the most important sentence about CORS: **CORS is not a lock on your API.** It only affects JavaScript running in a **browser**. `curl`, a phone app, Postman and an attacker's script ignore it entirely. Every real protection — authentication, authorization and rate limits — must work without it.

So what *is* it for? Browsers have a rule called the **same-origin policy**: a page from `evil.example` can *send* requests to `api.mamaput.example`, but it can't *read* the responses, unless our server says that origin is allowed. That protects Ada: if she's logged in to a Mama Put website, a random site she visits can't quietly read her orders through her browser.

Mama Put's phone app isn't a browser, so it needs no CORS at all. But the kitchen has a web dashboard at `https://kitchen.mamaput.example`, and that one does. Spring MVC ships CORS support of its own — no new dependency — and the global mapping in `WebConfig` is this subject's choice over a `@CrossOrigin` annotation repeated on every controller (three menu mounts, orders, auth: a repeated annotation is a list that drifts, exactly the disease Authorization 1's policy cured):

```java
    @Value("${mama.put.allowed-origins:https://kitchen.mamaput.example,https://mamaput.example}")
    private String[] allowedOrigins;

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/**")
                .allowedOrigins(allowedOrigins)
                .allowedMethods("GET", "POST", "PATCH", "DELETE")
                .allowedHeaders("Authorization", "Content-Type", "Api-Version", "Idempotency-Key")
                .exposedHeaders("X-Request-Id", "Deprecation", "Sunset")
                .maxAge(600);
    }
```

(with `import org.springframework.beans.factory.annotation.Value;` and `import org.springframework.web.servlet.config.annotation.CorsRegistry;` added, and `${ALLOWED_ORIGINS:...}` allowed to override `mama.put.allowed-origins` in `application.properties` beside the JWT line — staging and production have different websites.)

1. **`allowedOrigins`**: an allow-list. A request with no `Origin` header isn't from a browser page (it's `curl` or the phone app), so CORS doesn't apply and normal checks run. A browser page from an origin not on the list gets no CORS headers, so its JavaScript can't read the answer.
2. **`allowedHeaders`**: the request headers a browser page may send. `Authorization` is needed for tokens, and `Idempotency-Key` for the idempotency lessons ahead.
3. **`exposedHeaders`**: by default, browser code can only read a few response headers. We let the dashboard read the request ID and the deprecation headers.
4. **`maxAge(600)`**: before a "non-simple" request (one with `Authorization`, say), the browser sends an `OPTIONS` **preflight** asking "may I?". This lets it remember the answer for 10 minutes instead of asking every time. Spring's CORS interceptor answers preflights inside MVC, before any handler runs; the gate interceptor passes them (no handler method carries its annotations) — the exact interleaving is on the live-check list, and it changes no answer this lesson promises.

Never write `allowedOrigins("*")` here. Ours uses bearer tokens, not cookies, so credentials stay off entirely — a wildcard would tell every website on earth that browser pages may read this API, which is the opposite of the allow-list above.

## Seeing what CORS does
<!-- bite: d2740864-e32f-43f0-8f80-774dc74d0f33 -->

Three callers, one API. Only the browser pages are affected.

![What CORS does and does not do: a page on evil.example can send a request in Ada's browser, but the browser hides the answer unless our server lists that origin; a page on kitchen.mamaput.example is listed and can read it; the phone app and curl never ask about CORS, so only authentication decides for them.](../../../images/sb6-cors.svg)

## Step 3: rate limiting — decided out loud
<!-- bite: 98c65a96-ab84-43a5-a2e1-4b38cb11a220 -->

Two limits, for two different dangers. And here Java-land has a famous answer this subject must argue against before declining: **Bucket4j**, the token-bucket library with servlet-filter support (and Redis/JCache backends for later). It is good code, and it is the named upgrade path in this lesson. It loses today, on the record:

1. **Boot's parent does not manage it.** Unlike the web starter or Spring Security Crypto, Bucket4j's version is not in the parent's dependency management, so this project would pin and hand-verify a version line of its own — a new supply-chain decision to spend on a fifty-line algorithm.
2. **The algorithm is small, and a test wants to hold it.** A hand-rolled bucket over a `java.time.Clock` can be driven by a fake clock in Testing 1, deterministically, with no sleeping and no library between the test and the arithmetic. That is this subject's standing precedent: borrow Spring's *own* libraries (crypto, JOSE, springdoc, Flyway), hand-roll the small shapes (the Listing 2 cursor codec, refresh tokens) where the seam must stay visible.
3. **The hard problem is not the bucket, it's the store.** In-memory buckets per process are the honest limit either way (below). When Caching 2 moves limiters to a shared Redis store, Bucket4j's ready-made backends earn their dependency — that is the written trigger to revisit this choice, not a silent someday.

So: a token bucket in `shared/`, refilling continuously, with the clock injected at the seam tests need:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;

public class TokenBucket {

    public record Take(boolean allowed, int remaining, long retryAfterSeconds) {
    }

    private final double capacity;
    private final double refillPerSecond;
    private final Clock clock;
    private double tokens;
    private long updatedMillis;

    public TokenBucket(int capacity, long windowSeconds) {
        this(capacity, windowSeconds, Clock.systemUTC());
    }

    public TokenBucket(int capacity, long windowSeconds, Clock clock) {
        this.capacity = capacity;
        this.refillPerSecond = (double) capacity / windowSeconds;
        this.clock = clock;
        this.tokens = capacity;
        this.updatedMillis = clock.millis();
    }

    private double refilled() {
        double elapsedSeconds =
                Duration.ofMillis(clock.millis() - updatedMillis).toMillis() / 1000.0;
        return Math.min(capacity, tokens + elapsedSeconds * refillPerSecond);
    }

    /** Spend one token if the bucket holds one. Synchronized: servlet threads share the bucket. */
    public synchronized Take take() {
        tokens = refilled();
        updatedMillis = clock.millis();
        if (tokens >= 1) {
            tokens -= 1;
            return new Take(true, (int) tokens, 0);
        }
        return new Take(false, 0, retryAfterSeconds());
    }

    /** Spend nothing: is a token available? (The login guard checks before it knows the outcome.) */
    public synchronized boolean peek() {
        return refilled() >= 1;
    }

    public synchronized long retryAfterSeconds() {
        double waiting = refilled();
        return waiting >= 1 ? 0 : (long) Math.ceil((1 - waiting) / refillPerSecond);
    }
}
```

**A general limit for everything**, so one caller can't flood the API. It is a filter — reach before identity, because Authentication 3 taught that a filter sits outside the advice, so a refused request here never reaches MVC and the filter owns a complete problem answer, the KitchenOnlyInterceptor pattern from Errors and Structured Responses 2 (whose shape this reuses, request ID included):

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.core.annotation.Order;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(3)
public class RateLimitFilter extends OncePerRequestFilter {

    private static final int CAPACITY = 600;
    private static final long WINDOW_SECONDS = 900;

    private final ConcurrentHashMap<String, TokenBucket> buckets = new ConcurrentHashMap<>();
    private final ObjectMapper objectMapper;

    public RateLimitFilter(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        TokenBucket bucket = buckets.computeIfAbsent(
                request.getRemoteAddr(), ip -> new TokenBucket(CAPACITY, WINDOW_SECONDS));
        TokenBucket.Take take = bucket.take();
        response.setHeader("RateLimit-Limit", String.valueOf(CAPACITY));
        response.setHeader("RateLimit-Remaining", String.valueOf(take.remaining()));
        if (!take.allowed()) {
            Object requestId = request.getAttribute("requestId");
            Problem body = new Problem(
                    "https://mamaput.ng/problems/too-many-requests", "Too many requests", 429,
                    "You're sending requests too quickly. Wait a little and try again.",
                    "too-many-requests", requestId == null ? null : requestId.toString(), null);
            response.setStatus(429);
            response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
            response.setHeader("Retry-After", String.valueOf(take.retryAfterSeconds()));
            objectMapper.writeValue(response.getOutputStream(), body);
            return;
        }
        chain.doFilter(request, response);
    }
}
```

600 requests per 900 seconds is about 40 a minute — a phone app browsing a menu never meets it; a flood does, in about fifteen seconds.

**A strict guard for logging in**, so password guessing becomes hopeless. This one cannot be a filter, and the reason is worth stating: a filter runs *before* the outcome is known, so it cannot tell a failed login from a successful one. So the guard is split — **check** before verifying (peek, spend nothing), **record** after a failure (spend one token) — inside `AuthService.login`, where the outcome lives. The bucket is keyed on the **email**, not the address: attackers spread guesses across many addresses, so one account gets 5 failures per window no matter where they come from:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.TokenBucket;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Component;

@Component
public class LoginGuard {

    private static final int CAPACITY = 5;
    private static final long WINDOW_SECONDS = 900;

    private final ConcurrentHashMap<String, TokenBucket> buckets = new ConcurrentHashMap<>();

    private TokenBucket bucketFor(String email) {
        return buckets.computeIfAbsent(email.toLowerCase(), key ->
                new TokenBucket(CAPACITY, WINDOW_SECONDS));
    }

    public boolean check(String email) {
        return bucketFor(email).peek();
    }

    public void recordFailure(String email) {
        bucketFor(email).take();
    }

    public long retryAfterSeconds(String email) {
        return bucketFor(email).retryAfterSeconds();
    }
}
```

The 429 from login goes the other way — inside the dispatch, so it is an `ApiException` the advice answers, needing one new kind (429 was never declared in Errors 1; the enum grows by one constant, in the open):

```java
    TOO_MANY_REQUESTS(429),
```

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class TooManyRequestsException extends ApiException {

    private final long retryAfterSeconds;

    public TooManyRequestsException(long retryAfterSeconds) {
        super(ErrorKind.TOO_MANY_REQUESTS, "too-many-requests",
                "Too many failed logins. Wait a little and try again.");
        this.retryAfterSeconds = retryAfterSeconds;
    }

    public long retryAfterSeconds() {
        return retryAfterSeconds;
    }
}
```

`AuthService` gains the guard by constructor injection, and `login` gains its two lines around the existing dummy-hash check from Authentication 2:

```java
        if (!loginGuard.check(input.email())) {
            throw new TooManyRequestsException(loginGuard.retryAfterSeconds(input.email()));
        }
        // ...existing user lookup and dummy-hash matches...
        if (user == null || !passwordOk) {
            loginGuard.recordFailure(input.email());
            throw new WrongEmailOrPasswordException();
        }
```

Five failed logins per 15 minutes (refilling continuously — one token back every 180 seconds) means an attacker gets about 480 guesses a day per account, not millions. Against a 10-character password, that's nothing. A successful login spends nothing, so Ada isn't locked out by her own good logins: only *failures* are recorded, because only failures are the attack. (The `retryAfterSeconds` rides on the exception, and `ApiErrors` adds a `Retry-After` header when the code is `too-many-requests`, beside the `WWW-Authenticate` branch from Authentication 3 — one more branch in the one advice.)

Two honesty notes about these limits, because both bind:

1. **Where the client address comes from.** Behind a reverse proxy, every request seems to come from the proxy, and *everyone* shares one general bucket — one busy minute locks out all customers. Boot's answers are `server.forward-headers-strategy` (trust forwarded headers in the framework or natively) and, for the Tomcat native path, `server.tomcat.remoteip.internal-proxies` naming the proxy addresses worth trusting. **At this stage of the course the honest setting is neither**: requests reach the app directly (no proxy exists until the gateway lesson in Part 6), so the filter above keys on `request.getRemoteAddr()` — the peer *is* the client — and any `X-Forwarded-For` a client sends is ignored, exactly as it should be. Enabling forwarded-header trust today would let an attacker invent a fresh address (and a fresh bucket) per request. When the gateway lands, the strategy and its internal-proxies list become real settings with real values, in that lesson. The exact property spellings and semantics on the pinned line are on this batch's live-check list.
2. **The buckets live in this process's memory.** Run three copies of the app and each counts separately (the real limit is up to three times the nominal one); restart, and the counts reset. In Caching with Redis 2, with Redis running, these limiters get a shared store (and the Bucket4j revisit above happens). Until then, the numbers above are per-process truths. The bucket maps also never evict an address — a slow, bounded leak named here rather than solved; the shared store replaces the maps wholesale later.

## Seeing the two limits
<!-- bite: 10de49b2-40a7-4b88-b4e0-1324fda2eddf -->

The two limits from this step, with the numbers Mama Put uses — and where the client address comes from.

![Two token buckets: everything shares 600 tokens per client IP refilling 600 per 900 seconds (about 40 a minute); login failures spend from a per-email bucket of 5 refilling over 900 seconds, so the sixth wrong password inside the window gets 429 too-many-requests with RateLimit headers; with no proxy in front yet the client address is the peer address and forwarded headers are ignored.](../../../images/sb6-rate-limits.svg)

## Trying it
<!-- bite: 07e6d06b-b76d-4f11-9e59-16553249f46f -->

```bash
curl -sI http://localhost:8080/v2/menu | grep -iE "nosniff|frame|strict|ratelimit"

# Five wrong passwords, then the sixth:
for i in 1 2 3 4 5 6; do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8080/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email":"ada@example.com","password":"wrong-password"}'
done
# 401 five times, then 429 too-many-requests with a Retry-After header
```

Predict before you run the loop: which line first says 429, and does a *correct* password still work after five failures from a different email? (It does — successes spend nothing.)

## The Java in this lesson
<!-- bite: 2f831a0d-b3db-4d8c-937f-db33e771087f -->

1. **`@Order(1)` / `@Order(2)` / `@Order(3)` on component filters**: Boot runs `@Component` filters in annotation order. The logger stays outermost (it stamps the request ID the inner filters' problem bodies reuse), headers next, the limiter after — and `AuthenticateFilter` from Authentication 3, unnumbered today, keeps a later slot than all three when Boot orders numbered filters first; the idempotency filter in Idempotency 2 will take its number explicitly.
2. **`request.isSecure()`**: The servlet request's own word on whether the connection is secure — the condition that keeps HSTS off plain-HTTP development.
3. **`registry.addMapping("/**").allowedOrigins(...)`**: MVC's global CORS mapping. `allowedOrigins` takes the `@Value`-bound array; the same registry call is the one place the origin policy lives.
4. **`ConcurrentHashMap.computeIfAbsent(key, ...)`**: One atomic get-or-create per address, so two threads meeting a new IP at once build one bucket, not two.
5. **`synchronized` bucket methods**: The bucket's arithmetic is three fields read-and-written together; with servlet threads sharing it, the method-level lock is the whole concurrency story — cheaper to reason about than a lock-free refill.
6. **`buckets.computeIfAbsent(email.toLowerCase(), ...)`**: The guard keys on the normalised email (LoginRequest already lowercases; the guard lowercases again so no caller can key around it).

## Your project so far
<!-- bite: 464cc22e-0c0b-41fc-bb46-3838dfd45b18 -->

```text
mama-put/
├── src/main/resources/
│   └── application.properties          ← + mama.put.allowed-origins (env-overridable)
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   ├── LogRequestsFilter.java      ← + @Order(1), outermost as before
    │   ├── SecurityHeadersFilter.java  ← NEW: nosniff, DENY, no-referrer, HSTS, no-store on /auth/
    │   ├── RateLimitFilter.java        ← NEW @Order(3): general bucket, owns its 429 problem
    │   ├── TokenBucket.java            ← NEW: continuous refill over an injected Clock
    │   ├── ErrorKind.java              ← + TOO_MANY_REQUESTS(429)
    │   ├── ApiErrors.java              ← + Retry-After on too-many-requests
    │   └── WebConfig.java              ← + addCorsMappings (global, env-bound origins)
    └── auth/
        ├── LoginGuard.java             ← NEW: per-email failure bucket, peek-then-record
        ├── TooManyRequestsException.java ← NEW: kind TOO_MANY_REQUESTS, carries Retry-After
        └── AuthService.java            ← + LoginGuard: check before verify, record on failure
```

Only the new and changed files are shown. No route was added; the operations pin stays 36, derived in API Docs 2 and Authentication 3 — headers, CORS and limits are filters and advice branches, not operations.

## Common pitfalls
<!-- bite: 39aa66c9-e26c-4d96-b8a9-29d6eac8a95d -->

1. **Thinking CORS protects the API.** It only stops browser pages reading responses. Everything else ignores it.
2. **`allowedOrigins("*")`.** It tells every website on earth that browser pages may read this API. Allow-list your own origins, from the environment.
3. **Trusting forwarded headers before a proxy exists.** `server.forward-headers-strategy` enabled with no gateway in front lets attackers mint fresh buckets with invented `X-Forwarded-For` values. Peer address until the gateway lesson.
4. **Rate-limiting login like everything else.** Login needs a much stricter, per-email limit, and only failures may spend — a filter cannot know the outcome, so the guard splits check and record inside the service.
5. **Forgetting the limiters are per-process.** Three copies triple the real limit and a restart resets it. State it; the shared store arrives with Redis.
6. **Throwing from the limit filter.** Outside the DispatcherServlet, thrown exceptions never reach the advice. The filter owns its complete 429 answer, request ID included — the guard-interceptor pattern from Errors 2, at filter depth.

## Check your understanding
<!-- bite: 8d570f02-10d0-4b65-bf25-b6f54fcff36c -->

Try each one before you open the answer.

1. <!-- q: mcq id="1326a0ca" -->
   A phone app and `curl` both call `GET /v2/orders` with Ada's token. Does CORS affect either?

   - [x] No; CORS only applies to browser pages
   - [ ] Yes, both are blocked without an allow-listed origin
   - [ ] Only curl is blocked
   - [ ] Only the phone app is blocked

   <details><summary>Answer</summary>

   CORS only applies to JavaScript in a browser page reading a response from another origin. Neither is a browser page, so only authentication, authorization and the rate limits apply.

   </details>

2. <!-- q: open id="7a4f4c41" -->
   Why does the login guard *check* before verifying and *record* only after a failure, instead of spending a token in a filter on every login attempt?

   <details><summary>Answer</summary>

   A filter runs before the outcome is known, so it cannot tell a failed login from a successful one — and only failures are the attack. Check-then-record inside `AuthService.login` spends exactly on `wrong-email-or-password`, so good logins never lock Ada out.

   </details>

3. <!-- q: exact id="ae55fe61" answer="40" -->
   The general limit is 600 requests per 900 seconds per caller. On average, how many requests a minute is that?

   <details><summary>Answer</summary>

   600 / 15 = 40 (900 seconds is 15 minutes).

   </details>

4. <!-- q: exact id="549bd251" answer="180" -->
   The login bucket refills continuously: capacity 5 per 900 seconds. After the fifth failure spends the last token, how many seconds until one token is back?

   <details><summary>Answer</summary>

   900 / 5 = 180 seconds per token. That refill is also the arithmetic behind "about 480 guesses a day": 86,400 × 5 / 900 = 480.

   </details>

5. <!-- q: open id="fecd094b" -->
   Why is `request.getRemoteAddr()` the honest client address today, and what changes when the gateway arrives?

   <details><summary>Answer</summary>

   No proxy stands in front of the app yet, so the peer address *is* the client, and forwarded headers are attacker-controlled text that must be ignored. With a gateway, behind-proxy trust becomes real: Boot's forwarded-headers strategy and the Tomcat remote-IP internal-proxies list name the one gateway whose `X-Forwarded-For` may be believed — set in the gateway lesson, not before.

   </details>

6. <!-- q: mcq id="e04f0cf6" -->
   Why did this subject hand-roll `TokenBucket` instead of adopting Bucket4j, Java's standard rate-limiting library?

   - [x] The bucket is small, Boot's parent doesn't manage Bucket4j's version, and an injected Clock makes the arithmetic unit-testable without the library; Bucket4j is the named revisit when a shared Redis store arrives
   - [ ] Bucket4j cannot rate-limit by email
   - [ ] Bucket4j requires Spring Security
   - [ ] The build file forbids third-party dependencies

   <details><summary>Answer</summary>

   Three stated reasons: the algorithm is fifty lines; Bucket4j is not version-managed by Boot's parent, so adopting it means hand-pinning a version line; and the injected `Clock` seam is what Testing 1's deterministic bucket tests drive. The shared-store problem (Caching 2) is where Bucket4j's backends earn the dependency.

   </details>

## Practice
<!-- bite: c0422f99-b0ab-468e-a872-02e0260c5dd6 -->

1. Add a second login guard bucket keyed on the client IP as well (10 failures per hour per address), so one machine spraying many accounts also slows down. Decide where its check/record lines go, by analogy with the email guard.
2. From the browser console on any other website, run `fetch("http://localhost:8080/v2/menu").then(r => r.json())`, and predict the CORS error before you look.

**Done when** the sixth wrong password in 15 minutes gets 429 with `Retry-After`, a correct login still works for a different email, the browser console shows a CORS error for the other website, and `curl -sI http://localhost:8080/v2/menu` shows `nosniff`, `DENY` and `RateLimit-Limit: 600`.

## Before moving on
<!-- bite: f34034d4-0978-4b16-af9f-2552a93d565c -->

Browsers get headers that keep them safe, only Mama Put's own websites may read answers in a browser, and guessing passwords is now hopeless — at about 480 guesses a day per account, against a ten-character password.

But nothing limits *how big* or *how slow* a request can be, and Mama wants dish photos, which means accepting files from strangers.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Security 2: Limits, Uploads and the Boring Things]]. Size limits and timeouts as Boot properties, photo uploads checked by their real bytes, and the everyday habits that stop most attacks.

## Related
<!-- bite: b4bb22aa-2556-4772-bcd3-a1b00ccf2cb4 -->

- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]]: the ideas in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Previous: Authorization 2]]

## About this lesson
<!-- bite: b90ced4f-8bc4-4e37-a7f9-04f08092083e -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1: Headers, CORS and Rate Limits]]. Written from that lesson in Spring idiom (a hand-written `SecurityHeadersFilter` beside the declined security starter, MVC's global CORS mapping in `WebConfig` over per-controller annotations, and hand-rolled `TokenBucket`s over an injected `Clock` — Bucket4j argued and deferred aloud to the shared-store lesson — with the general limit as an advice-proof filter owning its 429 problem, the login guard split check-before-verify / record-on-failure inside `AuthService`, `TOO_MANY_REQUESTS(429)` added to `ErrorKind`, and peer-address client identity with forwarded-header trust honestly deferred to the gateway lesson), against the post-Authorization-2 state (pin 36, unchanged by this lesson), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the bucket arithmetic (600/900 about 40 a minute, one login token per 180 seconds, about 480 refilled guesses a day) was modelled in the batch diagram script (`scripts/diagrams/spring_batch6.py`, asserted before drawing) — but no Maven resolution, no filter ordering, no CORS preflight interleaving, no forwarded-header property behaviour and no HTTP answer was observed, there being no Spring jars locally and no network installs; `@Order` filter sequencing against the unnumbered `AuthenticateFilter`, the CORS interceptor's place in the chain, `RateLimit-*` header spellings, and the `server.forward-headers-strategy` / `server.tomcat.remoteip.*` property story head this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 32, part 1 of 2 on security, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers security headers from a filter (nosniff, frame denial, conditional HSTS, no-store on auth paths), what CORS is and isn't via MVC's global mapping, general per-IP and per-email login token-bucket rate limits with the Bucket4j decision argued aloud, a new 429 error kind, and honest behind-proxy-deferred client identity.
