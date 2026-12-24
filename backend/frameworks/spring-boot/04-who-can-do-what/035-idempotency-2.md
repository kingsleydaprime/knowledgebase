---
id: 67553e25-0e46-4163-a38b-373b9be87b44
---

# Idempotency 2: Replays, Races and a Database Backstop

**A retry should get the same answer as the first request, and cause no second order, even when the server crashed in between.**

## Before you start
<!-- bite: 5d7ef500-3328-4314-99b5-3ac776b59072 -->

You should have the `idempotency_keys` table and the store from [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Idempotency 1]].

After this lesson you will be able to:

1. Put the store in front of a route, so that a retry gets the first answer again.
2. Decide which answers to keep and which to forget.
3. Protect an order even if the app crashes at the worst moment.
4. Say what the phone has to do for all this to work.

## What the filter decides
<!-- bite: 77f754ed-35d7-4a47-ad60-7725d043667a -->

Mama has her box of slips now, but nobody looks into it yet. We need somebody at the door who takes each paper, checks the box, and only sends new ones to the kitchen. When the food is ready, the same person writes down what was given out.

That's a filter. It stands before the controller, so it can stop a repeat. And it sees the answer on its way out, so it can save it.

This is part 2 of 2. We write the filter, and then we ask the hard question: what if the app crashes between "the order is saved" and "the answer is saved"?

## Where we stopped
<!-- bite: 20b5a08a-ab63-4eaf-b101-bc65e29b9d79 -->

The store can answer four things: `Yours`, `StillWorking`, `Finished` or `OtherRequest`. No route asks it. Ada's retry from the tunnel still makes a second order.

## Step 1: where the filter stands
<!-- bite: cf23a7a3-8c6f-4f8b-add1-96e000cde662 -->

A key belongs to a person, so the filter must know who is asking. That's why it comes after `AuthenticateFilter`. It also needs the body for the fingerprint, and [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Security 2]] gave us a body we can read twice. So it comes after that one too:

| Order | Filter | Job |
|---|---|---|
| 1 | `LogRequestsFilter` | a number for each request, and one line in the log |
| 2 | `SecurityHeadersFilter` | headers for the browser |
| 3 | `CorsFilter` | which websites may read |
| 4 | `RateLimitFilter` | not too many requests |
| 5 | `AuthenticateFilter` | who is this? |
| 6 | `BodyLimitFilter` | not too big, and keep the body |
| 7 | `IdempotencyFilter` | have we done this already? |

What if the order is wrong? We put number 7 before number 5 to see. There was no error at all. The filter simply never knew who was asking, so it let everything through and never sent a saved answer. Only a test noticed.

To let the filter see the bytes, add this to `SavedBodyRequest`:

```java
    byte[] body() {
        return body;
    }
```

## Step 2: the filter
<!-- bite: 2c8e9b34-43a2-4c92-906f-27acbae333b9 -->

`shared/IdempotencyFilter.java`:

