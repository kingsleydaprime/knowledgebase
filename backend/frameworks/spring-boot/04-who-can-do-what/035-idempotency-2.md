---
id: 67553e25-0e46-4163-a38b-373b9be87b44
---

# Idempotency 2: Replays, Races and a Database Backstop

**The idempotency filter sits in front of `POST /orders` and decides, for every request with a key, whether to do the work or answer from memory.**

## Before you start
<!-- bite: 5d7ef500-3328-4314-99b5-3ac776b59072 -->

You should have the `idempotency_keys` table and the `IdempotencyStore` from [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Idempotency 1]].

After this lesson you will be able to:

1. Place the idempotency filter in this subject's chain — argued against the interceptor alternative and against sitting before the auth filter — and say why that ordering gives us real identity for free.
2. Handle all four cases: run, replay, in-progress, reused-for-different-bytes, fingerprinting the raw body bytes.
3. Know exactly which answers get stored (under 400 only — pinned against Express below), and back the money path with the unique constraint in the order's own transaction.

## What the filter decides
<!-- bite: 77f754ed-35d7-4a47-ad60-7725d043667a -->

The store can claim a key and remember an answer. So what should a retry get when the first request finished, when it's still running, or when the body changed, and what if the server crashes before the answer is saved? It runs outside MVC and decides using the key's state and the request's fingerprint.

This is part 2 of 2. We write the filter, add the database backstop, try every case with `curl`, and finish with the client's half of the deal.

## Where we stopped
<!-- bite: 20b5a08a-ab63-4eaf-b101-bc65e29b9d79 -->

Part 1 built the store. `POST /orders` doesn't use it yet, so Ada's retry from the tunnel still makes a second order.

## Step 1: placement — the decision this lesson exists to argue
<!-- bite: cf23a7a3-8c6f-4f8b-add1-96e000cde662 -->

Three honest homes offer themselves, and two are wrong for specific reasons. Naming them is the lesson:

1. **A handler interceptor** (the gate's home). Tempting: interceptors run inside MVC, so refusals can *throw into the advice* like the gate does, and `afterCompletion` could store the answer on the way out. Rejected, for two mechanical reasons: the fingerprint must be taken from the raw body *before* Jackson binds `@RequestBody`, and an interceptor that reads the input stream breaks that binding unless a body-caching filter already wrapped the request — so the filter is needed anyway; and `afterCompletion` sees the status but not the response *body* (it has already gone to the client), so capturing the answer needs a response-caching wrapper filter too. An interceptor would split claim, capture and completion across two homes for no gain.
2. **A filter *before* `AuthenticateFilter`, peek-verifying the token** (the Flask sibling's WSGI shape, where the middleware sits outside the request context and has no other identity to read). In Spring this buys nothing and costs a second verification site: the peek would run `AccessTokens.verify` duplicating Authentication 3's filter, and the two sites could drift. Flask peeked because its middleware layer genuinely has no `g.current_user` to read. **Our filters share one servlet chain, so ordering-after gives us the already-verified identity for free.**
3. **A filter *after* `AuthenticateFilter`, reading the stashed attribute (this subject's choice).** The verify-and-stash filter from Authentication 3 never throws; it attaches the `AuthUser` (role re-read from the database) as the `currentUser` request attribute. Our filter scopes its claim by exactly that attribute — a *scoping read* that grants nothing: anonymous and bad-token requests pass through unclaimed and the gate interceptor inside MVC produces the proper 401s, unchanged. One verification site, one identity, no placeholder claims.

So the chain's numbers become a stated contract (Security 1 numbered the first three; Authentication 3's filter gains its number now, in this same change):

| Order | Filter | Job on the way in |
|---|---|---|
| 1 | `LogRequestsFilter` | request ID, timer, the log line on the way out |
| 2 | `SecurityHeadersFilter` | the Security 1 headers |
| 3 | `RateLimitFilter` | the general bucket, before identity exists |
| 4 | `AuthenticateFilter` | verify-and-stash, never throws (`@Order(4)` added) |
| 5 | `IdempotencyFilter` | claim, fingerprint, replay — before routing or binding |

## Seeing the four cases
<!-- bite: 96126e7a-1e62-4799-8e4f-7fe74198e11a -->

Every scoped request with a key ends in exactly one of these four places.

![The four cases for an Idempotency-Key: a new key is claimed and the work runs; a finished key with the same fingerprint replays the stored answer; a key still in progress gets 409 request-in-progress with Retry-After 2; a key reused with different bytes gets 422 idempotency-key-reused; any answer of 400 or more releases the key instead of storing it.](../../../images/sb6-idempotency-cases.svg)

## Step 2: the filter
<!-- bite: 2c8e9b34-43a2-4c92-906f-27acbae333b9 -->

`shared/IdempotencyFilter.java`. The fingerprint is over **raw bytes** — method, space, path, newline, then the exact body bytes — because that is the only version of "the same request" a filter outside MVC can honestly swear to before Jackson parses anything (reformatted JSON with the same content is a *different* request here; pinned against Express's stable-JSON fingerprint in the walk-through below). The body is read once, fingerprinted, and re-served from a cached wrapper so the `@RequestBody` binding downstream reads exactly what arrived:

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.AuthenticateFilter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ReadListener;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletInputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletRequestWrapper;
import jakarta.servlet.http.HttpServletResponse;
import java.io.BufferedReader;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.regex.Pattern;
import org.springframework.core.annotation.Order;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.util.ContentCachingResponseWrapper;

@Component
@Order(5)
public class IdempotencyFilter extends OncePerRequestFilter {

    private static final Pattern KEY_PATTERN = Pattern.compile("^[A-Za-z0-9_-]{8,128}$");

    private final IdempotencyStore store;
    private final ObjectMapper objectMapper;

    public IdempotencyFilter(IdempotencyStore store, ObjectMapper objectMapper) {
        this.store = store;
        this.objectMapper = objectMapper;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        if (!"POST".equals(request.getMethod()) || !"/orders".equals(request.getRequestURI())) {
            chain.doFilter(request, response);
            return;
        }
        if (!(request.getAttribute(AuthenticateFilter.CURRENT_USER) instanceof AuthUser user)) {
            chain.doFilter(request, response);   // anonymous: claim nothing, the gate answers 401
            return;
        }

        byte[] rawBody = request.getInputStream().readAllBytes();
        String key = request.getHeader("Idempotency-Key");
        if (key == null) {
            writeProblem(response, request, 400, "idempotency-key-required", "Idempotency key required",
                    "Send an Idempotency-Key header: a new random value for each action, "
                            + "the same value on every retry.");
            return;
        }
        if (!KEY_PATTERN.matcher(key).matches()) {
            writeProblem(response, request, 400, "bad-idempotency-key", "Bad idempotency key",
                    "Idempotency-Key must be 8 to 128 letters, digits, '-' or '_'.");
            return;
        }

        String fingerprint = fingerprint(request.getMethod(), request.getRequestURI(), rawBody);
        switch (store.claim(user.id(), key, fingerprint)) {
            case IdempotencyStore.Existing existing -> {
                IdempotencyStore.IdempotencyRecord record = existing.record();
                if (!record.fingerprint().equals(fingerprint)) {
                    writeProblem(response, request, 422, "idempotency-key-reused", "Idempotency key reused",
                            "This Idempotency-Key was already used for a different request. "
                                    + "Use a new key for a new action.");
                    return;
                }
                if (record.state() == IdempotencyStore.State.IN_PROGRESS) {
                    response.setHeader("Retry-After", "2");
                    writeProblem(response, request, 409, "request-in-progress", "Request in progress",
                            "The same request is still being processed. Try again in a moment.");
                    return;
                }
                response.setStatus(record.responseStatus());
                record.responseHeaders().forEach(response::setHeader);
                response.setHeader("Idempotent-Replayed", "true");
                response.getOutputStream()
                        .write(record.responseBody().getBytes(StandardCharsets.UTF_8));
                return;
            }
            case IdempotencyStore.Claimed claimed -> {
                // We own this key: fall through and run the request.
            }
        }

        ContentCachingResponseWrapper capturing = new ContentCachingResponseWrapper(response);
        chain.doFilter(new CachedBodyRequest(request, rawBody), capturing);

        int status = capturing.getStatus();
        if (status >= 400) {
            store.release(user.id(), key);
        } else {
            store.complete(user.id(), key, status,
                    new String(capturing.getContentAsByteArray(), StandardCharsets.UTF_8),
                    keptHeaders(capturing));
        }
        capturing.copyBodyToOutput();
    }

    static String fingerprint(String method, String path, byte[] body) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            digest.update((method + " " + path + "\n").getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(digest.digest(body));
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 unavailable", ex);
        }
    }

    private static Map<String, String> keptHeaders(ContentCachingResponseWrapper capturing) {
        Map<String, String> kept = new LinkedHashMap<>();
        for (String name : capturing.getHeaderNames()) {
            String lower = name.toLowerCase();
            if (lower.equals("content-type") || lower.equals("location")) {
                kept.put(lower, capturing.getHeader(name));
            }
        }
        return kept;
    }

    /** Outside the DispatcherServlet the advice cannot build this answer — the filter owns it,
     *  request ID included (the RateLimitFilter pattern from Security 1). */
    private void writeProblem(HttpServletResponse response, HttpServletRequest request,
                              int status, String code, String title, String detail)
            throws IOException {
        Object requestId = request.getAttribute("requestId");
        Problem body = new Problem("https://mamaput.ng/problems/" + code, title, status, detail,
                code, requestId == null ? null : requestId.toString(), null);
        response.setStatus(status);
        response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
        objectMapper.writeValue(response.getOutputStream(), body);
    }

    /** Re-serves the fingerprinted bytes so Jackson binds exactly what arrived. */
    private static final class CachedBodyRequest extends HttpServletRequestWrapper {

        private final byte[] body;

        CachedBodyRequest(HttpServletRequest request, byte[] body) {
            super(request);
            this.body = body;
        }

        @Override
        public ServletInputStream getInputStream() {
            ByteArrayInputStream in = new ByteArrayInputStream(body);
            return new ServletInputStream() {
                @Override
                public int read() {
                    return in.read();
                }

                @Override
                public boolean isFinished() {
                    return in.available() == 0;
                }

                @Override
                public boolean isReady() {
                    return true;
                }

                @Override
                public void setReadListener(ReadListener listener) {
                    throw new IllegalStateException("async reads are not supported here");
                }
            };
        }

        @Override
        public BufferedReader getReader() throws IOException {
            return new BufferedReader(new InputStreamReader(getInputStream(), StandardCharsets.UTF_8));
        }
    }
}
```

Walk through it:

1. **Scope first.** Only `POST /orders` is wrapped; everything else passes through byte-for-byte untouched.
2. **Identity by scoping read.** No `currentUser` attribute — anonymous or bad token — claims nothing, and Authentication 3's gate produces the 401 inside MVC. The filter grants nothing; it only reads who was already verified.
3. **The body is read once, fingerprinted raw, and replayed** from the cached wrapper. Multipart requests never reach here (scope is one JSON route), which is why the simple byte array is safe.
4. **The key is checked like any input**: required on this route, sensible shape. A UUID fits.
5. **The switch is exhaustive with no `default`** — the sealed `Claim` from part 1. Add a third outcome to the store tomorrow and this file refuses to compile until the filter handles it.
6. **Replays** send the stored status, body bytes and kept headers, plus `Idempotent-Replayed: true` so the client (and you, debugging) can see it was a replay.
7. **When we own the claim**, the downstream response is captured whole by Spring's `ContentCachingResponseWrapper` (JSON orders are small; the scope check keeps this to one route). Then the decision by status — and here the pin matters, stated against the sibling that disagrees: **store only answers under 400; any answer of 400 or more releases the key.** Express stores 4xx answers and replays them. This subject follows the Flask/FastAPI line instead, deliberately: a `dish-unavailable` refusal is a transient fact about the pot, not a permanent answer about the request — release, and the same key succeeds after a restock. Malformed JSON walks the same path end to end: claimed, the advice answers `400 malformed-json`, the claim is released, and a corrected retry under the same key can succeed. 5xx releases for Express's own reason, which everyone shares: our failure might be momentary.
8. **Raw-bytes strictness, stated plainly:** `{"dishId":1}` and `{"dishId": 1}` are *different* requests here, so a client that re-serialises its JSON per retry will 422 against itself. Real clients store the payload they sent and resend it verbatim; the failure is loud in development, never silent in production.

And the route only gains the key pass-through (the header the filter already validated):

```java
    @PostMapping
    @RequiresLogin
    public ResponseEntity<Envelope<Order>> placeOrder(
            AuthUser currentUser,
            @RequestHeader(value = "Idempotency-Key", required = false) String idempotencyKey,
            @Valid @RequestBody PlaceOrder input) {
        Order order = ordersService.place(currentUser, input, idempotencyKey);
        return ResponseEntity.status(201)
                .header("Location", "/orders/" + order.id())
                .body(new Envelope<>(order, null));
    }
```

(`required = false` is the honest spelling for the pass-through order of operations: the gate refuses anonymous callers before argument resolution, and for a logged-in caller the filter has already refused a missing key — so inside this handler the value is present. `OrdersService.place` gains the key as its third argument, after Authentication 3's actor and input, and passes it to the repository's taking statement below.)

## Step 3: the second layer, in the database
<!-- bite: fd9b64d2-eb00-4756-bee4-f3cab777205b -->

The filter stores the answer *after* it has been sent. What if the server crashes in the gap: the order is committed, but `complete` never runs? The key stays `in_progress` — until the 60-second takeover lets a retry claim it again, run the handler, and threaten a second order. That's what the unique index from `V010` is for. The key also travels into the order itself, inside the taking transaction from Data with PostgreSQL 3 (the guarded portions take is unchanged; only the insert gains the key and its conflict arm):

```java
        List<Order> inserted = jdbc.query(
                "INSERT INTO orders (dish_id, quantity, total_naira, customer_id, idempotency_key) "
                        + "VALUES (:dishId, :quantity, :total, :customerId, :key) "
                        + "ON CONFLICT (customer_id, idempotency_key) "
                        + "WHERE idempotency_key IS NOT NULL DO NOTHING RETURNING *",
                params, ROW_MAPPER);
        if (inserted.isEmpty()) {
            // Same customer, same key: this order already exists. Throwing rolls the
            // portions take back with the rest of the transaction.
            throw new DuplicateOrderException();
        }
```

`DuplicateOrderException` is a runtime exception (the transaction rolls back when the template rethrows it). The repository method, which drives its own transaction template around take-plus-insert, catches it *outside* that template, then looks the existing order up by `(customer_id, idempotency_key)` in a fresh read and returns it — so the service and controller answer a normal `201` for the original order, portions taken exactly once. The in-memory twin checks its map for the pair first and returns the existing order without taking portions at all: different mechanics, the same visible effect, which is the twin's whole job.

That's the pattern for anything involving money: **the key lives in the same transaction as the effect it protects.** The table of answers makes retries smooth; the constraint makes duplicates impossible.

## Trying it
<!-- bite: f0d00fee-1202-4038-b679-e57830100ad9 -->

```bash
KEY=$(python3 -c "import uuid; print(uuid.uuid4())")

curl -si -X POST http://localhost:8080/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dishId":1,"quantity":2}' | head -1
# HTTP/1.1 201 Created

# The "retry": exactly the same request, same key, same bytes
curl -si -X POST http://localhost:8080/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dishId":1,"quantity":2}' | grep -E "HTTP|Replayed|\"id\""
```

Predict before you run the second one: what status, which order id, and how many portions are left? It answers `201` again, with `Idempotent-Replayed: true` and **the same order id**, and the portions only went down once.

Then:

1. Same key, `"quantity":5`. Predict: 422 `idempotency-key-reused`.
2. No key at all. Predict: 400 `idempotency-key-required`.
3. No token at all, no key. Predict: 401 `login-required` — the filter claimed nothing, the gate answered.
4. Two copies of the first request with a **new** key, sent at the same moment (`&`). Predict: one 201, and the other either a 409 `request-in-progress` or a replayed 201. Never two orders.
5. Order a finished dish (422), restock it, retry with the **same** key. Predict: 201 — the refusal released the key instead of being stored.

## What the client must do
<!-- bite: 7566c799-11b4-4911-90b0-494e984a2922 -->

Idempotency is a promise between both sides. The phone app's half:

1. **Make a new key when the customer acts**, not per request. One tap of "Place order" is one key.
2. **Reuse that key on every retry** of that action, even after an app restart if it can (save it with the unsent order) — and resend the **exact bytes** first sent, because the fingerprint is over raw bytes.
3. **Retry with growing gaps**: wait 1 second, then 2, then 4, with a little randomness, so a struggling server isn't hammered by every phone at once. Calling Other Services Safely 1 builds exactly this for our own services.
4. **On 409 `request-in-progress`**, wait `Retry-After` seconds and try again.

## The Java in this lesson
<!-- bite: 5324b283-84c4-4d37-83be-c92b60772ebf -->

1. **`switch (store.claim(...))` with arrow cases and no `default`**: Exhaustiveness over the sealed `Claim`, Authorization 1's habit applied to our own outcome type. Each arm either answers and `return`s, or (Claimed) falls through to run the request.
2. **`request.getAttribute(...) instanceof AuthUser user`**: A pattern-matching instanceof over the attribute Authentication 3 stashed — the scoping read. `null` (anonymous or bad token) simply isn't an `AuthUser`, and the request passes through.
3. **`request.getInputStream().readAllBytes()` then a wrapper that re-serves it**: The classic Cached Body pattern. Reading once here is what lets both the fingerprint and Jackson's binding see the same bytes.
4. **`ContentCachingResponseWrapper` + `copyBodyToOutput()`**: Spring's response capture. The body stays buffered until `copyBodyToOutput()` flushes it to the real response — which is why the store decision happens *before* that call.
5. **`new String(capturing.getContentAsByteArray(), UTF_8)`**: The captured bytes become the stored text with the charset named, not the platform default guessed.
6. **`@RequestHeader(value = ..., required = false)`**: Binds the same header the filter validated; `required = false` keeps the gate's 401 first for anonymous callers, as the walk-through explains.

## Your project so far
<!-- bite: 64377f0b-c49b-4912-86c4-3605456ccf99 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   ├── IdempotencyFilter.java      ← NEW @Order(5): four cases, raw-byte fingerprint, capture
    │   └── IdempotencyStore.java       ← (part 1, unchanged)
    ├── auth/
    │   └── AuthenticateFilter.java     ← + @Order(4): the chain's numbers are now all stated
    └── orders/
        ├── OrdersController.java       ← POST /orders passes the validated key through
        ├── OrdersService.java          ← place(actor, input, idempotencyKey)
        └── PgOrdersRepository.java     ← key in the taking INSERT; duplicate rolls back, original returned
            InMemoryOrdersRepository.java ← twin: existing (customer, key) returns the original
```

Only the new and changed files are shown. The filter added no route — the pin stays 39, derived in Security 2: idempotency is chain behaviour, not operations.

## Common pitfalls
<!-- bite: 29729d67-976e-4895-988e-2939d337293f -->

1. **Placing the filter before auth and peek-verifying.** It duplicates Authentication 3's one verification site and can drift from it. Order after, read the stashed attribute.
2. **An interceptor claim with no body capture.** The fingerprint needs cached bytes before binding, and the stored answer needs a captured body; both live in filters. Split mechanisms rot.
3. **Ignoring a changed body.** Same key, different bytes is a client bug. Refuse it with 422; don't guess.
4. **Storing 4xx answers "because Express does".** This subject pinned release-on-any-400-or-more: refusals are transient facts about the pot. A stored `dish-unavailable` would replay forever; a released key succeeds after the restock.
5. **Only the filter, for money.** The stored answer can be lost in a crash. Put the key in the same transaction as the effect, with a unique constraint.
6. **Re-serialising JSON per retry on the client.** Raw-bytes fingerprints make that a loud 422 against itself. Store the payload, resend the bytes.

## Check your understanding
<!-- bite: 00773d83-a2e6-4963-ac4e-a8f2651b7ea1 -->

Try each one before you open the answer.

1. <!-- q: open id="eafd6f24" -->
   Why does the server answer a retry with `201` and the *same* order id, instead of `409 "already exists"`?

   <details><summary>Answer</summary>

   So the client ends up exactly where it would have been if the first answer had arrived. Its "order placed" code just works. A 409 would force every client to write special code for something normal.

   </details>

2. <!-- q: mcq id="f081c4de" -->
   Ada's first request is still taking portions when her retry arrives with the same key. What does the retry get?

   - [x] 409 request-in-progress with Retry-After: 2
   - [ ] It waits until the first finishes, then gets the 201
   - [ ] A second order
   - [ ] 422 idempotency-key-reused

   <details><summary>Answer</summary>

   Holding the retry open could tie up a thread or wait forever if the first one hung. A quick, clear "try again shortly" is simpler and safer.

   </details>

3. <!-- q: open id="edef6456" -->
   Express stores 4xx answers and replays them. This subject releases the key on any answer of 400 or more. What does each rule make of a `dish-unavailable` refusal, and why did Spring's subject choose release?

   <details><summary>Answer</summary>

   Express replays the refusal forever: retrying after a restock still gets the old no. Here the refusal releases the key, so the same key succeeds once Mama Put restocks — a refusal is a transient fact about the pot, not a permanent answer about the request. (Both rules release 5xx; the disagreement is only over 4xx.)

   </details>

4. <!-- q: open id="af961c25" -->
   The server crashes right after committing Ada's order, before the store's `complete` runs. A minute later her app retries with the same key, bytes identical. Walk the request to its answer.

   <details><summary>Answer</summary>

   The claim is `in_progress` but stale (>60s), so the store's takeover lets the retry claim it and run. The taking INSERT then conflicts on `orders_customer_idempotency_idx`, the exception rolls back the portions just taken, and the repository returns the original order — one order, one taking, whatever happened to the stored answer.

   </details>

5. <!-- q: exact id="c8799bc0" answer="1" accept="one" -->
   20 requests with the same new key arrive at the same moment, each for 1 plate. How many orders are created?

   <details><summary>Answer</summary>

   1. Exactly one request wins the claim and runs; the others get 409 while it runs, or the replay once it's done — and the unique index backstops even the crash gap.

   </details>

6. <!-- q: open id="d9cff22d" -->
   Why is the idempotency filter ordered *after* `AuthenticateFilter` here, when the Flask sibling had to peek at the token in its middleware?

   <details><summary>Answer</summary>

   Flask's WSGI middleware sits outside the request context, with no verified identity available. Spring filters share one servlet chain, so ordering after the verify-and-stash filter gives the filter the real `AuthUser` attribute — one verification site, role re-read included — and anonymous requests simply pass through unclaimed to the gate's 401.

   </details>

## Practice
<!-- bite: 65683b26-b33b-4e59-88d6-61e4f8a4e80d -->

1. Make order cancellation (Authorization 2's Practice) idempotent with the same filter by widening its scope check deliberately. Cancelling an already-cancelled order with a *new* key should still give `409 already-cancelled`, not a second refund of portions — the service's own state check, not the store, answers that.
2. Write a SQL query (save it as `scripts/stale-idempotency-keys.sql`) that lists keys stuck `in_progress` for more than 10 minutes. These are what Step 3 protects against; it's worth being able to see them.

**Done when** a replayed order has `Idempotent-Replayed: true` and the same id; 20 parallel requests with one key create exactly one order; a changed body with the same key gets 422; a finished dish's refusal releases its key and the retry after restock succeeds; and cancelling twice gives back the portions only once.

## Before moving on
<!-- bite: 301d0851-50c5-4d11-ba93-43ed2788d7cd -->

Mama Put API can now be retried safely. Same key, same answer, one order, whether the retry comes from a tunnel, a proxy or a double tap, and a database constraint backs it up.

We've built a lot now: a whole arc of rules, checks and edge cases since the core backend. And every time, we checked it by hand with `curl`. Change one thing in the auth service tomorrow, and you'd have to run all of those `curl`s again to know nothing broke. Nobody does that. So we write it all down as tests that run in seconds.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/036-testing-1|Testing 1: Unit and HTTP Tests]]. Which kinds of test to write, JUnit 5 as the runner, unit tests for the rules, and HTTP tests through the whole app with MockMvc and no port.

## Related
<!-- bite: 5802b58a-afb8-4d15-b129-4f843b5126af -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Previous: Idempotency 1]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the idea in any framework
- [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]] — the transaction this builds on

