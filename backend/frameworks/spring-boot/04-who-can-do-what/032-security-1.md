---
id: a7e55184-4e21-43f9-ae08-6a3b8ad53af8
---

# Security 1: Headers, CORS and Rate Limits

**Securing an API means making sure it still behaves well when the person calling it is trying to break it.**

## Before you start
<!-- bite: 5055f6e7-329f-4cb3-8c3d-c4c434e75aa3 -->

You should have logins and permissions from [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Send the headers that tell a browser how to treat your answers safely.
2. Explain what CORS does and what it doesn't do, and allow only your own websites.
3. Limit how many requests one caller may send, and how many passwords anyone may guess.
4. Say who these limits hurt by mistake.

## What security means for a backend
<!-- bite: 9deb6889-feff-40d7-b33b-c2d49d6b60b0 -->

So far our own app did all the calling, and it was polite. On the internet, people guess passwords, send thousands of requests a second, and call APIs from their own websites. The API has to stay standing anyway.

Think of Mama Put moving from a quiet street to a busy road. She does what every sensible seller there does:

1. She puts up **signs**: "Pay before you eat." (Security headers tell the browser the rules.)
2. She takes **orders by phone only from numbers she knows**. (That's CORS.)
3. When one person asks for "just one more taste" fifty times, she stops serving them for a while. (That's a rate limit.)

**Where the picture stops working.** Mama can see who is troubling her. A server only sees requests, and an attacker can send them from a thousand computers. Each defence makes an attack slower and more expensive. None makes it impossible, so we use several.

This is part 1 of 2. Part 2 looks at requests that are too big or too slow, and at photos from strangers.

## Where we stopped
<!-- bite: 33cbf8b5-ce73-46d5-9a56-c3c22f4b2b97 -->

Three attacks still work on our API:

1. **Guessing passwords.** Somebody can try 10,000 passwords on `ada@example.com`. Hashing makes each guess slow, but nothing ever says stop.
2. **Making us hash all day.** In [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2]] we let only two passwords be hashed at a time. That saved the app from crashing. But a flood of wrong logins still fills the queue, and real customers get `503 login-busy`.
3. **Other websites.** A page on `evil.example` runs JavaScript in Ada's browser. Can it call our API?

## Terms used in this lesson
<!-- bite: 507d636a-ee19-4b2d-9875-45a04c3b40cd -->

1. **Security header**: This is a header in our answer that tells the browser how to handle it safely, like "never guess what kind of file this is".
2. **Origin**: This is the first part of a website's address: the scheme, the domain and the port together, like `https://kitchen.mamaput.example`. If one of the three differs, it's another origin.
3. **CORS**: This stands for **cross-origin resource sharing**. Browsers don't let a page read answers from another origin, unless that other server allows it. CORS is how a server says "I allow it".
4. **Preflight**: This is a small `OPTIONS` request that the browser sends first, to ask "may this page send the real request?"
5. **Rate limit**: This is a limit on how many requests a caller may send in some time. Too many get **429 Too Many Requests**.
6. **Token bucket**: This is a simple way to count for a rate limit. The bucket holds some tokens, each request takes one, and new tokens drip in slowly. If the bucket is empty, you wait.
7. **Reverse proxy**: This is a server that stands in front of ours, takes the requests from the internet and passes them on.

## Step 1: signs for the browser
<!-- bite: 7804bfdc-0bb9-46e7-a74b-a098f13496d6 -->

A filter can add headers to every answer. Create `shared/SecurityHeadersFilter.java`:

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
        response.setHeader("Cache-Control", "no-store");
        if (request.isSecure()) {
            response.setHeader("Strict-Transport-Security", "max-age=31536000");
        }
        chain.doFilter(request, response);
    }
}
```

What does each one tell the browser?

1. **`X-Content-Type-Options: nosniff`**: "Believe my `Content-Type`. Don't guess." Without it, a browser may decide that an uploaded "photo" is really a web page, and run the script inside.
2. **`X-Frame-Options: DENY`**: "Don't show me inside another website." This stops a trick where your page lies invisibly under somebody else's button.
3. **`Referrer-Policy: no-referrer`**: "When you follow a link from here, don't tell the next website which address you came from."
4. **`Cache-Control: no-store`**: "Don't keep a copy." Our answers hold tokens and people's orders, and since the last lesson one address can have two answers: the kitchen sees `portionsLeft` and Ada doesn't. A saved copy could reach the wrong person. It costs speed, because phones can't reuse the menu either. We start strict, and [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]] loosens it only where it's safe.
5. **`Strict-Transport-Security`**: "For the next year, only talk to me over HTTPS." We send it only on a secure connection, so you won't see it on your laptop. Be careful with it on a real website: you can't take it back quickly. If HTTPS breaks, browsers that saw this header refuse to open the site. Start with one day (`max-age=86400`), and raise it when all is well.

There's no `Content-Security-Policy`. That one protects web pages, and we send JSON. A strict one would also break our Swagger page.

## Step 1: the filters stand in a row
<!-- bite: eb1359b0-a0f9-4e76-bb17-006a3190cc8f -->

We'll soon have five filters, and their order matters. `@Order(1)` runs first. Give the two filters we already have a number too, and import `org.springframework.core.annotation.Order`. In `LogRequestsFilter`:

```java
@Component
@Order(1)
public class LogRequestsFilter extends OncePerRequestFilter {
```

And in `AuthenticateFilter`:

```java
@Component
@Order(5)
public class AuthenticateFilter extends OncePerRequestFilter {
```

| Order | Filter | Why here |
|---|---|---|
| 1 | `LogRequestsFilter` | on the outside, so it also logs requests that the others refuse |
| 2 | `SecurityHeadersFilter` | so refusals carry the headers too |
| 3 | `CorsFilter` | before the limit, or the dashboard couldn't read a 429 |
| 4 | `RateLimitFilter` | before the login check, which reads the database |
| 5 | `AuthenticateFilter` | last |

A filter without a number runs after all the numbered ones. That works, until there are two of them. So number them all.

## Step 2: CORS, and what it isn't
<!-- bite: 4b90ceec-0ba2-49cf-a2e6-8a1353b47962 -->

The most important sentence first: **CORS is not a lock on your API.** Only browsers care about it. `curl`, a phone app and an attacker's script never ask.

So what is it for? Say Ada has the kitchen dashboard open in one tab, and a page from `evil.example` in another. Browsers have a rule: a page may only read answers from its own origin. That rule protects Ada, and it's switched on by default.

But Mama's own dashboard lives at `https://kitchen.mamaput.example`, and our API lives at another address. To the browser, that's another origin too. So we have to say: "this one is mine, let it read." Add the list to `application.properties`:

```properties
mama.put.allowed-origins=${ALLOWED_ORIGINS:https://kitchen.mamaput.example,https://mamaput.example}
```

and create `shared/CorsConfig.java`:

```java
package com.mamaput.mamaput.shared;

import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;
import org.springframework.web.filter.CorsFilter;

@Configuration
public class CorsConfig {

    @Bean
    public FilterRegistrationBean<CorsFilter> corsFilter(
            @Value("${mama.put.allowed-origins}") List<String> allowedOrigins) {
        CorsConfiguration rules = new CorsConfiguration();
        rules.setAllowedOrigins(allowedOrigins);
        rules.setAllowedMethods(List.of("GET", "POST", "PATCH", "DELETE"));
        rules.setAllowedHeaders(List.of("Authorization", "Content-Type", "Api-Version", "Idempotency-Key"));
        rules.setExposedHeaders(List.of("Location", "Retry-After", "X-Request-Id", "Deprecation", "Sunset"));
        rules.setMaxAge(600L);

        UrlBasedCorsConfigurationSource everyPath = new UrlBasedCorsConfigurationSource();
        everyPath.registerCorsConfiguration("/**", rules);
        FilterRegistrationBean<CorsFilter> filter = new FilterRegistrationBean<>(new CorsFilter(everyPath));
        filter.setOrder(3);
        return filter;
    }
}
```

1. **`setAllowedOrigins`**: Only these websites.
2. **`setAllowedHeaders`**: Which headers a page may send us. `Authorization` carries the token. `Idempotency-Key` is for a lesson that comes soon.
3. **`setExposedHeaders`**: JavaScript can read only a few of our headers, unless we name more.
4. **`setMaxAge(600L)`**: The browser may remember the answer to a preflight for 10 minutes, and not ask each time.

Never write `"*"` here. It means every website on earth.

## Step 2: seeing what CORS does
<!-- bite: d2740864-e32f-43f0-8f80-774dc74d0f33 -->

![Three callers and one API. The kitchen dashboard is on our list, so its page may read the answer. A page on evil.example is not on the list, so Spring answers 403 Invalid CORS request. The phone app and curl send no Origin header, so CORS never looks at them, and only the login decides.](../../../images/sb6-cors.svg)

With `curl` we can pretend to be a browser, by sending the `Origin` header ourselves. The dashboard first, then a stranger. These are the lines that matter from a real run:

```text
curl -i http://localhost:8080/v2/menu/1 -H "Origin: https://kitchen.mamaput.example"
HTTP/1.1 200
Access-Control-Allow-Origin: https://kitchen.mamaput.example

curl -i http://localhost:8080/v2/menu/1 -H "Origin: https://evil.example"
HTTP/1.1 403
Invalid CORS request
```

Spring goes further than it has to. The browser would hide the answer from `evil.example` anyway, but Spring refuses to do the work at all.

And now you see why it isn't a lock. We just wrote any `Origin` we liked. An attacker with `curl` simply leaves it out.

## Step 3: a bucket of tokens
<!-- bite: 98c65a96-ab84-43a5-a2e1-4b38cb11a220 -->

How do we count requests fairly? The simplest idea is "600 in every 15 minutes, then start again from zero". But then somebody can send 600 at 11:59 and 600 more at 12:00.

A token bucket has no such edge. It starts full, with 600 tokens. Each request takes one. All the time, new ones drip in, one every 1.5 seconds. You can hurry for a moment, but you can't hurry for long. Create `shared/TokenBucket.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;

/** Holds up to `capacity` tokens. An empty bucket is full again after one window. */
public class TokenBucket {

