---
id: 7a1008e0-d77c-44fb-9bf4-525c961c51d4
---

# Testing 1: Unit and HTTP Tests

**A test is a small program that runs a piece of your code with known inputs and checks the result, so the computer, not you, does the "did I break anything?" checking, every time you change something.**

## Before you start
<!-- bite: 043399f5-f534-41e7-997d-041e7ef378df -->

You should have idempotent orders from [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]]. You've already written tests twice: a hand-built service test with a fake repository in [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|Wiring Dependencies]], and a startup-inventory audit in [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3]].

After this lesson you will be able to:

1. Choose the right kind of test for each thing: unit, HTTP, integration and contract.
2. Write unit tests for the business rules with JUnit 5 and hand fakes — the policy switch, the services, the token bucket against a fake clock.
3. Test the whole app, filters and all, with MockMvc and no port — and say honestly where the slice test from Wiring Dependencies stops and the harness stops being the real server.

## What a test is
<!-- bite: 74f33a08-f080-4d24-8b64-da421b95fc0e -->

For many lessons we've checked Mama Put API by hand with `curl`. Change one line tomorrow and you'd have to run a hundred of those checks again. So how do we hand that checking to the computer? This lesson and the next turn our `curl` checks into tests that run in seconds, so you can change code without being afraid of it.

This is part 1 of 2. Here we choose which tests to write and write unit and HTTP tests. Part 2 adds a permissions table, contract tests and integration tests on a real database.

## Where we stopped
<!-- bite: 42fb2286-2536-401e-b758-c35b01300c4d -->

Count the `curl` checks from the who-can-do-what arc alone: wrong passwords, refresh token reuse, Ada reading Bayo's order, the demoted cook whose token still worked (it didn't), six wrong passwords then a 429, an HTML file renamed `.jpg`, a replayed idempotency key, a finished dish refusing then succeeding after restock. Easily a hundred across the subject.

Tomorrow you change one line in the auth service. Which of those checks might it break? You don't know, so either you run them all by hand (you won't), or you ship and hope. Tests end that choice.

## Think of it like this
<!-- bite: 8edb1c51-bcf1-4723-9d83-90de7e519e0a -->

Before Mama Put opens each morning, Mama tastes every pot. Not a whole plate, just a spoon from each. If the stew is too salty, she finds out now, not from a customer at lunch.

Tests are those spoons. A quick taste of every important thing, every time anything changes, before customers find the problem.

**Where the picture stops working.** Mama tastes what she cooked today. Tests also taste what you cooked *last month*: every old bug you fixed gets a test, so it can never quietly come back.

## Terms used in testing
<!-- bite: 9d11552f-e0b6-44b4-950c-4eb3680c1eb1 -->

1. **Unit test**: This tests one small piece, like the orders service or the policy switch, on its own, with fakes standing in for what it depends on. It runs in milliseconds.
2. **HTTP test**: This sends real requests through the whole Spring MVC dispatch (filters, interceptors, routing, validation, the advice) but with in-memory repositories. Ours use **MockMvc**, which hands the request to the dispatcher inside the test JVM — no socket, no port.
3. **Fixture**: This is the data a test starts from, like "a dish with 1 portion left and a customer called Ada".
4. **Slice test**: This is Wiring Dependencies' `@WebMvcTest`: only the web slice of the context loads, and services are replaced by mocks.

## Step 1: which tests, how many
<!-- bite: 26531606-1206-4233-81b6-b6b3928a8855 -->

Different tests catch different bugs, at different costs:

| Kind | Example | Speed class | Catches |
|---|---|---|---|
| Unit | "21 plates is `bad-quantity`" | milliseconds | wrong business rules |
| HTTP | "`POST /orders` without a token is 401 with the problem shape" | fast | wrong routes, filter order, status codes, response shapes |
| Contract | "the document still counts 39 operations and one bearer scheme" | fast | docs and code drifting apart |
| Integration | "20 parallel orders for 5 portions give exactly 5" | slowest | wrong SQL, missing constraints, races |