```java
package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.AuthenticateFilter;
import com.mamaput.mamaput.shared.IdempotencyStore.Finished;
import com.mamaput.mamaput.shared.IdempotencyStore.OtherRequest;
import com.mamaput.mamaput.shared.IdempotencyStore.StillWorking;
import com.mamaput.mamaput.shared.IdempotencyStore.Yours;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Set;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;
import org.springframework.web.util.ContentCachingResponseWrapper;

@Component
@Order(7)
public class IdempotencyFilter extends OncePerRequestFilter {

    public static final String KEY = "Idempotency-Key";
    private static final Set<String> ROUTES = Set.of("/orders");   // the POSTs that must not happen twice

    private final IdempotencyStore store;
    private final HandlerExceptionResolver errors;

    public IdempotencyFilter(IdempotencyStore store,
                             @Qualifier("handlerExceptionResolver") HandlerExceptionResolver errors) {
        this.store = store;
        this.errors = errors;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String key = request.getHeader(KEY);
        if (key == null || !request.getMethod().equals("POST") || !ROUTES.contains(request.getRequestURI())
                || !(request instanceof SavedBodyRequest saved)
                || !(request.getAttribute(AuthenticateFilter.CURRENT_USER) instanceof AuthUser user)) {
            chain.doFilter(request, response);   // nothing to protect, or the controller will refuse it
            return;
        }
        switch (store.claim(user.id(), key, fingerprint(request, saved.body()))) {
            case Yours() -> doTheWork(user.id(), key, request, response, chain);
            case Finished answer -> sendAgain(answer, response);
            case StillWorking() -> {
                response.setHeader("Retry-After", "2");
                errors.resolveException(request, response, null, new IdempotencyException("request-in-progress",
                        ErrorKind.CONFLICT, "We're still working on this request. Try again in a moment."));
            }
            case OtherRequest() -> errors.resolveException(request, response, null,
                    new IdempotencyException("idempotency-key-reused", ErrorKind.RULE_BROKEN,
                            "This key belongs to a different request. Use a new key for a new action."));
        }
    }

    private void doTheWork(long userId, String key, HttpServletRequest request,
                           HttpServletResponse response, FilterChain chain) throws ServletException, IOException {
        ContentCachingResponseWrapper copy = new ContentCachingResponseWrapper(response);
        boolean finished = false;
        try {
            chain.doFilter(request, copy);
            if (copy.getStatus() < 400) {
                String body = new String(copy.getContentAsByteArray(), StandardCharsets.UTF_8);
                store.finish(userId, key, new Finished(copy.getStatus(), body, copy.getHeader("Location")));
                finished = true;
            }
        } finally {
            if (!finished) {
                store.release(userId, key);   // it didn't work out, so the same key may try again
            }
        }
        copy.copyBodyToResponse();
    }

    private static void sendAgain(Finished answer, HttpServletResponse response) throws IOException {
        response.setStatus(answer.status());
        response.setHeader("Idempotent-Replayed", "true");
        response.setContentType("application/json");
        if (answer.location() != null) {
            response.setHeader("Location", answer.location());
        }
        response.getOutputStream().write(answer.body().getBytes(StandardCharsets.UTF_8));
    }

    /** A short text that is different as soon as the route or one byte of the body is different. */
    private static String fingerprint(HttpServletRequest request, byte[] body) {
        try {
            MessageDigest sha256 = MessageDigest.getInstance("SHA-256");
            sha256.update((request.getMethod() + " " + request.getRequestURI() + "\n").getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(sha256.digest(body));
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException(ex);   // every Java has SHA-256
        }
    }
}
```

And its refusals, `shared/IdempotencyException.java`:

```java
package com.mamaput.mamaput.shared;

public class IdempotencyException extends ApiException {

    public IdempotencyException(String code, ErrorKind kind, String message) {
        super(kind, code, message);
    }
}
```

## Step 2: reading the filter
<!-- bite: 9b90b61b-361b-481e-aee0-0e0468f02655 -->

The first `if` lets a request pass when there's nothing for us to do: another route, no key, nobody logged in. That's safe, because the gate and the controller still look at it.

Then comes the `switch`, with the four cases from our plan. There's no `default`. The compiler knows all four, and it would complain if one were missing.

## Step 2: which answers do we keep?
<!-- bite: 117a0493-f79c-4399-9aac-901405124aec -->

Look at `doTheWork`. It saves the answer only if the status is below 400. For everything else, it forgets the key. Why?

Say Ada orders egusi, and it's sold out. She gets 422. Ten minutes later Mama cooks more, and Ada's app tries again with the same key. If we had saved the 422, she'd hear "sold out" for ever, with a full pot on the fire. A refusal is only true *now*, so we don't keep it.

It's the same with a crash inside our code. The `finally` forgets the key whenever there's no good answer.

Not everybody does it this way. Stripe, a big payment company, keeps errors too. The gain is that a retry always hears exactly the same thing. The price is that the app must know when to make a new key. Either is fine, but choose one and write it in your docs.

## Seeing the four cases
<!-- bite: 96126e7a-1e62-4799-8e4f-7fe74198e11a -->

