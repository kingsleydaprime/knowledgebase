---
id: 33ac1368-d1ce-4aa5-ab3b-655795d7dccc
---

# Testing 2: Permissions, Contracts and a Real Database

**Three more kinds of test catch what the fast ones can't: a permissions table, a contract test, and a test on a real database.**

## Before you start
<!-- bite: 5c5d3513-5577-4b16-bf23-7bf78025bb81 -->

You should have the 43 tests from [[backend/frameworks/spring-boot/04-who-can-do-what/036-testing-1|Testing 1]], and PostgreSQL running.

After this lesson you will be able to:

1. Check every role on every route with one table.
2. Notice when an answer holds something your docs don't mention.
3. Give your tests their own database.
4. Write a test for a race, and avoid the setting that quietly ruins it.

## What these tests add
<!-- bite: 6eac48e6-3458-4f63-89cd-8161beb0bbaf -->

The tests from part 1 ask about one thing at a time: one rule, one route. But some mistakes hide in the gaps between them. Is there a route that nobody thought about? Does an answer say more than it should? Does the SQL still hold when 20 people push at once?

This is part 2 of 2. We write one test for each of these questions.

## Where we stopped
<!-- bite: 9e208fd7-4e63-4795-85ea-51612e70d916 -->

`OrdersHttpTest` knows that ordering needs a login. Nothing knows whether a *customer* can restock the kitchen. We have 39 operations and four kinds of people. That's far too much to write one by one, and too important to leave out.

## Think of it like this
<!-- bite: 98e9337d-1b49-4011-bac4-e4037e302b25 -->

Mama hires a guard for the back door. She doesn't tell him a story about each worker. She gives him a list: names down the side, doors across the top, and a tick or a cross in each box.

Anybody can check such a list in a minute. An empty box jumps out at you. And if she builds a new door, the list has no column for it, and the guard asks.

**Where the picture stops working.** The guard uses his list to decide. Ours decides nothing. The gate in the app does that. Our list says what we *want*, and the test compares the two.

## Terms used in this lesson
<!-- bite: e2c5232a-b8f8-4f5c-8687-3c59624b64ed -->

1. **Permissions table**: This is a list of every route and every role, with the answer we expect for each pair.
2. **Parameterized test**: This is one test method that runs many times, each time with other values.
3. **Contract**: This is what we promise to people who use our API. For us, it's the docs page.
4. **Race test**: This is a test where many threads do the same thing at the same moment, to see whether a rule holds.
5. **Test database**: This is a database only for tests. It may be emptied at any time.

## Step 1: one table for everybody
<!-- bite: b37392b9-77f8-4dd0-8a6f-f106ca3ce54a -->

Save this as `PermissionsTableTest.java`, next to `RouteAuditTest`:

```java
package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.request;

import com.mamaput.mamaput.auth.Role;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.HttpMethod;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerMapping;

@SpringBootTest
@AutoConfigureMockMvc
class PermissionsTableTest {

    /** Who gets past the gate? "in" means that the answer is neither 401 nor 403. */
    private static final String TABLE = """
            route                              | nobody | customer | staff | admin
            GET    /v2/menu                    | in     | in       | in    | in
            GET    /v2/menu/specials           | in     | in       | in    | in
            GET    /v2/menu/{dishId}           | in     | in       | in    | in
            POST   /v2/menu                    | 401    | 403      | in    | in
            POST   /v2/menu/restock            | 401    | 403      | in    | in
            POST   /v2/menu/{dishId}/restock   | 401    | 403      | in    | in
            POST   /v2/menu/{dishId}/photo     | 401    | 403      | in    | in
            PATCH  /v2/menu/{dishId}           | 401    | 403      | in    | in
            DELETE /v2/menu/{dishId}           | 401    | 403      | in    | in
            GET    /orders                     | 401    | in       | in    | in
            POST   /orders                     | 401    | in       | in    | in
            GET    /orders/{orderId}           | 401    | in       | in    | in
            PATCH  /orders/{orderId}           | 401    | in       | in    | in
            GET    /orders/summary             | 401    | 403      | in    | in
            PATCH  /orders/{orderId}/status    | 401    | 403      | in    | in
            POST   /auth/signup                | in     | in       | in    | in
            POST   /auth/login                 | in     | in       | in    | in
            POST   /auth/refresh               | in     | in       | in    | in
            POST   /auth/logout                | in     | in       | in    | in
            GET    /auth/me                    | 401    | in       | in    | in
            PATCH  /admin/users/{userId}/role  | 401    | 403      | 403   | in
            """;

    @Autowired
    MockMvc mockMvc;

    @Autowired
    TestUsers testUsers;

    @Autowired
    RequestMappingHandlerMapping routes;

    @ParameterizedTest(name = "{0}")
    @CsvSource(delimiter = '|', useHeadersInDisplayName = true, textBlock = TABLE)
    void theGateFollowsTheTable(String route, String nobody, String customer, String staff, String admin)
            throws Exception {
        assertEquals(List.of(nobody, customer, staff, admin),
                List.of(knock(route, null), knock(route, Role.CUSTOMER),
                        knock(route, Role.STAFF), knock(route, Role.ADMIN)));
    }

    /** Sends an empty request. Whoever gets in is refused later, so nothing really changes. */
    private String knock(String route, Role role) throws Exception {
        String[] parts = route.split(" +");
        var request = request(HttpMethod.valueOf(parts[0]), parts[1].replaceAll("\\{.*?}", "999999"))
                .contentType(parts[1].endsWith("/photo") ? "multipart/form-data" : "application/json")
                .content("{}");
        if (role != null) {
            request.header("Authorization", testUsers.bearer(testUsers.add(role)));
        }
        int status = mockMvc.perform(request).andReturn().getResponse().getStatus();
        return status == 401 || status == 403 ? String.valueOf(status) : "in";
    }

    @Test
    void everyRouteHasARow() {
        Set<String> rows = new TreeSet<>();
        TABLE.lines().skip(1).forEach(line -> rows.add(line.split("\\|")[0].trim().replaceAll(" +", " ")));
        Set<String> ours = new TreeSet<>();
        routes.getHandlerMethods().forEach((route, handler) -> {
            if (handler.getBeanType().getName().startsWith("com.mamaput.")) {
                for (var method : route.getMethodsCondition().getMethods()) {
                    route.getPatternValues().forEach(path -> ours.add(method + " " + path));
                }
            }
        });
        // The two older menus have the same marks as /v2. RouteAuditTest checks that.
        ours.removeIf(route -> route.contains(" /menu") || route.contains(" /v1/menu"));
        assertEquals(ours, rows);
    }
}
```

## Step 1: reading the table
<!-- bite: 82204d59-9d95-4335-95f5-67450943e341 -->

Read the table first, not the code. Mama could read it. `401` means "who are you?", `403` means "not you", and `in` means the gate let them pass.

Each row is one test, and each test knocks four times: as nobody, a customer, the staff and an admin. That's 21 rows and 84 knocks, in under a second.

## Step 1: knocking without changing anything
<!-- bite: 3f7a1282-8bd0-4783-b0f9-080c924d1701 -->

How do we knock at `DELETE /v2/menu/{dishId}` without deleting a dish? We ask for dish 999999, which doesn't exist, and send an empty `{}`. The gate answers before anybody looks at the dish or the body. So a customer hears 403. The staff gets past the gate and hears 404, and that counts as `in`.

This has a price. The table tests the *gate*, and nothing behind it. It can't tell you whether Ada can read Bayo's order, because both are customers. `OrdersHttpTest` has a test for that.

And if somebody adds a route and forgets the table? `everyRouteHasARow` asks Spring for all our routes and compares. We took `@RequiresPermission` off the restock route, to see what happens:

```text
PermissionsTableTest.theGateFollowsTheTable:63 expected: <[401, 403, in, in]> but was: <[in, in, in, in]>
```

## Step 2: do we keep our promises?
<!-- bite: 0a7bf16e-1094-4242-ab2a-e5b86e57f5f8 -->

`OpenApiContractTest` has counted our operations since [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs 2]]. It reads the docs. But does it ever look at a real answer? No. The docs could say one thing and the app send another.

So add a test that compares them. The class needs `TestUsers` now:

```java
    @Autowired
    TestUsers testUsers;
```