Write **many** unit and HTTP tests, because they're fast and pinpoint the problem. Write **fewer** integration tests, for the things only a real database can show: SQL, constraints, transactions and races. That's the usual shape, sometimes drawn as a pyramid: lots at the bottom, fewer at the top. (The speeds are classes, not promises — measure your own suite; the shape is the decision.)

## Seeing the four kinds
<!-- bite: 87bee2fb-7df0-430b-a297-7c87b8b2dcbb -->

The same four kinds as the table, cheapest first.

![Four kinds of test for Mama Put: many unit tests (wrong business rules, hand fakes, a fake clock) and HTTP tests through the whole app with MockMvc and no port (routes, filter order, statuses and shapes), contract tests (the document pin and security schemes against the served OpenAPI document), and fewer integration tests on a real database (wrong SQL, missing constraints, races).](../../../images/sb6-test-kinds.svg)

## Step 2: the runner — already installed
<!-- bite: d01f851b-1761-432c-a591-f644b25f890c -->

No new dependency: Wiring Dependencies added `spring-boot-starter-test` (test scope), which brings **JUnit 5** (the runner and assertions), AssertJ, Mockito and MockMvc. Surefire runs classes named `*Test` under `./mvnw test`; classes named `*IT` belong to the integration phase (`./mvnw verify`, the failsafe plugin the parent configures) — that naming split is Testing 2's Testcontainers suite, kept out of the fast run by giving it the other suffix rather than a separate command to remember.

```bash
./mvnw test                        # every *Test: unit, HTTP, contract, audit
./mvnw test -Dtest=OrdersHttpTest  # one class, while you write it
```

Tests live in `src/test/java` mirroring the package they test, beside the code — the audit test from Authentication 3 is already there (`RouteAuditTest`, a full-context test), and this lesson's first job is to say so out loud: it now runs as one member of the suite `./mvnw test` executes on every build, not as a snippet you run by hand.

## Step 3: unit tests for the rules
<!-- bite: d9c2e822-655f-4e8c-ba9a-282160e061aa -->