![What happens to a key. New: do the work, then save the answer if the status is below 400, or forget the key if it is 400 or more. Finished: send the saved answer again, with Idempotent-Replayed true. Still working: 409, with Retry-After 2. Another request: 422, idempotency-key-reused.](../../../images/sb6-idempotency-cases.svg)

## Step 3: the route asks for a key
<!-- bite: a50d51c4-06ea-4fb7-9fba-c66721739820 -->

In `OrdersController`, the key becomes something you must send:

```java
    @PostMapping
    @RequiresLogin
    public ResponseEntity<Envelope<Order>> placeOrder(AuthUser currentUser,
            @Parameter(description = "A new random value for each order. Send the same one again when you retry.")
            @RequestHeader(IdempotencyFilter.KEY)
            @Pattern(regexp = "[A-Za-z0-9_-]{8,128}",
                    message = "Idempotency-Key must be 8 to 128 letters, digits, - or _") String idempotencyKey,
            @Valid @RequestBody PlaceOrder input) {
        Order order = ordersService.place(currentUser, input, idempotencyKey);
```

If it's missing, Spring throws. Turn that into a clear answer in `ApiErrors`:

```java
    @ExceptionHandler(MissingRequestHeaderException.class)
    public ResponseEntity<Problem> missingHeader(MissingRequestHeaderException ex) {
        return problem(400, "missing-header", "Missing header",
                "This route needs the header " + ex.getHeaderName() + ".");
    }
```

**Careful, this breaks old apps.** Every phone that doesn't send a key yet now gets a 400. We can do it, because nobody uses our app yet. With real customers, you would first accept orders without a key, count how many still come that way, and make it a must only when that number is close to zero.

## Step 4: the crash
<!-- bite: fd9b64d2-eb00-4756-bee4-f3cab777205b -->

Now the hard question. The order is saved. The app crashes. The answer was never saved.

Ada's key still says "still working". A minute later her retry may take it over, and it does the work again. That would be a second order, if the box were all we had.

So we write the key into the order too, in the same transaction that takes the portions. Both are saved, or neither is. `OrdersRepository` gets one new method, and the old one gets one more argument:

```java
    /** The order this customer already placed with this key, if there is one. */
    Optional<Order> findByKey(long customerId, String key);

    /** Empty means the guarded take refused: dish gone, finished, or too few portions. */
    Optional<Order> placeTakingPortions(long dishId, int quantity, long customerId, String key);
```

In `PgOrdersRepository`:

```java
    @Override
    public Optional<Order> findByKey(long customerId, String key) {
        List<Order> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM orders WHERE customer_id = :customerId AND idempotency_key = :key",
                Map.of("customerId", customerId, "key", key),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }
```

`placeTakingPortions` first looks for the order, inside its transaction:

```java
            return transactions.inSerializable(() -> {
                Optional<Order> already = findByKey(customerId, key);
                if (already.isPresent()) {
                    return already;
                }
```

and saves the key at the end:

```java
                        "INSERT INTO orders (dish_id, quantity, total_naira, customer_id, idempotency_key) "
                                + "VALUES (:dishId, :quantity, :totalNaira, :customerId, :key) RETURNING " + COLUMNS,
                        Map.of("dishId", dishId, "quantity", quantity,
                                "totalNaira", priceNaira * quantity, "customerId", customerId,
                                "key", key),
```

## Step 4: ask before the rules
<!-- bite: 8353698c-c9b7-4934-ad6d-2dfbefcde264 -->

`OrdersService.place` takes the key, and looks for the order before anything else:

```java
    public Order place(AuthUser actor, PlaceOrder input, String key) {
        Optional<Order> already = ordersRepository.findByKey(actor.id(), key);
        if (already.isPresent()) {
            return already.get();   // before the rules: the dish may have sold out since
        }
```

At the end of the method, pass `key` on to `placeTakingPortions`.

We look twice, once here and once inside the transaction. Each has its own reason. This one is for the retry that comes a minute later: the dish may have sold out by then, and Ada must still get her order, not "sold out". The one inside is for two that arrive together, where neither has saved anything yet.