```java
    @Test
    void answersHoldOnlyWhatTheDocsPromise() {
        JsonNode document = read("/v3/api-docs", null);
        String cook = testUsers.bearer(testUsers.add(Role.STAFF));
        Map.of("/v1/menu/1", "DishV1View", "/v2/menu/1", "DishV2View", "/auth/me", "MeView")
                .forEach((path, schema) -> {
                    Set<String> surprises = new TreeSet<>(read(path, cook).at("/data").propertyNames());
                    assertFalse(surprises.isEmpty(), path + " gave no data");
                    surprises.removeAll(fieldsOf(document, schema));
                    assertEquals(Set.of(), surprises, path + " sends fields that the docs don't mention");
                });
    }

    private JsonNode read(String path, String authorization) {
        try {
            var request = get(path);
            if (authorization != null) {
                request.header("Authorization", authorization);
            }
            return objectMapper.readTree(mockMvc.perform(request).andReturn().getResponse().getContentAsString());
        } catch (Exception ex) {
            throw new IllegalStateException(ex);
        }
    }
```

The older test can use `read` too, so its first lines become one:

```java
        JsonNode document = read("/v3/api-docs", null);
```

And at its end, it now checks that the docs name exactly one way to log in:

```java
        assertEquals(Set.of("bearerAuth"),
                new TreeSet<>(document.at("/components/securitySchemes").propertyNames()));
```

We let `/auth/me` send the password hash, but hid the field from the docs. The test said:

```text
/auth/me sends fields that the docs don't mention ==> expected: <[]> but was: <[passwordHash]>
```

**What it doesn't catch.** Springdoc writes the docs from our code. If you add `passwordHash` to a view and don't hide it, the docs change with it, and the two still agree. For the dishes, the older test has the list of fields written out, so it notices. `MeView` has no such list yet. That's a practice task.

## Step 3: a database only for tests
<!-- bite: ca53c9d1-4654-4682-accc-7ffd0b587a1e -->

Until now, our tests with the `postgres` profile used the same database as the app. A test that cleans up badly could delete real orders. So make a second database on the same PostgreSQL:

```bash
createdb -h localhost -U postgres mama_put_test
```

And add a line to `src/test/resources/config/application.properties`:

```properties
spring.datasource.url=${TEST_DATABASE_URL:jdbc:postgresql://localhost:5432/mama_put_test}
```

This file is only read when tests run, and it wins over the normal one. Flyway fills the new database with all our tables the first time.

Notice the name `TEST_DATABASE_URL`. If the tests listened to `DATABASE_URL`, then one day somebody would have the real address in that variable, and type `./mvnw test`.

## Seeing the test database
<!-- bite: 76b655f2-e13d-4677-91d7-303228a79a4f -->

![Two databases on one PostgreSQL. The app, started with ./mvnw spring-boot:run, uses mama_put, which holds Mama's real orders. The tests, started with ./mvnw test, use mama_put_test, which may be emptied at any time. The tests never touch mama_put.](../../../images/sb6-test-db.svg)

## Another way: Testcontainers
<!-- bite: aaebce0c-e759-4c2f-a953-ee1b13f22f5a -->

Many teams use **Testcontainers**. It's a library that starts a fresh PostgreSQL in a container for the tests, and throws it away afterwards.

1. **What you gain**: Always an empty database, always the version you name, and the same on every computer. Nobody has to run `createdb`.
2. **What it costs**: Docker must run wherever the tests run, and starting the container takes extra time.

We use a second database, because PostgreSQL is already there and it's one command. The price is that leftovers stay, so our tests must clean up after themselves. The tests themselves would look the same with both. We didn't run Testcontainers for this lesson.

## Step 4: twenty customers, five plates
<!-- bite: 479deb59-58c0-4c8a-8954-57fba2f0b7ca -->

Since [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]], we've said that Mama can't sell a plate twice. Now a test says it. Save this as `LastPlatesTest.java` in the `orders` test folder:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("postgres")
class LastPlatesTest {

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    long dishId;