## About this lesson
<!-- bite: 16a0c510-4e2b-474a-a710-5d0905e78b35 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/033-idempotency-2|Idempotency 2: Replays, Races and a Database Backstop]]. Written from that lesson in Spring idiom (a `OncePerRequestFilter` ordered after `AuthenticateFilter` — reading the stashed `AuthUser` as the scoping identity instead of the Flask sibling's WSGI peek-verify, argued aloud against both the interceptor home and the before-auth home — fingerprinting raw body bytes through a cached-body wrapper, capturing the answer with `ContentCachingResponseWrapper`, the sealed-`Claim` switch with no default, release-on-any-400-or-more following the Flask/FastAPI line pinned against Express's stored refusals, and the `V010` unique index enforced inside the order's taking transaction with duplicate-rollback-and-return-original), against the post-Idempotency-1 state (pin 39, unchanged — filters add no operations), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the four-case behaviour, fingerprint strictness (re-spaced JSON hashes differently) and inventory counts were modelled in the batch diagram script (`scripts/diagrams/spring_batch6.py`, asserted before drawing) — but no Maven resolution, no filter ordering against Boot's chain, no wrapper capture/flush behaviour, no `ON CONFLICT ... RETURNING` execution and no HTTP answer was observed, there being no Spring jars locally and no network installs; `@Order` sequencing of the five filters, lazy-versus-eager multipart interplay (none — scope is one JSON route), `ContentCachingResponseWrapper` header/charset behaviour and the `@RequestHeader` binding after a cached body head this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 35, part 2 of 2 on idempotency, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers filter placement argued against interceptor and peek-verify alternatives, raw-byte fingerprints, the four cases (new, done, in progress, reused for different bytes), replay with `Idempotent-Replayed`, releasing keys on any 400-or-more against Express's stored refusals, a unique constraint in the same transaction as the order, and the client's half of the contract.