And if both looks fail? Then the unique index refuses the second order. We took out the look inside the transaction to try it. Eight requests with one key arrived together, and the database refused a second order with `DuplicateKeyException`. That's an ugly answer for Ada's phone, but there's no second order.

`InMemoryOrdersRepository` remembers the keys in a `Map<String, Long> idsByKey`:

```java
    @Override
    public synchronized Optional<Order> findByKey(long customerId, String key) {
        Long orderId = idsByKey.get(customerId + " " + key);
        return orderId == null ? Optional.empty() : findById(orderId);
    }
```

Its `placeTakingPortions` starts with the same look, and after `orders.add(order)` it writes the key down:

```java
        idsByKey.put(customerId + " " + key, order.id());
```

## Step 5: the tests
<!-- bite: c9ecdbbe-640a-42a2-9233-ae3175551712 -->

This test goes around the filter and calls the service directly. So it shows what still protects us if the filter fails. Save it as `RepeatedOrderTest.java` in the `orders` test folder:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** Calls the service directly. So this is what we still have if the filter and its table fail us. */
@SpringBootTest
@ActiveProfiles("postgres")
class RepeatedOrderTest {

    @Autowired
    OrdersService orders;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    long dishId;

    @BeforeEach
    void addAdaAndADish() {
        ada = new AuthUser(jdbc.queryForObject("INSERT INTO users (email, name, password_hash) "
                + "VALUES ('ada@repeat.test', 'Ada', 'x') RETURNING id", Long.class), Role.CUSTOMER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Repeat test rice', 1000, 10) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE id = ?", ada.id());
    }

    private int portionsLeft() {
        return jdbc.queryForObject("SELECT portions_left FROM dishes WHERE id = ?", Integer.class, dishId);
    }

    @Test
    void theSameKeyGivesTheSameOrder() {
        Order first = orders.place(ada, new PlaceOrder(dishId, 2), "slip-0007");
        jdbc.update("UPDATE dishes SET available = false WHERE id = ?", dishId);   // sold out since then
        assertEquals(first, orders.place(ada, new PlaceOrder(dishId, 2), "slip-0007"));
        assertEquals(8, portionsLeft());
    }

    @Test
    void eightAtOnceMakeOneOrder() throws Exception {
        List<Future<Order>> answers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int i = 0; i < 8; i++) {
                answers.add(threads.submit(() -> orders.place(ada, new PlaceOrder(dishId, 1), "slip-0008")));
            }
        }
        Set<Long> ids = new HashSet<>();
        for (Future<Order> answer : answers) {
            try {
                ids.add(answer.get().id());
            } catch (ExecutionException ex) {
                assertEquals(BusyTryAgainException.class, ex.getCause().getClass());   // tried three times, then gave up
            }
        }
        assertEquals(1, ids.size());
        assertEquals(9, portionsLeft());
    }
}
```

Three older tests need a change:

1. **`OrdersServiceTest`** and **`OrderOwnershipTest`**: Give each `place(...)` a key as its last argument, like `"a-new-key"`. In `OrderOwnershipTest`, the two orders need different keys.
2. **`MenuControllerTest`**: The new filter needs a store, so add a `@MockitoBean IdempotencyStore`.

There's no new route, so there are still 39.

## Trying it
<!-- bite: f0d00fee-1202-4038-b679-e57830100ad9 -->

```bash
KEY=$(uuidgen)
curl -i -X POST http://localhost:8080/orders -H "Authorization: Bearer $TOKEN" \
  -H "Idempotency-Key: $KEY" -H "Content-Type: application/json" -d '{"dishId":1,"quantity":2}'
```

Run the `curl` twice. These are the important lines from our run:

```text
HTTP/1.1 201        Location: /orders/1
{"data":{"id":1,"dishId":1,"quantity":2,"totalNaira":3000,"status":"pending","createdAt":"2026-12-24T14:11:26.672033Z","customerId":1}}