    @BeforeEach
    void cookFivePlates() {
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Last plates rice', 1000, 5) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    /** One customer who doesn't give up when the kitchen says "busy, try again". */
    private String orderOnePlate(AuthUser customer) {
        while (true) {
            try {
                orders.place(customer, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
                return "got it";
            } catch (BusyTryAgainException ex) {
                // try again
            } catch (RuntimeException ex) {
                return ex.getClass().getSimpleName();
            }
        }
    }

    @Test
    void twentyCustomersShareFivePlates() throws Exception {
        List<Future<String>> answers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 20; i++) {
                AuthUser customer = testUsers.add(Role.CUSTOMER);
                answers.add(threads.submit(() -> orderOnePlate(customer)));
            }
        }
        List<String> sorted = new ArrayList<>();
        for (Future<String> answer : answers) {
            sorted.add(answer.get());
        }
        sorted.sort(null);

        List<String> expected = new ArrayList<>();
        for (int i = 0; i < 20; i++) {
            expected.add(i < 15 ? "NotEnoughPortionsException" : "got it");
        }
        assertEquals(expected, sorted);
        assertEquals(0, jdbc.queryForObject("SELECT portions_left FROM dishes WHERE id = ?", Integer.class, dishId));
    }
}
```

## Step 4: what the race test tells us
<!-- bite: 1afd7d33-51ea-4389-8edb-1d1edac0c7de -->

Five customers get a plate, and fifteen hear that there aren't enough. Not six, and not four. Then we look into the table: 0 plates left.

`BusyTryAgainException` isn't a failure here. When many people order at once, the database sometimes says "try again", and a real app would do so. So the test does it too.

When we took `portions_left >= :quantity` out of the SQL, this test failed. No test with stores in memory can see that, because they never run that line of SQL.

## The setting that ruins it
<!-- bite: f31925c4-4718-463a-a661-124d1ba183a0 -->

You'll often see database tests with `@Transactional` on the class. Spring then puts each test into a transaction and undoes everything at the end. No cleaning up! For many tests that's lovely.

For this one, it's a trap. We tried it, and all twenty customers got the same answer:

```text
20 × DishNotFoundException
```

Why? The test puts the dish into a transaction that never gets committed. The twenty threads have their own connections, and for them the dish doesn't exist. Nobody ever raced.

We were lucky that it failed so loudly. So here's the rule: when a test has more than one thread, let it really commit, and clean up yourself. That's what `@AfterEach` does here.

## Step 5: tests you can trust
<!-- bite: 56cfab0d-8d27-441a-af15-bad106dfd7d0 -->

A test that sometimes fails for no reason is worse than none. After a week, nobody looks at red any more. Four habits keep them honest:

1. **Everybody brings their own data.** `LastPlatesTest` cooks its own dish and makes its own people. It never counts on dish 1.
2. **Clean up, even after a failure.** `@AfterEach` runs in both cases.
3. **Never sleep and hope.** Use a fake clock, or wait for the thread to finish, as `answer.get()` does.
4. **See it red once.** Break the code, watch the test fail, and put the code back.

## The Java in this lesson
<!-- bite: 8a979cbc-d462-4238-bdc5-f8433800aec5 -->

1. **`@ParameterizedTest`**: Runs the method once for each row.
2. **`@CsvSource(delimiter = '|', textBlock = TABLE)`**: The rows come from this text, with `|` between the values. With `useHeadersInDisplayName = true`, the first line is the heading and not a row.
3. **`Executors.newFixedThreadPool(20)`**: Twenty workers. At the end of the `try`, Java waits until all of them are done.
4. **`Future<String>`**: An answer that comes later. `get()` waits for it.
5. **`ours.removeIf(...)`**: Takes everything out of the set that fits the rule.

## Your project so far
<!-- bite: f13773e6-b23d-41a5-8d71-f12b36f24c41 -->

```text
mama-put/
└── src/test/
    ├── java/com/mamaput/mamaput/
    │   ├── PermissionsTableTest.java      ← NEW: every role on every route
    │   ├── OpenApiContractTest.java       ← + answers compared with the docs
    │   └── orders/LastPlatesTest.java     ← NEW: a race on the real database
    └── resources/config/
        └── application.properties         ← + the test database