    public record Take(boolean allowed, int remaining, long retryAfterSeconds) {
    }

    private final int capacity;
    private final double millisPerToken;
    private final Clock clock;
    private double tokens;
    private long updatedAt;

    public TokenBucket(int capacity, Duration window, Clock clock) {
        this.capacity = capacity;
        this.millisPerToken = (double) window.toMillis() / capacity;
        this.clock = clock;
        this.tokens = capacity;
        this.updatedAt = clock.millis();
    }

    /** Takes one token, if there is one. */
    public synchronized Take take() {
        refill();
        if (tokens < 1) {
            long wait = (long) Math.ceil((1 - tokens) * millisPerToken / 1000);
            return new Take(false, 0, wait);
        }
        tokens--;
        return new Take(true, (int) tokens, 0);
    }

    /** Puts one token back. */
    public synchronized void giveBack() {
        refill();
        tokens = Math.min(capacity, tokens + 1);
    }

    public synchronized boolean isFull() {
        refill();
        return tokens >= capacity;
    }

    private void refill() {
        long now = clock.millis();
        long passed = Math.max(0, now - updatedAt);   // a computer's clock is sometimes set back a little
        tokens = Math.min(capacity, tokens + passed / millisPerToken);
        updatedAt = now;
    }
}
```

Nothing really drips, by the way. We only remember when we last looked, and work out how much would have dripped since. The clock comes from outside, so that a test can turn it forward instead of waiting 15 minutes.

**Is there a library for this?** Yes, Bucket4j, and it's good. We write our own because it's one small class and you should see how it works once. When several copies of our app must share the buckets, a library starts to pay for itself.

## Step 3: one bucket for each caller
<!-- bite: a671ed6f-4a75-43f7-9dac-00f2d7bdd239 -->

Everybody needs their own bucket. `shared/TokenBuckets.java` hands them out:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** One bucket for each key, such as an address or an email. */
public class TokenBuckets {

    private static final long TIDY_EVERY_MILLIS = 60_000;

    private final Map<String, TokenBucket> buckets = new ConcurrentHashMap<>();
    private final int capacity;
    private final Duration window;
    private final Clock clock;
    private volatile long tidiedAt;

    public TokenBuckets(int capacity, Duration window, Clock clock) {
        this.capacity = capacity;
        this.window = window;
        this.clock = clock;
        this.tidiedAt = clock.millis();
    }

    public TokenBucket of(String key) {
        tidy();
        return buckets.computeIfAbsent(key, k -> new TokenBucket(capacity, window, clock));
    }

    /** A full bucket is the same as a new one, so we can forget it. */
    private void tidy() {
        long now = clock.millis();
        if (now - tidiedAt >= TIDY_EVERY_MILLIS) {
            tidiedAt = now;
            buckets.values().removeIf(TokenBucket::isFull);
        }
    }

    int size() {
        return buckets.size();
    }
}
```

Look at `tidy`. Without it, the app would keep a bucket for every address it ever saw. An attacker could fill our memory just by coming from many addresses, and the limit would become the attack. A full bucket holds no news, so once a minute we throw those away.

A refusal needs its own kind and its own exception. In `ErrorKind`, add this before `BUSY`:

```java
    TOO_MANY_REQUESTS(429),
```

`shared/TooManyRequestsException.java`:

```java
package com.mamaput.mamaput.shared;

public class TooManyRequestsException extends ApiException {

    private final long retryAfterSeconds;

    public TooManyRequestsException(String message, long retryAfterSeconds) {
        super(ErrorKind.TOO_MANY_REQUESTS, "too-many-requests", message);
        this.retryAfterSeconds = retryAfterSeconds;
    }

    public long retryAfterSeconds() {
        return retryAfterSeconds;
    }
}
```

And in `ApiErrors`, one more method, so the answer also says when to come back:

```java
    @ExceptionHandler(TooManyRequestsException.class)
    public ResponseEntity<Problem> tooManyRequests(TooManyRequestsException ex) {
        ResponseEntity<Problem> answer = apiError(ex);
        return ResponseEntity.status(answer.getStatusCode())
                .headers(answer.getHeaders())
                .header("Retry-After", String.valueOf(ex.retryAfterSeconds()))
                .body(answer.getBody());
    }
```

## Step 4: a limit for every address
<!-- bite: 604d79c3-3f31-486a-bced-1e52a51f2077 -->

Now the filter, `shared/RateLimitFilter.java`:

```java
package com.mamaput.mamaput.shared;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.time.Clock;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;

@Component
@Order(4)
public class RateLimitFilter extends OncePerRequestFilter {

    private final int limit;
    private final TokenBuckets callers;
    private final HandlerExceptionResolver errors;

    public RateLimitFilter(@Value("${mama.put.requests-per-address}") int limit,
                           @Qualifier("handlerExceptionResolver") HandlerExceptionResolver errors) {
        this.limit = limit;
        this.callers = new TokenBuckets(limit, Duration.ofMinutes(15), Clock.systemUTC());
        this.errors = errors;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        TokenBucket.Take take = callers.of(request.getRemoteAddr()).take();
        response.setHeader("RateLimit-Limit", String.valueOf(limit));
        response.setHeader("RateLimit-Remaining", String.valueOf(take.remaining()));
        if (take.allowed()) {
            chain.doFilter(request, response);
        } else {
            // Thrown from a filter, this would never reach ApiErrors. So we hand it over ourselves.
            errors.resolveException(request, response, null, new TooManyRequestsException(
                    "You're sending requests too quickly. Wait a little and try again.",
                    take.retryAfterSeconds()));
        }
    }
}
```

The two numbers go into `application.properties`. The second one is for the next step:

```properties
mama.put.requests-per-address=${REQUESTS_PER_ADDRESS:600}
mama.put.passwords-per-address=${PASSWORDS_PER_ADDRESS:60}
```

600 in 15 minutes is 40 a minute. A person who scrolls through a menu doesn't come near it.

**Why `errors.resolveException` and not `throw`?** A filter stands outside Spring MVC. An exception thrown here never reaches `ApiErrors`, and the client would get a plain error page. So we take the exception to Spring's own error handler by hand, and `ApiErrors` answers as usual.

We sent 640 requests as fast as we could, each with another made-up address in `X-Forwarded-For`. It didn't help us: 117 of them got 429. (Some of the 600 tokens were already used by earlier requests.)

## Step 5: a stricter limit for passwords
<!-- bite: cdffb30e-6b45-483b-81fb-1e5917fc88e7 -->

40 requests a minute is far too much for guessing passwords. So logins get two more limits, in `auth/PasswordLimits.java`:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.TokenBucket;
import com.mamaput.mamaput.shared.TokenBuckets;
import com.mamaput.mamaput.shared.TooManyRequestsException;
import java.time.Clock;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class PasswordLimits {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    private final TokenBuckets attempts;
    private final TokenBuckets guesses = new TokenBuckets(5, WINDOW, Clock.systemUTC());

    public PasswordLimits(@Value("${mama.put.passwords-per-address}") int perAddress) {
        this.attempts = new TokenBuckets(perAddress, WINDOW, Clock.systemUTC());
    }

    /** Every login and sign-up counts, because each one makes us hash a password. */
    public void countAttempt(String address) {
        take(attempts.of(address), "Too many logins from your network. Wait a little and try again.");
    }

    /** Call this before checking the password, so guesses that arrive together are all counted. */
    public void countGuess(String email) {
        take(guesses.of(email), "Too many wrong passwords. Wait a little and try again.");
    }

    /** The guess was right, or we never checked it. */
    public void forgetGuess(String email) {
        guesses.of(email).giveBack();
    }

    private static void take(TokenBucket bucket, String message) {
        TokenBucket.Take take = bucket.take();
        if (!take.allowed()) {
            throw new TooManyRequestsException(message, take.retryAfterSeconds());
        }
    }
}
```

1. **Five wrong passwords for one email.** After that, one more try every 3 minutes. It counts by email and not by address, because an attacker can use many addresses for one account.
2. **60 logins and sign-ups from one address.** This is for the other attack: one computer that tries a different email each time, just to keep us hashing.

The controller counts the attempt, because only the controller knows the address. `AuthController` gets `PasswordLimits` through its constructor, and `login` becomes:

```java
    @PostMapping("/login")
    public ResponseEntity<Envelope<TokenPair>> login(HttpServletRequest request,
                                                     @Valid @RequestBody LoginRequest input) {
        limits.countAttempt(request.getRemoteAddr());
        return ResponseEntity.ok(new Envelope<>(authService.login(input), null));
    }
```

`signup` gets the same new parameter and the same first line.

The message for an email that doesn't exist is the same as for a real one. Otherwise the limit would tell an attacker who has an account.

## Step 5: count first, check after
<!-- bite: e92d317a-c51f-480c-a03e-4853a854fef8 -->

When should we count a wrong password? "After we know it's wrong" sounds right. It isn't.

Checking a password takes a third of a second. If 20 guesses arrive in the same moment, all 20 look at the bucket before the first one is known to be wrong. All 20 see a full bucket, and all 20 get in. We built it that way first, to see it, and sent 20 wrong passwords for one email at once:

```text
count after checking:   20 times 401                  8.8 seconds
count before checking:   5 times 401, 15 times 429    2.7 seconds
```

So take the token first, and give it back if the password was right. `AuthService` gets `PasswordLimits` as its last constructor argument, and `login` starts like this:

```java
    public TokenPair login(LoginRequest input) {
        limits.countGuess(input.email());   // before the slow work, or a crowd slips through together
        User user = users.findByEmail(input.email()).orElse(null);
        String stored = user == null ? dummyHash : user.passwordHash();
        boolean passwordOk;
        try {
            passwordOk = passwordEncoder.matches(input.password(), stored);
        } catch (LoginBusyException ex) {
            limits.forgetGuess(input.email());   // nobody checked it
            throw ex;
        }
        if (user == null || !passwordOk) {
            throw new WrongEmailOrPasswordException();
        }
        limits.forgetGuess(input.email());
```

The rest stays as it was. The 15 refused guesses never reached the password check, so nobody waited for them. This is the same lesson as the last plate of jollof: when many arrive together, **take your place first, then do the work**.

## Step 5: a test for the crowd
<!-- bite: 07e6d06b-b76d-4f11-9e59-16553249f46f -->

Save this as `LoginLimitTest.java` in the `auth` test folder. The encoder in it is a fake that counts how often it's asked:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.shared.ApiException;
import java.util.List;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.password.PasswordEncoder;

class LoginLimitTest {

    private final AtomicInteger checked = new AtomicInteger();

    /** Counts the checks. It takes a moment for each one, like the real encoder. */
    private final PasswordEncoder encoder = new PasswordEncoder() {
        @Override
        public String encode(CharSequence password) {
            return "hash of " + password;
        }

        @Override
        public boolean matches(CharSequence password, String stored) {
            checked.incrementAndGet();
            try {
                Thread.sleep(50);
            } catch (InterruptedException ex) {
                throw new IllegalStateException(ex);
            }
            if (password.equals("busy")) {
                throw new LoginBusyException();
            }
            return stored.equals("hash of " + password);
        }
    };

    private final UsersRepository users = new InMemoryUsersRepository();
    private final AuthService auth = new AuthService(users, new InMemoryRefreshTokensRepository(),
            new AccessTokensConfig().accessTokens("a-test-secret-of-at-least-32-characters"), encoder,
            new PasswordLimits(60));

    private String loginCode(String password) {
        try {
            auth.login(new LoginRequest("ada@example.com", password));
            return "ok";
        } catch (ApiException ex) {
            return ex.code();
        }
    }

    @Test
    void twentyWrongPasswordsAtOnceCheckOnlyFive() {
        ConcurrentLinkedQueue<String> answers = new ConcurrentLinkedQueue<>();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 20; i++) {
                threads.submit(() -> answers.add(loginCode("wrong-password")));
            }
        }
        assertEquals(5, checked.get());
        assertEquals(15, answers.stream().filter("too-many-requests"::equals).count());
    }

    @Test
    void rightPasswordsAndBusyAnswersAreNotCounted() {
        users.create("ada@example.com", "Ada", "hash of jollof-is-life");
        for (int i = 0; i < 6; i++) {
            assertEquals("ok", loginCode("jollof-is-life"));
            assertEquals("login-busy", loginCode("busy"));
        }
        for (String expected : List.of("wrong-email-or-password", "wrong-email-or-password", "wrong-email-or-password",
                "wrong-email-or-password", "wrong-email-or-password", "too-many-requests")) {
            assertEquals(expected, loginCode("wrong-password"));
        }
        assertEquals("too-many-requests", loginCode("jollof-is-life"));   // now even the right one must wait
    }
}
```

`AuthServiceTest` needs one change: pass `new PasswordLimits(60)` as the last argument of `new AuthService(...)`. No other test changes, and no route was added, so both counts stay at 36.

Now try it yourself. Start the app, and guess six times:

```bash
for i in 1 2 3 4 5 6; do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8080/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email":"ada@example.com","password":"wrong-password"}'
done
```

Five times 401, then 429. Now log in with Ada's *right* password. What do you expect?

## What the limits cost us
<!-- bite: 10de49b2-40a7-4b88-b4e0-1324fda2eddf -->

![Three limits on the way to a login. First, every address has 600 requests in 15 minutes. Then, every address has 60 logins and sign-ups in 15 minutes. Then, every email has 5 wrong passwords, and one more every 3 minutes. An empty bucket at any of them gives 429 with Retry-After, before any password is hashed. Only then is the password checked.](../../../images/sb6-rate-limits.svg)

Ada's right password also got 429, with `Retry-After: 178`. A limit can't tell Ada from the person who is guessing. So somebody who knows her email can **lock her out** by guessing wrong again and again. Her phone stays logged in, because its refresh token doesn't need a password. But a new phone would have to wait. Many real apps solve this with a link sent by email.

There are three more things to know:

1. **Many people can share one address.** A whole campus, or thousands of phones on one mobile network, can look like one caller to us. If 60 of them log in within 15 minutes, number 61 must wait. If you see that happen, raise the number.
2. **It's not enough against many computers.** We sent logins with different emails from one address. Before the limit stopped us, our two hashing places were busy for 11 seconds. An attacker with a thousand addresses can do that a thousand times. Companies like Cloudflare sell protection against that size of attack.
3. **The buckets live in memory.** Restart the app and they're full again. Run three copies, and each one counts for itself. [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]] gives them one shared place.

## Whose address is it?
<!-- bite: c57e07f3-74dc-433d-850f-e690799a1b28 -->

`request.getRemoteAddr()` is the computer that is connected to us. Today that's the caller.

Later a reverse proxy will stand in front of the app. Then *every* request comes from the proxy's address, and all customers share one bucket. One busy lunch hour would lock everybody out. The proxy writes the real address into a header, `X-Forwarded-For`, and Spring can read it if you set `server.forward-headers-strategy`.

So why not switch that on now? Because anybody can write that header. If we believed it today, an attacker could send a new made-up address each time, and get a full bucket each time. **Believe `X-Forwarded-For` only when your own proxy wrote it.** We'll switch it on in the lesson that adds the proxy, and not a day earlier.

## The Java in this lesson
<!-- bite: 2f831a0d-b3db-4d8c-937f-db33e771087f -->

1. **`@Order(2)`**: The place of a filter in the row. Lower numbers run first.
2. **`FilterRegistrationBean`**: Spring wrote `CorsFilter`, so we can't put `@Order` on it. This wrapper carries the number.
3. **`synchronized`**: Only one thread at a time may be inside these methods of one bucket. Otherwise two requests could take the same last token.
4. **`computeIfAbsent(key, ...)`**: "Give me the bucket for this key, and make one if there's none." It happens in one step, so two threads never make two.
5. **`volatile`**: When one thread changes `tidiedAt`, the others see it straight away.
6. **`@Qualifier("handlerExceptionResolver")`**: Spring has more than one bean of this type. This says which one we mean, by its name.
7. **`${ALLOWED_ORIGINS:https://...}`**: Use the environment variable if there is one, and otherwise what comes after the colon.

## Your project so far
<!-- bite: 464cc22e-0c0b-41fc-bb46-3838dfd45b18 -->

```text
mama-put/
└── src/
    ├── main/resources/application.properties   ← + our websites, and the two limits
    ├── main/java/com/mamaput/mamaput/
    │   ├── shared/
    │   │   ├── SecurityHeadersFilter.java      ← NEW
    │   │   ├── CorsConfig.java                 ← NEW: which websites may read our answers
    │   │   ├── TokenBucket.java · TokenBuckets.java   ← NEW
    │   │   ├── RateLimitFilter.java            ← NEW: 600 requests for each address
    │   │   ├── TooManyRequestsException.java   ← NEW
    │   │   ├── ErrorKind.java                  ← + 429
    │   │   ├── ApiErrors.java                  ← + Retry-After
    │   │   └── LogRequestsFilter.java          ← + @Order(1)
    │   └── auth/
    │       ├── PasswordLimits.java             ← NEW: 60 for each address, 5 for each email
    │       ├── AuthController.java             ← counts the attempt
    │       ├── AuthService.java                ← counts the guess before it checks
    │       └── AuthenticateFilter.java         ← + @Order(5)
    └── test/java/com/mamaput/mamaput/auth/
        ├── LoginLimitTest.java                 ← NEW
        └── AuthServiceTest.java                ← + new PasswordLimits(60)
```

## Common pitfalls
<!-- bite: 39aa66c9-e26c-4d96-b8a9-29d6eac8a95d -->

1. **Thinking CORS protects the API.** It only tells browsers which pages may read. Logins and permissions protect the API.
2. **Allowing every origin with `"*"`.** List your own websites.
3. **Counting a wrong password after checking it.** A crowd gets through together. Count first.
4. **Believing `X-Forwarded-For` without a proxy.** Then attackers choose their own address.
5. **Throwing from a filter.** `ApiErrors` never sees it.
6. **Never throwing old buckets away.** The app's memory fills up.

## Check your understanding
<!-- bite: 8d570f02-10d0-4b65-bf25-b6f54fcff36c -->

Try each one before you open the answer.

1. <!-- q: mcq id="1326a0ca" -->
   A phone app and `curl` both call `GET /orders` with Ada's token. Does CORS affect either?

   - [x] No; CORS only applies to browser pages
   - [ ] Yes, both are blocked without an allow-listed origin
   - [ ] Only curl is blocked
   - [ ] Only the phone app is blocked

   <details><summary>Answer</summary>

   Neither of them is a page in a browser, and neither sends an `Origin`. Only the login, the permissions and the rate limits apply.

   </details>

2. <!-- q: open id="7a4f4c41" -->
   Why do we take a token *before* checking the password, and give it back when the password was right?

   <details><summary>Answer</summary>

   Checking takes a third of a second. If we counted afterwards, 20 guesses that arrive together would all see a full bucket and all be checked. Giving the token back means that logging in correctly costs Ada nothing.

   </details>

3. <!-- q: exact id="ae55fe61" answer="40" -->
   The general limit is 600 requests in 15 minutes for each address. How many a minute is that?

   <details><summary>Answer</summary>

   600 / 15 = 40.

   </details>

4. <!-- q: exact id="549bd251" answer="180" -->
   The bucket for one email holds 5 tokens and fills up in 900 seconds. It's empty now. How many seconds until the next guess is allowed?

   <details><summary>Answer</summary>

   900 / 5 = 180 seconds. That's 480 guesses in a whole day, far too few for a password of ten characters.

   </details>

5. <!-- q: open id="fecd094b" -->
   Our app has no proxy in front of it. What could an attacker do if we believed `X-Forwarded-For` anyway?

   <details><summary>Answer</summary>

   They could write a new made-up address into every request. Each address gets a fresh, full bucket, so the limit would never stop them.

   </details>

6. <!-- q: open id="5c1e7a90" -->
   Somebody dislikes Ada and knows her email. How can they use our login limit against her, and what can she still do?

   <details><summary>Answer</summary>

   They send a wrong password every few minutes, so her bucket stays empty and even her right password gets 429. Her phone keeps working, because it renews its login with a refresh token and not with the password. Logging in on a new phone doesn't work until they stop.

   </details>

## Practice
<!-- bite: c0422f99-b0ab-468e-a872-02e0260c5dd6 -->

1. Move `limits.countGuess(...)` in `AuthService.login` to just before `throw new WrongEmailOrPasswordException()`, and run `LoginLimitTest`. How many passwords were checked? Put it back.
2. Start the app with `REQUESTS_PER_ADDRESS=10` and call `GET /v2/menu` twelve times. Look at `RateLimit-Remaining` and `Retry-After`.
3. Open any website, open the browser's console and run `fetch("http://localhost:8080/v2/menu").then(r => r.json())`. Read the error.

**Done when** the test failed and told you why, the eleventh request got 429, and the browser refused to show you the menu.

## Before moving on
<!-- bite: f34034d4-0978-4b16-af9f-2552a93d565c -->

Browsers now know the rules, only Mama's own websites can read our answers, and guessing passwords is hopeless.

But nothing limits how *big* or how *slow* a request may be. And Mama wants photos on the menu, which means taking files from outside.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Security 2: Limits, Uploads and the Boring Things]]. We limit the size and time of a request, and check that a photo really is a photo.

## Related
<!-- bite: b4bb22aa-2556-4772-bcd3-a1b00ccf2cb4 -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Previous: Authorization 2]]
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] · [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]]: the ideas in any framework

## About this lesson
<!-- bite: b90ced4f-8bc4-4e37-a7f9-04f08092083e -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6, with 256 MB for the app. All the tests pass, and the answers and times shown are from real runs. We built the version that counts after checking and watched all 20 guesses get in. **Not run:** the browser part of practice task 3 (we sent the `Origin` header with `curl` instead), and `Strict-Transport-Security`, which needs an HTTPS connection.
- **Level:** Intermediate → Advanced. Lesson 32, part 1 of 2 on security, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers security headers, the order of filters, CORS, token buckets, a limit for each address, and login limits that hold when many guesses arrive together.