HTTP/1.1 201        Location: /orders/1        Idempotent-Replayed: true
{"data":{"id":1,"dishId":1,"quantity":2,"totalNaira":3000,"status":"pending","createdAt":"2026-12-24T14:11:26.672033Z","customerId":1}}
```

The portions went from 40 to 38, once. Here's everything else we tried with that key and others:

| What we sent | What came back |
|---|---|
| the same key, but 5 plates | 422 `idempotency-key-reused` |
| the same key and plates, with one more space in the JSON | 422 `idempotency-key-reused` |
| Bayo, with Ada's key | 201, his own new order |
| no key | 400 `missing-header` |
| 20 requests with one new key, together | one order; 15 heard 409, and 5 heard 201 |
| a dish that's sold out | 422, and after a restock the same key gave 201 |
| the first request again, after a "crash" | 409 for a minute, then 201 with order 1 |

For the crash, we changed the row in the database to what a crash would leave behind.

The space may surprise you. Our fingerprint is made from the exact bytes, not from their meaning. That's simple and strict, and the phone has to know it.

## What the phone must do
<!-- bite: 7566c799-11b4-4911-90b0-494e984a2922 -->

We can only keep half of the promise. The other half is the app's:

1. **Make the key when Ada taps**, not when the request is sent. One tap, one key.
2. **Keep the key together with the exact text** of the request, and send both again unchanged.
3. **Wait longer each time**: 1 second, then 2, then 4, and a little random time on top. Otherwise a thousand phones all come back in the same second.
4. **On 409, wait** as long as `Retry-After` says, and ask again.

One more thing for the app's author: a replay shows the order as it was *then*. If the food is ready by now, the replay still says `pending`. Ask `GET /orders/1` for the news.

## The Java in this lesson
<!-- bite: 5324b283-84c4-4d37-83be-c92b60772ebf -->

1. **`case Yours() ->`**: The `switch` looks at which record it got. With `Finished answer`, it also gives it a name.
2. **`request instanceof SavedBodyRequest saved`**: Asks "is it one of these?" and, if so, gives you a variable of that type.
3. **`ContentCachingResponseWrapper`**: This is Spring's class that holds the answer back, so we can read it. Nothing reaches the phone until `copyBodyToResponse()`. Forget that line, and the phone gets an empty answer.
4. **`finally`**: This part runs always, whether the work went well or threw an exception.
5. **`HexFormat`**: Writes bytes as text, two letters or digits for each byte.

## Your project so far
<!-- bite: 64377f0b-c49b-4912-86c4-3605456ccf99 -->

```text
mama-put/
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── shared/
    │   │   ├── IdempotencyFilter.java        ← NEW: @Order(7)
    │   │   ├── IdempotencyException.java     ← NEW
    │   │   ├── SavedBodyRequest.java         ← + body()
    │   │   └── ApiErrors.java                ← + missing-header
    │   └── orders/
    │       ├── OrdersController.java         ← asks for the key
    │       ├── OrdersService.java            ← looks for the order first
    │       └── OrdersRepository.java · Pg… · InMemory…   ← the key is saved with the order
    └── test/java/com/mamaput/mamaput/
        ├── orders/RepeatedOrderTest.java     ← NEW
        └── orders/OrdersServiceTest.java · orders/OrderOwnershipTest.java · menu/MenuControllerTest.java