```

There are 67 tests now, and the app itself didn't change.

## Common pitfalls
<!-- bite: 466f722e-71ed-4139-a43e-a7e880031b62 -->

1. **Tests on the real database.** One bad `DELETE` and Mama's orders are gone.
2. **`@Transactional` on a test with threads.** The other threads never see your data.
3. **Correcting the table when the test is red.** First ask which of the two is wrong. Often it's the app.
4. **A race test that can't lose.** Take the protection out once. If the test stays green, nothing raced.
5. **Trusting the table for everything.** It tests the gate, and not whose order it is.

## Check your understanding
<!-- bite: 476142e9-00f2-4183-a8a0-6806b42caa7d -->

Try each one before you open the answer.

1. <!-- q: mcq id="cead3afe" -->
   Somebody removes `portions_left >= :quantity` from the SQL that takes portions. Which kind of test catches it?

   - [x] The race test on a real database
   - [ ] A unit test with stores in memory
   - [ ] An HTTP test with stores in memory
   - [ ] The permissions table

   <details><summary>Answer</summary>

   Only a test that uses the real store runs that SQL. The stores in memory have their own Java code for the same rule.

   </details>

2. <!-- q: mcq id="4f8a5a87" -->
   An answer starts sending `passwordHash`, and the docs don't mention it. Which kind of test catches it?

   - [x] The contract test
   - [ ] A unit test
   - [ ] The permissions table
   - [ ] None, because extra fields are harmless

   <details><summary>Answer</summary>

   The contract test compares the fields in a real answer with the fields in the docs. Extra fields are never harmless: that's how secrets get out.

   </details>

3. <!-- q: open id="723ab9a3" -->
   A test puts a dish into the database and lets 20 threads order it. Why must it not run with `@Transactional`?

   <details><summary>Answer</summary>

   The dish would sit in the test's own transaction, which is never committed. The threads use other connections and can't see it, so they all hear "no such dish", and nothing is tested.

   </details>

4. <!-- q: exact id="a41d07c9" answer="84" -->
   A permissions table has 21 routes. Each one is tried as nobody, a customer, the staff and an admin. How many requests is that?

   <details><summary>Answer</summary>

   21 × 4 = 84.

   </details>

5. <!-- q: open id="b7e25f18" -->
   In the permissions table, the staff gets 404 for `DELETE /v2/menu/999999`. Why do we count that as "in"?

   <details><summary>Answer</summary>

   The gate comes first. A 404 means the gate let them pass, and only then did somebody look for the dish. Had they not been allowed, the answer would be 401 or 403.

   </details>

6. <!-- q: open id="0c93d6ea" -->
   Why do our tests read `TEST_DATABASE_URL` and not `DATABASE_URL`?

   <details><summary>Answer</summary>

   Because `DATABASE_URL` may hold the address of the real database. With their own variable, the tests can't delete real data by accident.

   </details>

## Practice
<!-- bite: adddc1cb-3d57-4dfc-9fa6-1586e26f8802 -->

1. Write out the fields of `MeView` in `OpenApiContractTest`, as we did for the dishes. Then add a field to the record and see the test fail.
2. Write a test on the real database for refresh tokens: use the same one in two threads at once. How many succeed? What happens to the other tokens of that person?
3. Pick one `curl` check from an earlier lesson that no test covers yet, and write the test.

**Done when** each new test was red once, all of them are green, and running them leaves your `mama_put` database unchanged.

## Before moving on
<!-- bite: 41720ebe-a214-42cd-84af-8d1c9444d74d -->

This part of the course is done. We know who's asking and what they may do, we survive a crowd, one tap makes one order, and 67 tests watch over it.

But ordering still only writes a row. Mama would like to be *paid*. For that, we have to talk to another company's server. And when somebody calls us and says "Ada has paid 3,000 naira", we have to know whether to believe them.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/038-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]]. We send Ada to a page where she can pay.

## Related
<!-- bite: 195d7f50-c5dc-4fbb-9693-f03838902f24 -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/036-testing-1|Previous: Testing 1]]
- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]]: the idea in any framework
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]]: how many customers before it falls over?

## About this lesson
<!-- bite: f14c8234-61f7-4b3c-b1b7-0e3209dc8460 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All 67 tests pass. We broke three things on purpose (a route without its mark, a secret in an answer, no check for the plates left), and the tests noticed each one. `@Transactional` on the race test was tried too. Testcontainers and the practice tasks were not run.
- **Level:** Intermediate → Advanced. Lesson 37, part 2 of 2 on testing, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a permissions table for every route and role, a contract test on real answers, a separate test database, and a race test with real commits.
