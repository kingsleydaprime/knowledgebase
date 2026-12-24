---
id: 7a1008e0-d77c-44fb-9bf4-525c961c51d4
---

# Testing 1: Unit and HTTP Tests

**A test is a small program that runs a piece of your code and checks the result, so that you don't have to.**

## Before you start
<!-- bite: 043399f5-f534-41e7-997d-041e7ef378df -->

You should have the app from [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]]. PostgreSQL must be running, because our app connects to it when it starts, also in tests.

After this lesson you will be able to:

1. Choose the right kind of test for what you want to know.
2. Test rules that depend on time, without waiting.
3. Send requests through the whole app in a test, without opening a port.
4. Say what such a test can't see.

## What a test is
<!-- bite: 74f33a08-f080-4d24-8b64-da421b95fc0e -->

You've already written tests, about one in each lesson. They were small helpers on the way. Now we look at them properly: which kinds there are, what each kind is good at, and where it lies to you.

This is part 1 of 2. Here we do the fast ones: unit tests and HTTP tests. Part 2 checks every role on every route, compares our answers with the docs, and uses the real database.

## Where we stopped
<!-- bite: 42fb2286-2536-401e-b758-c35b01300c4d -->

Count what we checked by hand in the last lessons: a wrong password, then six of them, Ada reading Bayo's order, a web page that calls itself a photo, a repeated order, a dish that's sold out. It's easily a hundred things.

Tomorrow you change one line in `AuthService`. Which of the hundred did you break? You can run all the `curl`s again, which you won't. Or you can hope.

## Think of it like this
<!-- bite: 8edb1c51-bcf1-4723-9d83-90de7e519e0a -->

Before she opens in the morning, Mama tastes every pot. Not a plate, only a spoon. If there's too much salt, she wants to know *now*, and not from a customer.

Tests are those spoons.

**Where the picture stops working.** Mama tastes today's food. Tests also taste what you cooked months ago. Every bug you ever fixed can have its own spoon, so it never comes back unnoticed.

## Terms used in testing
<!-- bite: 9d11552f-e0b6-44b4-950c-4eb3680c1eb1 -->

1. **Unit test**: This tests one small piece alone. Whatever that piece needs is replaced by something simple.
2. **Fake**: This is a simple stand-in that really works, like our stores that keep everything in memory.
3. **Mock**: This is a stand-in that does nothing by itself. You tell it, "when somebody calls this, answer that."
4. **HTTP test**: This sends a request through the app, as a phone would, and looks at the answer.
5. **Integration test**: This tests our code together with something real from outside, like PostgreSQL.
6. **MockMvc**: This is Spring's tool that hands a request straight to the app, without a network.

## Step 1: which kind for what?
<!-- bite: 26531606-1206-4233-81b6-b6b3928a8855 -->

Each kind sees different mistakes, and costs a different amount of time:

| Kind | A question it answers | It finds |
|---|---|---|
| Unit | "Are 21 plates refused?" | wrong rules |
| HTTP | "Does ordering without a login give 401?" | wrong routes, filters, status codes, JSON |
| Contract | "Do our answers match the docs?" | docs that are no longer true |
| Integration | "Do 20 customers get only 5 plates?" | wrong SQL, races |

So how many of each? **Many of the fast ones, and few of the slow ones.** This is what we measured on our laptop:

| Test class | Tests | Time |
|---|---|---|
| `OrdersServiceTest` (unit) | 4 | 0.01 seconds |
| `OrdersHttpTest` (HTTP) | 4 | 1.8 seconds |
| `AuthServiceTest` (unit, but it really hashes passwords) | 4 | 4.9 seconds |

The app itself needs a few seconds more to start for the HTTP tests. Spring starts it once and keeps it for the next test class, if that one uses the same settings.

The last line shows something else: "unit" doesn't always mean fast. Real password hashing is slow on purpose. That's why `LoginLimitTest` uses a fake encoder, and why only one class tests the real one.

## Seeing the four kinds
<!-- bite: 87bee2fb-7df0-430b-a297-7c87b8b2dcbb -->

![Four kinds of test and how much of the app each one runs. A unit test runs one class, with fakes around it. An HTTP test runs filters, controllers and services, with stores in memory. A contract test runs the same and compares the answers with the docs. An integration test also runs the real PostgreSQL. The first is the fastest, and the last finds what only a database can show.](../../../images/sb6-test-kinds.svg)