```

## Common pitfalls
<!-- bite: 29729d67-976e-4895-988e-2939d337293f -->

1. **Putting the filter before the login.** Nothing crashes, and the filter does nothing.
2. **Saving refusals.** Then "sold out" is for ever.
3. **Only the box, and no key in the order.** One crash at the wrong moment, and there are two orders.
4. **Checking the rules before looking for the old order.** A late retry hears "sold out" about food that's already paid for.
5. **An app that builds its JSON anew for each retry.** One changed byte, and we take it for a different request.

## Check your understanding
<!-- bite: 00773d83-a2e6-4963-ac4e-a8f2651b7ea1 -->

Try each one before you open the answer.

1. <!-- q: open id="eafd6f24" -->
   Why does the server answer a retry with `201` and the *same* order id, instead of `409 "already exists"`?

   <details><summary>Answer</summary>

   So the app ends up exactly where it would be if the first answer had arrived. It shows "order placed" and needs no special code.

   </details>

2. <!-- q: mcq id="f081c4de" -->
   Ada's first request is still taking portions when her retry arrives with the same key. What does the retry get?

   - [x] 409 request-in-progress with Retry-After: 2
   - [ ] It waits until the first finishes, then gets the 201
   - [ ] A second order
   - [ ] 422 idempotency-key-reused

   <details><summary>Answer</summary>

   A quick "try again in a moment" is simpler than waiting. If the first one hangs, a waiting retry would hang too.

   </details>

3. <!-- q: open id="edef6456" -->
   Ada's order is refused with `dish-unavailable`. Later Mama restocks, and Ada's app sends the same request with the same key. What happens, and why did we build it that way?

   <details><summary>Answer</summary>

   She gets her order. We only keep answers below 400, and forget the key after a refusal, because "sold out" is true for a moment and not for ever.

   </details>

4. <!-- q: open id="af961c25" -->
   The server crashes right after saving Ada's order, before the answer is saved. A minute later her app retries with the same key and the same bytes. What happens, step by step?

   <details><summary>Answer</summary>

   The key has had no answer for over 60 seconds, so the retry may take it over. The service looks for an order with this customer and this key, finds the first one, and returns it. No portions are taken. The filter now saves the answer, and Ada sees `201` with her one order.

   </details>

5. <!-- q: exact id="c8799bc0" answer="1" accept="one" -->
   20 requests with the same new key arrive at the same moment, each for 1 plate. How many orders are created?

   <details><summary>Answer</summary>

   1. One request gets the key. The others hear 409 while it works, or get its answer once it's done.

   </details>

6. <!-- q: open id="d9cff22d" -->
   What goes wrong if the idempotency filter runs before `AuthenticateFilter`, and why is that kind of mistake dangerous?

   <details><summary>Answer</summary>

   It doesn't know who is asking, so it lets every request through and never replays anything. Only the key saved with the order still protects us. It's dangerous because nothing fails: no error, no log line. Only a test tells you.

   </details>

## Practice
<!-- bite: 65683b26-b33b-4e59-88d6-61e4f8a4e80d -->

1. Send 20 requests with one new key at the same time. With `curl` you can put `&` at the end of the line in a loop, and `wait` after it. Then count the orders in the database.
2. Protect `POST /menu/{dishId}/restock` in the same way. The path has a number in it, so `ROUTES.contains(...)` isn't enough. And ask yourself: if the app crashes in the middle, does the second layer protect a restock too?
3. Write an SQL query that lists the keys that have had no answer for more than ten minutes. What could have happened to them?

**Done when** 20 requests made one order, a repeated restock adds the plates once, and you can say what your restock is still missing.

## Before moving on
<!-- bite: 301d0851-50c5-4d11-ba93-43ed2788d7cd -->

Ada can lose her connection as often as she likes. One tap is one order.

We've built a lot of rules by now, and each time we checked them by hand, with `curl`. Change one line tomorrow, and you'd have to do it all again. Nobody does that.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/036-testing-1|Testing 1: Unit and HTTP Tests]]. We hand the checking to the computer.

## Related
<!-- bite: 5802b58a-afb8-4d15-b129-4f843b5126af -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|Previous: Idempotency 1]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]: the idea in any framework
- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]]: the transaction this builds on

## About this lesson
<!-- bite: 16a0c510-4e2b-474a-a710-5d0905e78b35 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All the tests pass, and every line in the table under "Trying it" was sent to the running app. We broke it on purpose three times (the filter before the login, no look inside the transaction, no key saved with the order), and the tests noticed each one. The crash was imitated by changing the row, not by killing the app. Practice task 2 was not run.
- **Level:** Advanced. Lesson 35, part 2 of 2 on idempotency, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a filter that replays answers, which answers to keep, a key saved in the same transaction as the order, and what the client must do.