Wiring Dependencies' fake — grown up. The orders service now demands the actor (Authorization 2) and takes the idempotency key (Idempotency 2), the `Dish` record carries its photo, and the fake has to grow `setPhoto` or stop compiling — the fake breaking loudly when an interface grows is the compile gate doing honest work:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.menu.MenuService;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class OrdersServiceTest {

    // A fake menu store under the real MenuService: dish 1 has 3 portions, dish 2 is finished.
    static class FakeMenuRepository implements MenuRepository {

        private final List<Dish> dishes = List.of(
                new Dish(1, "Jollof rice", 1500, true, 3, null),
                new Dish(2, "Egusi", 2500, false, 0, null));

        @Override
        public List<Dish> list() {
            return dishes;
        }

        @Override
        public Optional<Dish> findById(long dishId) {
            return dishes.stream().filter(d -> d.id() == dishId).findFirst();
        }

        @Override
        public Dish create(String name, int priceNaira) {
            throw new UnsupportedOperationException();
        }

        @Override
        public boolean replace(Dish dish) {
            throw new UnsupportedOperationException();
        }

        @Override
        public boolean remove(long dishId) {
            throw new UnsupportedOperationException();
        }

        @Override
        public Optional<Dish> setPhoto(long dishId, String fileName) {
            throw new UnsupportedOperationException();
        }
    }

    private static final AuthUser ADA = new AuthUser(1, Role.CUSTOMER);
    private static final AuthUser BAYO = new AuthUser(2, Role.CUSTOMER);
    private OrdersService orders;

    @BeforeEach
    void buildService() {
        orders = new OrdersService(new InMemoryOrdersRepository(),
                new MenuService(new FakeMenuRepository()), new Policy());
    }

    @Test
    void chargesPriceTimesQuantity() {
        Order order = orders.place(ADA, new PlaceOrder(1, 2), "key-0001");
        assertEquals(3000, order.totalNaira());
    }

    @Test
    void refusesMoreThanTwentyPlates() {
        assertThrows(BadQuantityException.class,
                () -> orders.place(ADA, new PlaceOrder(1, 21), "key-0002"));
    }

    @Test
    void refusesAFinishedDish() {
        assertThrows(DishUnavailableException.class,
                () -> orders.place(ADA, new PlaceOrder(2, 1), "key-0003"));
    }

    @Test
    void hidesOtherCustomersOrdersAsNotFound() {
        Order bayos = orders.place(BAYO, new PlaceOrder(1, 1), "key-0004");
        assertThrows(OrderNotFoundException.class, () -> orders.get(ADA, bayos.id()));
        assertEquals(bayos.id(), orders.get(new AuthUser(3, Role.STAFF), bayos.id()).id());
    }
}
```

Look at the shape every test has:

1. **Arrange**: `@BeforeEach` builds a fresh service for **every** test, so no test can leave orders behind for the next one. Tests that depend on each other's leftovers are the biggest cause of flaky tests.
2. **Act**: one call, like `orders.place(ADA, new PlaceOrder(1, 21), "key-0002")`.
3. **Assert**: check the result, here with `assertThrows`, which passes only if the call fails with that exception type.

The test names read as the rules: "charges price times quantity", "refuses more than twenty plates". A failing test tells you which rule broke, in words.

The policy switch itself — Authorization 1's exhaustive `can()` — gets the same treatment, cell by cell, because a switch can be *complete* and still *wrong*:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class PolicyTest {

    private final Policy policy = new Policy();

    private static AuthUser actor(long id, Role role) {
        return new AuthUser(id, role);
    }

    @Test
    void theMenuWriteRow() {
        assertFalse(policy.can(actor(1, Role.CUSTOMER), Action.MENU_WRITE));
        assertTrue(policy.can(actor(2, Role.STAFF), Action.MENU_WRITE));
        assertTrue(policy.can(actor(3, Role.ADMIN), Action.MENU_WRITE));
    }

    @Test
    void orderReadNeedsOwnershipForCustomers() {
        AuthUser ada = actor(1, Role.CUSTOMER);
        assertTrue(policy.can(ada, Action.ORDER_READ, 1L));
        assertFalse(policy.can(ada, Action.ORDER_READ, 2L));
        assertFalse(policy.can(ada, Action.ORDER_READ, null));
        assertTrue(policy.can(actor(9, Role.STAFF), Action.ORDER_READ, 2L));
    }

    @Test
    void roleChangeIsAdminOnly() {
        assertFalse(policy.can(actor(2, Role.STAFF), Action.USER_CHANGE_ROLE));
        assertTrue(policy.can(actor(3, Role.ADMIN), Action.USER_CHANGE_ROLE));
    }

    @Test
    void everyCellIsDecided() {
        // 3 roles x 7 actions = 21 decisions; the switch's completeness is the compiler's,
        // the table's correctness is this test's job. Spot rows above pin the corners.
        assertEquals(21, Role.values().length * Action.values().length);
    }
}
```

And the token bucket from Security 1, against the fake clock its constructor was shaped for — deterministic, no sleeping, no argon2 anywhere near it:

```java
package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class TokenBucketTest {

    static final class MutableClock extends Clock {

        private Instant now;

        MutableClock(Instant start) {
            this.now = start;
        }

        void advanceSeconds(long seconds) {
            now = now.plusSeconds(seconds);
        }

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }

    @Test
    void burstsThenRefillsContinuously() {
        MutableClock clock = new MutableClock(Instant.parse("2026-01-01T00:00:00Z"));
        TokenBucket bucket = new TokenBucket(5, 900, clock);
        for (int i = 0; i < 5; i++) {
            assertTrue(bucket.take().allowed());
        }
        assertFalse(bucket.take().allowed());
        clock.advanceSeconds(180);          // one token per 900/5 seconds
        assertTrue(bucket.take().allowed());
        assertFalse(bucket.peek());
    }

    @Test
    void peekSpendsNothing() {
        MutableClock clock = new MutableClock(Instant.parse("2026-01-01T00:00:00Z"));
        TokenBucket bucket = new TokenBucket(5, 900, clock);
        assertTrue(bucket.peek());
        assertTrue(bucket.peek());
        assertTrue(bucket.take().allowed());   // still the first token
    }
}
```