## Step 2: rules, one at a time
<!-- bite: d9c2e822-655f-4e8c-ba9a-282160e061aa -->

`OrdersServiceTest` has been with us since [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|Wiring Dependencies]]. It has only two tests. Let's make it say all our rules. This is the new second half:

```java
    private static final AuthUser ADA = new AuthUser(1, Role.CUSTOMER);

    private OrdersService orders;

    @BeforeEach
    void buildTheService() {
        // null: these tests never start a transaction.
        orders = new OrdersService(new InMemoryOrdersRepository(new FakeMenuRepository()),
                new MenuService(new FakeMenuRepository()), null, new Policy());
    }

    @Test
    void theTotalIsPriceTimesQuantity() {
        Order order = orders.place(ADA, new PlaceOrder(8, 3), "a-new-key");
        assertEquals(4500, order.totalNaira());
    }

    @Test
    void cannotOrderAFinishedDish() {
        assertThrows(DishUnavailableException.class,
                () -> orders.place(ADA, new PlaceOrder(9, 1), "a-new-key"));
    }

    @Test
    void cannotOrderTwentyOnePlates() {
        assertThrows(BadQuantityException.class,
                () -> orders.place(ADA, new PlaceOrder(8, 21), "a-new-key"));
    }

    @Test
    void cannotOrderMoreThanThereIs() {
        assertThrows(NotEnoughPortionsException.class,
                () -> orders.place(ADA, new PlaceOrder(8, 6), "a-new-key"));
    }
```

In the fake store above it, dish 8 is new, and `replace` now returns `true` instead of throwing:

```java
            if (dishId == 8) {
                return Optional.of(new Dish(8, "Ofada", 1500, true, 5, null));
            }
            return dishId == 9 ? Optional.of(new Dish(9, "Asun", 2000, false, 0, null)) : Optional.empty();
```

Every good test has the same three parts:

1. **Prepare**: `@BeforeEach` builds everything new for each test. So no test finds the leftovers of another one.
2. **Do one thing**: one order.
3. **Check**: the total, or the refusal.

And read the names aloud: "cannot order more than there is". When that one turns red, you know what broke before you've opened the file.

## Step 3: time without waiting
<!-- bite: 3a68741a-4cbc-4d40-b3f9-6ff2202ebb14 -->

After five wrong passwords, the next guess must wait 3 minutes. Will your test wait 3 minutes too? In [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]] we let `TokenBucket` take its clock from outside. Here's why. In the `shared` test folder, `FakeClock.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;

/** A clock that stands still until a test moves it. */
public class FakeClock extends Clock {

    private Instant now = Instant.parse("2026-01-01T12:00:00Z");

    public void forward(Duration time) {
        now = now.plus(time);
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
```

## Step 3: 179 seconds, and one more
<!-- bite: 3c5fee0b-a13e-4f42-b6a2-5a40049a20ef -->

It stands still until the test moves it. And `TokenBucketTest.java`:

```java
package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import org.junit.jupiter.api.Test;

class TokenBucketTest {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    private final FakeClock clock = new FakeClock();
    private final TokenBucket bucket = new TokenBucket(5, WINDOW, clock);

    private void empty() {
        for (int i = 0; i < 5; i++) {
            assertTrue(bucket.take().allowed());
        }
    }

    @Test
    void theSixthMustWaitThreeMinutes() {
        empty();
        assertEquals(new TokenBucket.Take(false, 0, 180), bucket.take());
        clock.forward(Duration.ofSeconds(179));
        assertFalse(bucket.take().allowed());
        clock.forward(Duration.ofSeconds(1));
        assertTrue(bucket.take().allowed());
        assertFalse(bucket.take().allowed());
    }

    @Test
    void aTokenComesBack() {
        empty();
        bucket.giveBack();
        assertTrue(bucket.take().allowed());
        assertFalse(bucket.take().allowed());
    }

    @Test
    void neverHoldsMoreThanFive() {
        clock.forward(Duration.ofDays(1));
        empty();
        assertFalse(bucket.take().allowed());
        clock.forward(Duration.ofDays(1));
        bucket.giveBack();
        empty();
        assertFalse(bucket.take().allowed());
    }

    @Test
    void fullBucketsAreThrownAway() {
        TokenBuckets buckets = new TokenBuckets(5, WINDOW, clock);
        buckets.of("quiet").take();
        for (int i = 0; i < 5; i++) {
            buckets.of("busy").take();
        }
        clock.forward(Duration.ofMinutes(4));   // enough to refill one token, not five
        buckets.of("new");
        assertEquals(2, buckets.size());        // "quiet" is gone
        assertFalse(buckets.of("busy").isFull());
    }
}
```

179 seconds: still closed. One more: open. A real clock could never test that so exactly, and this takes a hundredth of a second.

It works for everything that depends on time. If a class asks the computer for the time by itself, you can't test it like this. So let it take a `Clock`.

## Step 4: people for our tests
<!-- bite: 51460524-2b11-4491-a063-3e802572c767 -->

For HTTP tests we need people who are logged in. Going through `/auth/login` each time would hash a password each time, a third of a second. We don't have to: the test can make a token itself. Put `TestUsers.java` into the test folder next to `RouteAuditTest`:

```java
package com.mamaput.mamaput;

import com.mamaput.mamaput.auth.AccessTokens;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import java.util.UUID;
import org.springframework.stereotype.Component;

/** Makes people for tests, and tokens for them, without hashing a password. */
@Component
public class TestUsers {

    private final UsersRepository users;
    private final AccessTokens accessTokens;

    public TestUsers(UsersRepository users, AccessTokens accessTokens) {
        this.users = users;
        this.accessTokens = accessTokens;
    }

    public AuthUser add(Role role) {
        User user = users.create(UUID.randomUUID() + "@test.example", "Test", "no-password");
        users.updateRole(user.id(), role);
        return new AuthUser(user.id(), role);
    }

    /** What goes into the Authorization header. */
    public String bearer(AuthUser user) {
        return "Bearer " + accessTokens.sign(user);
    }
}
```

`@Component` works in the test folder too. Spring finds the class when tests run, and it's never part of the real app.

## Step 5: a request through the whole app
<!-- bite: e7f3fc98-428c-47a0-b4a0-5f252a6084fc -->

A unit test can't see that somebody forgot `@RequiresLogin`, or that two filters stand in the wrong order. For that, a request must go all the way. Save this as `OrdersHttpTest.java` in the `orders` test folder:

```java
package com.mamaput.mamaput.orders;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.Role;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

@SpringBootTest
@AutoConfigureMockMvc
class OrdersHttpTest {

    private static final String ONE_JOLLOF = """
            {"dishId": 1, "quantity": 1}""";

    @Autowired
    MockMvc mockMvc;

    @Autowired
    TestUsers testUsers;

    String ada;

    @BeforeEach
    void addAda() {
        ada = testUsers.bearer(testUsers.add(Role.CUSTOMER));
    }

    private MockHttpServletRequestBuilder order(String key, String body) {
        return post("/orders").header("Authorization", ada).header("Idempotency-Key", key)
                .contentType(MediaType.APPLICATION_JSON).content(body);
    }

    private static String newKey() {
        return UUID.randomUUID().toString();
    }

    @Test
    void orderingNeedsALogin() throws Exception {
        mockMvc.perform(post("/orders").contentType(MediaType.APPLICATION_JSON).content(ONE_JOLLOF))
                .andExpect(status().isUnauthorized())
                .andExpect(content().contentType(MediaType.APPLICATION_PROBLEM_JSON))
                .andExpect(header().exists("WWW-Authenticate"))
                .andExpect(jsonPath("$.code").value("login-required"));
    }

    @Test
    void aRetryGetsTheFirstAnswerAgain() throws Exception {
        String key = newKey();
        String first = mockMvc.perform(order(key, ONE_JOLLOF))
                .andExpect(status().isCreated())
                .andExpect(header().doesNotExist("Idempotent-Replayed"))
                .andReturn().getResponse().getContentAsString();
        mockMvc.perform(order(key, ONE_JOLLOF))
                .andExpect(status().isCreated())
                .andExpect(header().string("Idempotent-Replayed", "true"))
                .andExpect(content().string(first));
    }

    @Test
    void aBadQuantityIsNamed() throws Exception {
        mockMvc.perform(order(newKey(), """
                        {"dishId": 1, "quantity": 0}"""))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code").value("invalid-request"))
                .andExpect(jsonPath("$.errors[0].path").value("quantity"));
    }

    @Test
    void somebodyElsesOrderIsNotFound() throws Exception {
        String where = mockMvc.perform(order(newKey(), ONE_JOLLOF)).andReturn().getResponse().getHeader("Location");
        mockMvc.perform(get(where).header("Authorization", ada)).andExpect(status().isOk());
        String bayo = testUsers.bearer(testUsers.add(Role.CUSTOMER));
        mockMvc.perform(get(where).header("Authorization", bayo)).andExpect(status().isNotFound());
    }
}
```

`@SpringBootTest` starts the whole app, and MockMvc gives it the request. Every filter, the gate, the controller and the service do their real work. The stores are the ones in memory, because we don't switch on the `postgres` profile.

Notice what we check: the status, the code, a header, a field. That's what the phone sees. We don't check which method called which. If you tidy up the code tomorrow and the phone notices nothing, these tests shouldn't notice either.

Then we did what you should do with every new test. We broke the app, with the idempotency filter before the login, and ran it:

```text
OrdersHttpTest.aRetryGetsTheFirstAnswerAgain:69 Response header 'Idempotent-Replayed' expected:<true> but was:<null>
```

## Step 6: all of the app, or only a slice?
<!-- bite: 2a625ac3-bd3a-4e71-9c78-8666ca0c9c81 -->

`MenuControllerTest` starts differently, with `@WebMvcTest(MenuController.class)`. That's a **slice**. It starts one controller, the filters and the error handler, but no services and no stores. You put mocks in their place.

Which one should you take?

1. **The slice** is good for one question about one controller: "is the total in `meta`?" But look how our `MenuControllerTest` has grown. Each time a filter needed something new, we had to add another mock, though the menu hadn't changed.
2. **The whole app** needs no mocks, and it tests how the parts fit together. It starts more slowly.

For this app we use the whole app for new HTTP tests. In a very big app, where starting takes a minute, slices pay off.

Be careful with mocks in general. A mock says whatever you told it to say, even when the real thing no longer does. Then the test is green, and the app is broken. We prefer fakes.

## What MockMvc can't see
<!-- bite: 2b5b48ae-c21b-4468-9c98-f1dd0ef2b284 -->

MockMvc has no network and no Tomcat. So nothing that Tomcat does is tested. We sent a 3 MB photo to the real app and got 413. Through MockMvc, the same photo was accepted, because Tomcat does the counting.

The same goes for time limits, slow connections and broken headers. For those you need the real app on a real port. That's what `curl` is still good for.

## Running them
<!-- bite: d01f851b-1761-432c-a591-f644b25f890c -->

```bash
./mvnw test                            # everything
./mvnw test -Dtest=TokenBucketTest     # one class, while you're working on it
```

Maven runs every class whose name ends in `Test`. Give a class another name, and it silently never runs. If you ever wonder, look at the number of tests in the last lines. After this lesson it's 43.

## The Java in this lesson
<!-- bite: 1e550110-1dbb-4f30-af7d-662b3cfbe8f6 -->

1. **`@BeforeEach`**: This method runs before every single test in the class.
2. **`assertThrows(Type.class, () -> ...)`**: The test passes only if this code throws an exception of that type.
3. **`extends Clock`**: Java's own `Clock` is made to be replaced. We write our own and decide what time it is.
4. **`mockMvc.perform(...).andExpect(...)`**: Send, then check. You can put as many checks in a row as you like.
5. **`jsonPath("$.errors[0].path")`**: Finds a place in the JSON. `$` is the whole answer, and `[0]` is the first one in a list.

## Your project so far
<!-- bite: 3095131e-811a-4e23-b7b3-0d5d439eda08 -->

```text
mama-put/
└── src/test/java/com/mamaput/mamaput/
    ├── TestUsers.java                 ← NEW: people and tokens for tests
    ├── orders/
    │   ├── OrdersServiceTest.java     ← four rules now
    │   └── OrdersHttpTest.java        ← NEW: requests through the whole app
    └── shared/
        ├── FakeClock.java             ← NEW: time that waits for us
        └── TokenBucketTest.java       ← NEW
```

Only tests changed. The app is the same as before.

## Common pitfalls
<!-- bite: 3d0d3922-aa6a-4f22-b551-5001972c1650 -->

1. **A test that has never been red.** Break the code once. If the test stays green, it tests nothing.
2. **Tests that need each other's leftovers.** They fail when they run in another order. Build everything new each time.
3. **Waiting for real time.** Hand in a clock.
4. **Checking how instead of what.** "It called `findById` once" breaks when you tidy up, and says nothing about the rule.
5. **Only testing what goes well.** Most bugs live in the refusals: the 401, the 21st plate, somebody else's order.

## Check your understanding
<!-- bite: 5395ff33-4057-4ed4-b4ea-04e14807f4ff -->

Try each one before you open the answer.

1. <!-- q: mcq id="e99fff4f" -->
   Somebody puts the idempotency filter before the login filter. Which kind of test catches it?

   - [x] An HTTP test through the whole app
   - [ ] A unit test of the policy
   - [ ] A unit test of the token bucket
   - [ ] None, because the app still starts

   <details><summary>Answer</summary>

   Only a request that goes through all the filters shows that their order is wrong.

   </details>

2. <!-- q: open id="a9347701" -->
   Why does `TestUsers` make tokens directly instead of calling `/auth/login` in every test?

   <details><summary>Answer</summary>

   Logging in hashes a password, and that takes a third of a second each time. And if the login broke, every test would fail, and you couldn't see where the real problem is. The login has its own tests.

   </details>

3. <!-- q: exact id="1cf6f6ba" answer="100" -->
   300 tests each hash one password. One hash takes a third of a second. How many seconds does that add?

   <details><summary>Answer</summary>

   300 / 3 = 100 seconds. Nobody runs tests that take that long, and then they don't help.

   </details>

4. <!-- q: open id="822519e8" -->
   All tests are green, but in the real app a 3 MB photo gives a different answer than in the test. Why?

   <details><summary>Answer</summary>

   The size limit is Tomcat's work, and MockMvc runs without Tomcat. Things like that need a check against the running app.

   </details>

5. <!-- q: mcq id="2663fdca" -->
   A test checks "the service called `findById` exactly once". Why is that weaker than "placing 21 plates is refused"?

   - [x] It tests *how* the code works, not *what* the caller sees
   - [ ] It is slower than the refusal test
   - [ ] It needs a database
   - [ ] It cannot run without a port

   <details><summary>Answer</summary>

   It breaks as soon as you tidy up the code, even when everything still works. And it doesn't tell you whether the rule holds.

   </details>

6. <!-- q: open id="fc22019b" -->
   `TokenBucketTest` moves the clock by 179 seconds, checks, and then moves it by one more. Why not just 180?

   <details><summary>Answer</summary>

   With only 180, a bucket that refills too early would pass too. The 179 shows that it's still closed, and the last second shows that it opens exactly then.

   </details>

## Practice
<!-- bite: 5ebe07c4-b61f-45a3-913e-140154ef27ce -->

1. Write an HTTP test: a customer who tries to restock gets 403, and somebody from the staff gets 200.
2. Write one for the menu: a customer doesn't see `portionsLeft`, and the staff does.
3. Remove `@RequiresPermission` from one route, run all the tests, and see who complains. Put it back.

**Done when** each of your tests was red once, because you broke something, and all of them are green now.

## Before moving on
<!-- bite: 494c5507-b31c-468e-a9e4-9ae03f47aa35 -->

Our rules have tests, and requests go through the whole app in a second or two.

Three kinds of mistakes still get through: a role that can do one thing too many, an answer that no longer matches the docs, and SQL that only fails on a real database.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/037-testing-2|Testing 2: Permissions, Contracts and a Real Database]]. One table for all roles and routes, and 20 customers who want the last 5 plates.

## Related
<!-- bite: c5798fc8-03bc-4845-b545-96e8a54a606c -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Previous: Idempotency 2]]
- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]]: the idea in any framework

## About this lesson
<!-- bite: 8a7101a7-d64e-43ca-b6c0-ab9efe5103e4 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All 43 tests pass, and the times are from one run on one laptop, so yours will differ. We broke the filter order and the bucket on purpose, and the tests noticed. The practice tasks were not run.
- **Level:** Intermediate → Advanced. Lesson 36, part 1 of 2 on testing, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the kinds of tests, fakes and mocks, a clock for tests, HTTP tests with MockMvc through the whole app, slices, and what MockMvc can't see.