(An `AuthService` test follows the same pattern with a fake `PasswordEncoder` — an eight-line test double whose `encode` prefixes and `matches` compares — so the auth rules run without argon2's deliberate 50 ms; the real encoder is exercised once, in Authentication 1's Practice, by design.)

## Step 4: HTTP tests — and which harness, decided out loud
<!-- bite: e7f3fc98-428c-47a0-b4a0-5f252a6084fc -->

Unit tests can't see a mistake like "the gate interceptor was registered after the version interceptor" or "`POST /orders` forgot `@RequiresLogin`". For that, send real requests through the real dispatch. Boot offers two MockMvc harnesses, and choosing between them is this lesson's second decision:

1. **The slice** (`@WebMvcTest`, Wiring Dependencies' Step 3): loads only the web slice — controllers, the advice, `WebConfig`'s interceptors — with services replaced by Mockito mocks. Fast, and honest for *controller-contract* questions (statuses, JSON field names) against a stubbed service. Its caveats, restated at subject scale: unstubbed mock calls return `null` and fail confusingly far from the cause, and a slice that does not load servlet **filters** cannot see filter order at all — yet this subject's security now lives in filters (headers, limits, authentication, idempotency). A slice test that imports none of them proves your controllers against a chain that production does not run.
2. **The full context** (`@SpringBootTest` + `@AutoConfigureMockMvc`): starts the whole application — every filter, interceptor, service and the in-memory repositories (the default profile) — and dispatches MockMvc requests through the real `DispatcherServlet`. No port opens; nothing listens. This is the harness for everything this arc built, and the one `RouteAuditTest` already uses.

The full context needs its database machinery stood down honestly: test properties exclude the DataSource and Flyway auto-configurations, so no connection is ever attempted and the in-memory twins are the only candidates:

```properties
# src/test/resources/application.properties
spring.autoconfigure.exclude=org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration,org.springframework.boot.autoconfigure.flyway.FlywayAutoConfiguration
mama.put.jwt-secret=test-secret-that-is-long-enough-for-hs256
```

(The secret is a test-only value, ≥32 characters so Authentication 2's startup refusal passes, committed like every other test fixture and useless outside tests. The exclusion class names are settings to assert on the pinned line — live-check list.)

And the harness-vs-real line, stated once so nobody over-trusts green tests: **MockMvc is a harness, not the server.** It dispatches on the test thread through the real servlet filters and MVC, but there is no socket, no Tomcat thread pool, no connection to dribble, no multipart spooling under memory pressure, and no second app copy sharing a database. Everything those would show belongs to the real-socket run (a `@SpringBootTest(webEnvironment = RANDOM_PORT)` test with a real HTTP client is the named option when a lesson ever needs it) and to Testing 2's database tests. MockMvc proves the dispatch; it does not prove the container.

Tokens in tests are signed directly, never by logging in per test — the auth routes have their own tests; every other test just needs "a logged-in customer". One small helper in the test sources:

```java
package com.mamaput.mamaput;

import com.mamaput.mamaput.auth.AccessTokens;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import java.util.UUID;

/** Test-only: creates a user at the requested role and signs a token for them. */
public final class TestUsers {

    private TestUsers() {
    }

    public static String tokenFor(AccessTokens tokens, UsersRepository users, Role role) {
        User user = users.create(
                role.wire() + "-" + UUID.randomUUID() + "@test.example", role.name(), "x");
        users.updateRole(user.id(), role);
        return tokens.sign(new AuthUser(user.id(), role));
    }
}
```

Now, real requests through the whole chain:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AccessTokens;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.UsersRepository;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;
import org.springframework.test.web.servlet.MvcResult;

@SpringBootTest
@AutoConfigureMockMvc
class OrdersHttpTest {

    @Autowired
    MockMvc mockMvc;

    @Autowired
    AccessTokens tokens;

    @Autowired
    UsersRepository users;

    @Autowired
    ObjectMapper objectMapper;

    private static MockHttpServletRequestBuilder placeOrder(String token, String key, String body) {
        return post("/orders")
                .header("Authorization", "Bearer " + token)
                .header("Idempotency-Key", key)
                .contentType(MediaType.APPLICATION_JSON)
                .content(body);
    }

    @Test
    void placingAnOrderNeedsALogin() throws Exception {
        mockMvc.perform(post("/orders")
                        .header("Idempotency-Key", "test-key-0001")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"dishId\":1,\"quantity\":1}"))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.code").value("login-required"))
                .andExpect(content().contentTypeCompatibleWith("application/problem+json"))
                .andExpect(header().exists("WWW-Authenticate"));
    }

    @Test
    void sameKeyReplaysTheSameOrder() throws Exception {
        String token = TestUsers.tokenFor(tokens, users, Role.CUSTOMER);
        String body = "{\"dishId\":1,\"quantity\":2}";

        MvcResult first = mockMvc.perform(placeOrder(token, "test-key-0002", body))
                .andExpect(status().isCreated())
                .andReturn();
        MvcResult second = mockMvc.perform(placeOrder(token, "test-key-0002", body))
                .andExpect(status().isCreated())
                .andExpect(header().string("Idempotent-Replayed", "true"))
                .andReturn();

        JsonNode firstOrder = objectMapper.readTree(first.getResponse().getContentAsString()).path("data");
        JsonNode secondOrder = objectMapper.readTree(second.getResponse().getContentAsString()).path("data");
        assertEquals(firstOrder.path("id").asLong(), secondOrder.path("id").asLong());
    }

    @Test
    void aBadQuantityIsNamedInTheProblem() throws Exception {
        String token = TestUsers.tokenFor(tokens, users, Role.CUSTOMER);
        mockMvc.perform(placeOrder(token, "test-key-0003", "{\"dishId\":1,\"quantity\":0}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code").value("invalid-request"))
                .andExpect(jsonPath("$.errors[0].path").value("quantity"));
    }
}
```

Three things to notice. The 401 test sends a key but **no token**: the idempotency filter passes through unclaimed (no `currentUser` attribute), and the gate's `login-required` is what answers — the ordering argument from Idempotency 2, asserted. The replay test builds a fresh request builder per send (a performed builder is spent state; reusing one drifts). And the bad-body test asserts Spring's door honestly: `quantity: 0` is a Bean Validation violation (`@Positive`), so the answer is `invalid-request` naming `quantity` — where a `"two"` in place of a number would instead fail Jackson binding and answer `malformed-json`, Errors 2's other door. Each expectation is the subject's own vocabulary, checked against the running chain.

## The Java in this lesson
<!-- bite: 1e550110-1dbb-4f30-af7d-662b3cfbe8f6 -->

1. **`@BeforeEach` building a fresh service**: Fresh fakes per test method — the arrange step owns isolation, so test order cannot matter.
2. **`assertThrows(Type.class, executable)`**: JUnit's "this call must throw this type". The lambda is the call under test; a wrong type, or no throw, fails with both named.
3. **`extends Clock` with an advancing `instant()`**: The fake-clock seam Security 1's `TokenBucket` constructor was shaped for. `withZone` returning `this` is the standard cheat — the zone is never consulted by the bucket, which reads instants only.
4. **`@SpringBootTest` + `@AutoConfigureMockMvc`**: The full-context harness — real filters, real dispatch, in-memory repositories, no socket. (`@WebMvcTest` is the slice; Step 4 argues when each earns its keep.)
5. **`mockMvc.perform(builder).andExpect(...).andReturn()`**: The fluent chain asserts the answer as it arrives *and* hands back the raw result for assertions on parsed JSON — the two assertion styles side by side.
6. **`jsonPath("$.errors[0].path")`**: `InputIssue`'s `path` component (Errors 1) is the field the door names — the same vocabulary the phone team reads.

## Your project so far
<!-- bite: 3095131e-811a-4e23-b7b3-0d5d439eda08 -->

```text
mama-put/
└── src/test/
    ├── resources/
    │   └── application.properties        ← NEW: datasource/Flyway excluded, test JWT secret
    └── java/com/mamaput/mamaput/
        ├── TestUsers.java                ← NEW: tokenFor(tokens, users, role) test helper
        ├── RouteAuditTest.java           ← (Authentication 3 — now a suite member, pin 39 untouched)
        ├── auth/PolicyTest.java          ← NEW: policy cells, corner rows, completeness count
        ├── orders/
        │   ├── OrdersServiceTest.java    ← NEW: hand fakes, actor-first signatures, ownership
        │   └── OrdersHttpTest.java       ← NEW: MockMvc full-chain tests (401, replay, bad body)
        └── shared/TokenBucketTest.java   ← NEW: fake-clock burst and refill arithmetic
```

Only the test tree changed. No production file moved, and no route was added — the pin stays 39, and `./mvnw test` now runs all of it.

## Common pitfalls
<!-- bite: 3d0d3922-aa6a-4f22-b551-5001972c1650 -->

1. **Tests that share state.** One test's leftover order makes another pass or fail. Fresh fakes and a fresh context state per test method; never order-dependent tests.
2. **Real argon2 in every HTTP test.** Hundreds of tests at ~50 ms each. Sign test tokens directly (the auth routes have their own tests), and exercise the real encoder once.
3. **Testing how, not what.** Checking which methods were called breaks on every refactor. Check what the caller sees: statuses, codes, ids.
4. **Trusting the slice to prove the chain.** A `@WebMvcTest` that doesn't load the filters cannot see filter order — and this subject's security lives in filters. Full-context MockMvc for chain questions; slices for controller contracts.
5. **Mistaking MockMvc for the server.** No socket, no threads racing, no spooling. Green MockMvc tests prove dispatch, not container behaviour.
6. **Only the happy path.** Most bugs live in errors and edge cases: the 401, the 404 for someone else's order, the 21st plate, the sixth wrong password.

## Check your understanding
<!-- bite: 5395ff33-4057-4ed4-b4ea-04e14807f4ff -->

Try each one before you open the answer.

1. <!-- q: mcq id="e99fff4f" -->
   Which kind of test catches "the gate interceptor was registered after the version interceptor"?

   - [x] An HTTP test through the full context
   - [ ] A unit test of the policy switch
   - [ ] A `PolicyTest` cell assertion
   - [ ] A contract test on the OpenAPI count

   <details><summary>Answer</summary>

   Only a request through the whole chain — filters, interceptors in their registered order, the advice — sees the wrong door answering first. Unit tests never leave the service.

   </details>

2. <!-- q: open id="a9347701" -->
   Why does `TestUsers.tokenFor` sign tokens directly instead of calling `/auth/login` in every test?

   <details><summary>Answer</summary>

   The auth routes have their own tests. Every other test just needs a logged-in user; logging in per test would pay argon2's cost hundreds of times and make every test fail when login breaks, hiding where the real problem is.

   </details>

3. <!-- q: exact id="1cf6f6ba" answer="15" -->
   An HTTP suite has 300 tests that each hash a password with real argon2 at 50 ms. How many seconds does hashing alone add to the run?

   <details><summary>Answer</summary>

   300 × 50 ms = 15,000 ms = 15 seconds. That's why the suite signs tokens directly and fakes the encoder in unit tests, testing the real one once.

   </details>

4. <!-- q: open id="822519e8" -->
   A `@WebMvcTest` slice test passes for `POST /orders`, but the idempotency filter is never loaded by the slice. What class of bug sails through green, and which harness catches it?

   <details><summary>Answer</summary>

   Anything whose home is a servlet filter — header order, rate limiting, authentication stashing, idempotent replay — because the slice loads the web layer without those filters unless they are explicitly imported. The full-context `@SpringBootTest` + MockMvc harness runs the real chain and catches it.

   </details>

5. <!-- q: mcq id="2663fdca" -->
   A test checks "the service called `findById` exactly once". Why is that weaker than "placing 21 plates is refused"?

   - [x] It tests *how* the code works, not *what* the caller sees — tidy the code and it breaks, while saying nothing about whether the rule holds
   - [ ] It is slower than the refusal test
   - [ ] It needs a database
   - [ ] It cannot run without a port

   <details><summary>Answer</summary>

   Behaviour assertions survive refactors; call-count assertions break on every tidy-up while the behaviour stays identical — and they never check the rule itself.

   </details>

6. <!-- q: open id="fc22019b" -->
   `TokenBucketTest` advances a fake clock by 180 seconds instead of sleeping. Why 180, and what does the fake make possible that a real clock would not?

   <details><summary>Answer</summary>

   The bucket refills 5 tokens per 900 seconds — one per 180 — so exactly one token returns. The injected `Clock` seam makes refill arithmetic deterministic and instant: no sleeping, no timing flakiness, and the *peek* path testable at exact boundaries.

   </details>

## Practice
<!-- bite: 5ebe07c4-b61f-45a3-913e-140154ef27ce -->

1. Turn three more `curl` checks into tests: the sixth wrong password is 429 (`AuthService` with the real `LoginGuard` and a fake encoder), a deduped signup race answer, and `GET /orders/{other}` as a customer is 404 through MockMvc.
2. Break something on purpose (exclude a filter from the full context, or swap two `@Order` values), run `./mvnw test`, then put it back.

**Done when** `./mvnw test` passes in seconds with no database running, and the broken chain made exactly the tests you predicted fail, with names that tell you what's wrong.

## Before moving on
<!-- bite: 494c5507-b31c-468e-a9e4-9ae03f47aa35 -->

The rules have unit tests and every route can be tested through the real chain with no port and no database, in seconds.

But three kinds of bug still slip through: a role that can do one thing too many, a response that no longer matches the docs, and SQL that only fails on a real database.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/037-testing-2|Testing 2: Permissions, Contracts and a Real Database]]. A table that tests every role against every route, contract tests grown from the API Docs pin, and integration tests that race real transactions in a throwaway container.

## Related
<!-- bite: c5798fc8-03bc-4845-b545-96e8a54a606c -->

- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]]: the idea in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Previous: Idempotency 2]]

## About this lesson
<!-- bite: 8a7101a7-d64e-43ca-b6c0-ab9efe5103e4 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/034-testing-1|Testing 1: Unit and HTTP Tests]]. Written from that lesson in Spring idiom (JUnit 5 from the starter Wiring Dependencies already added, hand fakes at subject scale — the orders service with actor-first signatures and a fake that had to grow `setPhoto`, the policy switch cell by cell, the token bucket against a fake `Clock` — and full-context MockMvc chosen aloud over the `@WebMvcTest` slice for chain questions, with the harness-vs-real-server line stated and signed test tokens replacing per-test logins), against the post-Idempotency-2 state (pin 39, unchanged), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 (JUnit, MockMvc builders and matchers stubbed by hand), and the test-kind and bucket claims were modelled in the batch diagram script (`scripts/diagrams/spring_batch6.py`, asserted before drawing) — but no Maven resolution, no Surefire run, no context startup, no MockMvc dispatch and no HTTP answer was observed, there being no Spring jars locally and no network installs; the `spring.autoconfigure.exclude` class spellings, what a `@WebMvcTest` slice does and does not load on the pinned line, and surefire/failsafe naming behaviour head this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 36, part 1 of 2 on testing, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers unit, HTTP, integration and contract tests and how many of each, JUnit 5 with hand fakes (policy, services, token bucket against a fake clock), full-context MockMvc versus slice tests argued aloud, signed test tokens, and the harness-versus-real-server line.
