---
id: 33ac1368-d1ce-4aa5-ab3b-655795d7dccc
---

# Testing 2: Permissions, Contracts and a Real Database

**These tests are three kinds that catch what unit and HTTP tests can't: a permissions table, a contract test and an integration test against a real database.**

## Before you start
<!-- bite: 5c5d3513-5577-4b16-bf23-7bf78025bb81 -->

You should have the JUnit suite, full-context MockMvc harness and test-token helper from [[backend/frameworks/spring-boot/04-who-can-do-what/036-testing-1|Testing 1]], growing the audit test that started in [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3]].

After this lesson you will be able to:

1. Test every actor class against the routes that matter from one generated table — the 029 inventory and the 030 policy, asserted against the running app.
2. Grow API Docs 2's contract test to this subject's current pin (39) plus its security schemes, so the document cannot drift from the guards.
3. Run integration tests against a real, throwaway PostgreSQL with Testcontainers — including the Transaction and Isolation 2 race as a real committed-commits test, and knowing exactly how a test-managed transaction would silently neuter it.

## What these tests add
<!-- bite: 6eac48e6-3458-4f63-89cd-8161beb0bbaf -->

Our unit and HTTP tests run in seconds with no database. So what about the bugs that only show across many roles at once, in the gap between docs and code, or in real SQL with real races? A **permissions table** catches one wrong corner among many roles and routes; a **contract test** catches a response (or a security scheme) that drifted from the document; an **integration test** catches SQL, constraint and race bugs that only exist in a real database — with real commits.

This is part 2 of 2. We write all three, then finish with what makes a test worth keeping.

## Where we stopped
<!-- bite: 9e208fd7-4e63-4795-85ea-51612e70d916 -->

Part 1 left us with fast tests that use in-memory repositories. They can't see a typo in a column name, a missing constraint, or two transactions racing for the last plate. And nobody has checked every role against every route: the policy switch is unit-tested, the audit test proves annotations exist, but nothing asserts that a *customer* actually receives 403 from the photo route end to end.

## Terms used in this lesson
<!-- bite: e2c5232a-b8f8-4f5c-8687-3c59624b64ed -->

1. **Integration test**: This tests our code together with a real outside system, here a real PostgreSQL database in a container Testcontainers starts and stops for the test class.
2. **Contract test**: This checks that what we send matches what we promised: our responses and guards against our documented schemas and schemes.
3. **Flaky test**: This is a test that sometimes passes and sometimes fails with no code change. Flaky tests are worse than no tests, because people learn to ignore failures.
4. **Test-managed transaction**: This is Spring's test support wrapping a test method in a transaction it rolls back at the end — convenient for ordinary tests, and a trap for any test that needs real commits.

## Step 1: a table of permissions, generated
<!-- bite: b37392b9-77f8-4dd0-8a6f-f106ca3ce54a -->

Authorization has many combinations (roles × actions × ownership), and they're easy to get wrong in one corner. Write them as a table and let the test framework generate one named test per row. The rows below are derived, not collected: the 39-operation inventory from Security 2, classified by the audit (13 public, 5 login-gated, 21 permission-gated), crossed with four actor classes — anonymous, customer, staff, admin:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.multipart;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.patch;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.UUID;
import java.util.stream.Stream;
import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class PermissionsTableTest {

    @Autowired
    MockMvc mockMvc;

    @Autowired
    AccessTokens tokens;

    @Autowired
    UsersRepository users;

    @Autowired
    OrdersService ordersService;

    @Autowired
    MenuRepository menuRepository;

    record Case(String actor, String method, String path, int expected) {
    }

    private record Actor(AuthUser user, String token) {
    }

    private Actor actor(Role role) {
        User user = users.create(
                role.wire() + "-" + UUID.randomUUID() + "@test.example", role.name(), "x");
        users.updateRole(user.id(), role);
        AuthUser authUser = new AuthUser(user.id(), role);
        return new Actor(authUser, tokens.sign(authUser));
    }

    @TestFactory
    Stream<DynamicTest> permissionsTable() {
        return cases().map(c -> DynamicTest.dynamicTest(
                c.actor() + " " + c.method() + " " + c.path() + " -> " + c.expected(),
                () -> runCase(c)));
    }

    private static Stream<Case> cases() {
        return Stream.of(
                new Case("anonymous", "GET", "/v2/menu", 200),
                new Case("anonymous", "POST", "/orders", 401),
                new Case("anonymous", "POST", "/v2/menu", 401),
                new Case("anonymous", "GET", "/orders/summary", 401),
                new Case("customer", "POST", "/v2/menu", 403),
                new Case("customer", "DELETE", "/v2/menu/1", 403),
                new Case("customer", "POST", "/v2/menu/1/photo", 403),
                new Case("customer", "PATCH", "/orders/{order}/status", 403),
                new Case("customer", "GET", "/orders/summary", 403),
                new Case("customer", "PATCH", "/admin/users/{target}/role", 403),
                new Case("customer", "GET", "/orders/{own}", 200),
                new Case("customer", "GET", "/orders/{other}", 404),
                new Case("customer", "POST", "/orders", 201),
                new Case("staff", "POST", "/v2/menu", 201),
                new Case("staff", "PATCH", "/orders/{order}/status", 200),
                new Case("staff", "GET", "/orders/summary", 200),
                new Case("staff", "PATCH", "/admin/users/{target}/role", 403),
                new Case("staff", "GET", "/orders/{other}", 200),
                new Case("admin", "PATCH", "/admin/users/{target}/role", 200),
                new Case("admin", "POST", "/v2/menu", 201));
    }

    /** The shared context (and its seeded pot) outlives one case: top dish 1 back up first. */
    private void topUpDishOne() {
        menuRepository.findById(1).ifPresent(dish -> menuRepository.replace(
                new Dish(1, dish.name(), dish.priceNaira(), true, 500, dish.photo())));
    }

    private void runCase(Case c) throws Exception {
        topUpDishOne();
        Actor ada = actor(Role.CUSTOMER);
        Actor bayo = actor(Role.CUSTOMER);
        Order own = ordersService.place(ada.user(), new PlaceOrder(1, 1), "seed-" + UUID.randomUUID());
        Order other = ordersService.place(bayo.user(), new PlaceOrder(1, 1), "seed-" + UUID.randomUUID());

        String path = c.path()
                .replace("{own}", String.valueOf(own.id()))
                .replace("{other}", String.valueOf(other.id()))
                .replace("{order}", String.valueOf(other.id()))
                .replace("{target}", String.valueOf(bayo.user().id()));

        String token = switch (c.actor()) {
            case "customer" -> ada.token();
            case "staff" -> actor(Role.STAFF).token();
            case "admin" -> actor(Role.ADMIN).token();
            default -> null;   // anonymous sends no header at all
        };

        var performed = mockMvc.perform(request(c, path, token));
        assertEquals(c.expected(), performed.andReturn().getResponse().getStatus(),
                c.actor() + " " + c.method() + " " + path);
    }

    private MockHttpServletRequestBuilder request(Case c, String path, String token) {
        MockHttpServletRequestBuilder request = switch (c.method()) {
            case "GET" -> get(path);
            case "POST" -> post(path);
            case "PATCH" -> patch(path);
            case "DELETE" -> delete(path);
            default -> throw new IllegalArgumentException(c.method());
        };
        if (token != null) {
            request.header("Authorization", "Bearer " + token);
        }
        if (path.endsWith("/photo")) {
            MockMultipartFile photo = new MockMultipartFile("photo", "dish.jpg",
                    "image/jpeg", new byte[]{(byte) 0xFF, (byte) 0xD8, (byte) 0xFF, 0});
            var upload = multipart(path);
            if (token != null) {
                upload.header("Authorization", "Bearer " + token);
            }
            return upload.file(photo);
        }
        request.contentType(MediaType.APPLICATION_JSON)
                .content(validBodyFor(path, c.method()));
        if (path.equals("/orders") && c.method().equals("POST")) {
            request.header("Idempotency-Key", UUID.randomUUID().toString());
        }
        return request;
    }

    /** A body that passes the door, so the test checks permission, not validation. */
    private static String validBodyFor(String path, String method) {
        if (path.endsWith("/role")) {
            return "{\"role\":\"staff\"}";
        }
        if (path.endsWith("/status")) {
            return "{\"status\":\"ready\"}";
        }
        if (method.equals("POST") && (path.equals("/v2/menu") || path.equals("/menu"))) {
            return "{\"name\":\"Test dish\",\"price\":{\"amount\":150000,\"currency\":\"NGN\"},"
                    + "\"portionsLeft\":3}";
        }
        if (path.equals("/orders")) {
            return "{\"dishId\":1,\"quantity\":1}";
        }
        return "{}";
    }
}
```

Each row becomes its own named test — `customer POST /v2/menu/1/photo -> 403` — with a failure message that quotes the row. The table *is* the policy from Authorization 1 plus the ownership rule from Authorization 2, checked against the running app: the switch is unit-tested in Testing 1, but only this table proves the gate, the filters, the services and the presenters agree, route by route. The counts are the derivation (asserted in the batch diagram script): 20 rows = anonymous 4 + customer 9 + staff 5 + admin 2, over an inventory of 39 = 13 public + 5 login + 21 permission. Add a route, add a row — and the audit test from Authentication 3 still refuses an *unclassified* handler before this table even runs. (Two rows deserve a glance: the staff `PATCH .../role` case feeds a valid body at a real user's id, so its 403 is the policy's, not a 404's; and the customer photo case sends real JPEG-magic bytes as multipart — the refusal must come from the gate, before any byte is sniffed. If a future change reorders the gate after argument resolution, this row reddens first.)

## Step 2: contract tests grown from API Docs 2
<!-- bite: 0a7bf16e-1094-4242-ab2a-e5b86e57f5f8 -->

API Docs 2's `OpenApiContractTest` pinned 30 operations and the v1/v2 property sets against the served document, fetched through MockMvc. The grown version keeps that class and its helpers, and changes exactly the assertions the route table earned: the count is **39** (30 + 5 auth + 1 admin + 3 photo, each step derived in its own lesson), the photo paths exist on all three mounts, both dish schemas carry `photo`, and — new since Authentication 3 renamed the guards — the document's security schemes are exactly `{bearerAuth}`: the `staffKey` stand-in was deleted with its interceptor in Authorization 1, and a scheme the code no longer enforces must not survive in the document:

```java
    @Test
    void documentMatchesTheRouteTable() throws Exception {
        MvcResult result = mockMvc.perform(get("/v3/api-docs"))
                .andExpect(status().isOk())
                .andReturn();
        JsonNode document = objectMapper.readTree(result.getResponse().getContentAsString());

        assertEquals(39, countOperations(document));   // 30 + 5 auth + 1 admin + 3 photo

        Set<String> schemes = new HashSet<>();
        document.path("components").path("securitySchemes").fieldNames()
                .forEachRemaining(schemes::add);
        assertEquals(Set.of("bearerAuth"), schemes);

        JsonNode bearer = document.path("components").path("securitySchemes").path("bearerAuth");
        assertEquals("http", bearer.path("type").asText());
        assertEquals("bearer", bearer.path("scheme").asText());
        assertEquals("JWT", bearer.path("bearerFormat").asText());

        for (String mount : List.of("/menu", "/v1/menu", "/v2/menu")) {
            assertFalse(document.path("paths").path(mount + "/{dishId}/photo")
                    .path("post").isMissingNode(), mount);
        }

        Set<String> v1 = properties(document, "DishV1View");
        Set<String> v2 = properties(document, "DishV2View");
        assertTrue(v1.contains("photo") && v2.contains("photo"), v2.toString());
        assertTrue(v1.contains("priceNaira") && !v1.contains("price"), v1.toString());
        assertTrue(v2.contains("price") && !v2.contains("priceNaira"), v2.toString());
    }
```

That is the lock the docs arc promised, now covering guards as well as shapes: delete a `@SecurityRequirement`, resurrect a dead scheme, add a route without updating the derivation — and exactly one of these assertions reddens. (Whether springdoc honours the bearer scheme attributes exactly as printed — the standing risk from API Docs 2 and Authentication 3 — is on this batch's live-check list; the test's *job* is unchanged either way: the document describes this API, at the pinned count, with the schemes the code enforces.)

## Step 3: integration tests on a real database — Testcontainers, decided out loud
<!-- bite: ca53c9d1-4654-4682-accc-7ffd0b587a1e -->

Some bugs only exist in SQL: a typo in a column name, a missing constraint, a race. For those, nothing replaces a real PostgreSQL. The subject's path is **Testcontainers**: the test class starts its own `postgres:17` container (the same pin every lesson prints), Boot wires the datasource into it, and Flyway migrates `V001`–`V010` against it before the first test runs. Decided aloud against the alternative the sibling subjects used (a hand-made `mama_put_test` database on your dev server, emptied by `TRUNCATE` between tests):

1. **Lifecycle is owned by the suite.** No "is Docker up, which database, whose data" drift between machines; the container is created, migrated and thrown away per class, on every machine identically.
2. **The pin is the test's**, not folklore: `postgres:17` in the test is the image production will run — a version-skew surprise (the scratch `postgres:16-alpine` this batch's SQL was checked against, labelled scratch) cannot hide in tests.
3. **The costs are stated**: a Docker daemon must exist, the image is pulled once (slow first run), and container tests are the slowest in the suite — which is why they wear the `*IT` suffix and run under `./mvnw verify`, not in the fast `./mvnw test`.

The dependencies (test scope; Boot's parent manages Testcontainers' versions — a first-resolution check on the live list):

```xml
<dependency>
    <groupId>org.testcontainers</groupId>
    <artifactId>junit-jupiter</artifactId>
    <scope>test</scope>
</dependency>
<dependency>
    <groupId>org.testcontainers</groupId>
    <artifactId>postgresql</artifactId>
    <scope>test</scope>
</dependency>
```

The test that matters most is the serializable race from [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]], grown up: same two-connection interleaving (deterministic — the test itself chooses the statement order), now seeded explicitly, migrated by Flyway, and run where every commit is real:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import javax.sql.DataSource;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

@Testcontainers
@SpringBootTest
@ActiveProfiles("postgres")
@Transactional(propagation = Propagation.NOT_SUPPORTED)
class KitchenLimitRaceIT {

    @Container
    static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:17");

    /** Feeds the container's coordinates to Boot before the context (and Flyway) starts. */
    @DynamicPropertySource
    static void datasourceProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @Autowired
    DataSource dataSource;

    @Autowired
    JdbcTemplate jdbc;

    private static final String SUM =
            "SELECT coalesce(sum(quantity), 0) FROM orders WHERE status = 'pending'";

    @BeforeEach
    void seed28PlatesPending() {
        jdbc.update("DELETE FROM orders");
        jdbc.update("DELETE FROM dishes");
        jdbc.update("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Jollof rice', 1500, 10)");
        jdbc.update("INSERT INTO orders (dish_id, quantity, total_naira, status) "
                + "VALUES (1, 28, 42000, 'pending')");
    }

    @Test
    void serializableRefusesTheSecondOrderThatBreaksTheLimit() throws Exception {
        try (Connection ada = dataSource.getConnection();
             Connection bayo = dataSource.getConnection()) {
            ada.setAutoCommit(false);
            bayo.setAutoCommit(false);
            ada.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
            bayo.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
            try (var s1 = ada.createStatement(); var s2 = bayo.createStatement()) {
                assertEquals(28, sumOn(s1));
                assertEquals(28, sumOn(s2));                 // both have now read the load
                s1.executeUpdate("INSERT INTO orders (dish_id, quantity, total_naira) "
                        + "VALUES (1, 2, 3000)");
                ada.commit();
                // Bayo's insert or his commit is refused: Postgres may notice at either one.
                SQLException refused = assertThrows(SQLException.class, () -> {
                    s2.executeUpdate("INSERT INTO orders (dish_id, quantity, total_naira) "
                            + "VALUES (2, 2, 2400)");
                    bayo.commit();
                });
                assertEquals("40001", refused.getSQLState());
            }
            bayo.rollback();
        }
    }

    private int sumOn(Statement statement) throws Exception {
        var rs = statement.executeQuery(SUM);
        rs.next();
        return rs.getInt(1);
    }
}
```

(Bayo's insert targets dish 2 in the lesson-017 original; here both racers order dish 1 — the limit being raced is the kitchen's 30 pending plates, not the dish — and the seed above creates exactly that one dish. `@ActiveProfiles("postgres")` is what makes the PostgreSQL repositories, not their in-memory twins, the candidates in this context.)

Now the trap this class is shaped around, because it is the easiest way to write a race test that tests nothing:

**A test-managed transaction hides commits.** The usual Spring test habit — annotate the class `@Transactional` so every test rolls back at the end — binds one connection to the test thread's transaction. Inside such a test, `dataSource.getConnection()` hands back *that same transaction-bound connection* for both `ada` and `bayo`: there are not two transactions, there is one connection pretending, `commit()` is a no-op participation, and the interleaving above cannot race anything. The test would pass or fail for reasons that have nothing to do with serializable isolation. Hence `@Transactional(propagation = Propagation.NOT_SUPPORTED)` on this class: it suspends any test transaction, so both connections are real pool connections with real commits — and cleanup becomes the test's own job (the `@BeforeEach` deletes, above, which commit because there is no surrounding transaction to roll them back). Ordinary repository tests, where one transaction seeing its own writes is exactly the point, may still use plain `@Transactional` rollback; the rule is to know which kind of test you are writing before choosing.

This is the first real-database test in the project, and it is **written, not run**: no container was started, no image pulled, and no Testcontainers behaviour observed while writing (the batch's SQL was checked on a labelled scratch `postgres:16-alpine`; these tests pin `postgres:17` and their first real run heads this batch's live-check entry — Docker available, image pulled once there, `@DynamicPropertySource` spelling and Flyway-on-container verified before the green tick is believed).

## Seeing the test database
<!-- bite: 76b655f2-e13d-4677-91d7-303228a79a4f -->

How the integration tests keep their own database, and the one transaction setting that would quietly ruin the race test.

![Integration tests on a throwaway container: Testcontainers starts postgres 17 for the test class and wires its datasource, Flyway runs versions 1 to 9 against it, ordinary tests roll back, but the race test opts out of the test-managed transaction so two real connections really commit and the serializable refusal for the 32nd plate can be observed.](../../../images/sb6-test-db.svg)

## Step 4: what makes tests trustworthy
<!-- bite: 56cfab0d-8d27-441a-af15-bad106dfd7d0 -->

1. **Independent.** Every test builds its own state. Run them in any order, or one alone, and they pass the same.
2. **Deterministic.** No real clocks where a fake one fits (Testing 1's bucket), no randomness you can't control, and races interleaved by hand rather than won by luck. For "refresh tokens expire after 30 days", don't wait: insert the row already expired and assert the refusal, or drive time through the injected seam.
3. **Testing behaviour, not wiring.** "Placing 21 plates is refused" survives a refactor. "The service called `findById` exactly once" breaks every time you tidy the code, while the behaviour stays the same.
4. **One reason to fail.** A test that checks ten things tells you less when it fails than ten small tests — which is why the permissions table generates twenty named ones.
5. **A test for every bug.** When something breaks in production, first write the test that fails *because* of the bug, then fix it. That bug can never come back silently.

How much is enough? Don't chase a coverage number. JaCoCo (the coverage plugin, named not adopted) can list lines that never ran; look at the list and ask "is any of this a rule or a security check?". An untested error branch in the auth service matters far more than an untested log line.

## The Java in this lesson
<!-- bite: 8a979cbc-d462-4238-bdc5-f8433800aec5 -->

1. **`@TestFactory` + `DynamicTest.dynamicTest(name, executable)`**: JUnit's generated-test lever — one stream of cases becomes twenty separately-named tests, each failing under its own row's name.
2. **`switch (c.method())` over builder factories**: `get`/`post`/`patch`/`delete` returning the same builder type is what lets a data-driven row build its request without reflection.
3. **`multipart(path).file(photo)` with `MockMultipartFile`**: MockMvc's multipart sender. The customer case must be refused by the gate before sniffing — the bytes carry real JPEG magic deliberately, so a 403 can only mean the gate spoke first.
4. **`@Container static final PostgreSQLContainer<?>`**: Testcontainers' JUnit 5 lifecycle — started before the class, stopped after, one container per class. The `postgres:17` tag is the image every lesson in this subject pins.
5. **`@DynamicPropertySource` feeding `spring.datasource.*`**: The container's random port and credentials exist only at runtime, so they are published as properties (method references to the started container) before the context — and therefore Flyway — starts.
6. **`@Transactional(propagation = NOT_SUPPORTED)`**: Suspends the test-managed transaction so `getConnection()` returns real, independent connections — the difference between racing two transactions and racing one connection against itself.

## Your project so far
<!-- bite: f13773e6-b23d-41a5-8d71-f12b36f24c41 -->

```text
mama-put/
├── pom.xml                                  ← + testcontainers (junit-jupiter, postgresql), test scope
└── src/test/java/com/mamaput/mamaput/
    ├── auth/
    │   ├── PolicyTest.java                ← (Testing 1)
    │   └── PermissionsTableTest.java      ← NEW: @TestFactory over the 20-row actor × route table
    ├── OpenApiContractTest.java           ← grown: pin 39, bearerAuth-only schemes, photo ×3
    └── orders/
        └── KitchenLimitRaceIT.java        ← NEW (*IT, verify phase): Testcontainers race, tx opted out
```

Only the new and changed files are shown. `./mvnw test` runs the fast suite (unit, HTTP, permissions, contract, audit); `./mvnw verify` adds the container tests.

## Common pitfalls
<!-- bite: 466f722e-71ed-4139-a43e-a7e880031b62 -->

1. **A `@Transactional` race test.** The test-managed transaction hands both "connections" the same bound connection and neutered commits — the race silently never happens. Opt out with `NOT_SUPPORTED`, and clean up by hand.
2. **Integration tests against your development database.** There is no `_test` database to empty by mistake here — the container *is* the throwaway — but only because the wiring under test really points at the container. Assert the datasource before trusting a green run.
3. **Ignoring a flaky test.** Find out why it's flaky. It's often a real race in your code; a hand-interleaved test (017's shape) turns luck into a written order of statements.
4. **No test for a bug you fixed.** Then it comes back. The regression test is written first, against the bug, then the fix.
5. **A permissions row whose body fails the door.** A 400 where you asserted 403 teaches nothing. Every row sends a body that *passes* validation, so the status can only be the policy's answer.
6. **Pinning the contract count without deriving it.** 39 is a sum (30 + 5 + 1 + 3), each term earned by a lesson. A borrowed or stale number reddens for the wrong reason — or worse, stops reddening.

## Check your understanding
<!-- bite: 476142e9-00f2-4183-a8a0-6806b42caa7d -->

Try each one before you open the answer.

1. <!-- q: mcq id="cead3afe" -->
   `placeTakingPortions` was rewritten as "read, check, update". Which kind of test catches it?

   - [x] The integration race test on a real database
   - [ ] A unit test with in-memory repositories
   - [ ] An HTTP test
   - [ ] The permissions table

   <details><summary>Answer</summary>

   The race only shows with real concurrent transactions committing for real, so only the integration race test (two connections, serializable) fails.

   </details>

2. <!-- q: mcq id="4f8a5a87" -->
   A presenter starts sending `passwordHash`. Which kind of test catches it?

   - [x] A contract test whose property set is asserted exactly
   - [ ] A unit test
   - [ ] The permissions table
   - [ ] None; extra fields are harmless

   <details><summary>Answer</summary>

   The contract test pins the schema property sets (and the operation count and schemes); an unlisted field reddens it. Extra fields are how internals leak.

   </details>

3. <!-- q: open id="723ab9a3" -->
   Why must the race test opt out of the test-managed transaction, and what goes wrong if it doesn't?

   <details><summary>Answer</summary>

   Under `@Transactional`, both `getConnection()` calls return the one transaction-bound connection for the test thread, and `commit()` participates instead of committing — so there is never a second transaction to refuse, and the test proves nothing. `NOT_SUPPORTED` suspends it, giving two real connections and real commits; cleanup is then the test's own deletes.

   </details>

4. <!-- q: exact id="3604f3f4" answer="20" -->
   The permissions table crosses anonymous (4 rows), customer (9), staff (5) and admin (2). How many generated tests does it produce?

   <details><summary>Answer</summary>

   4 + 9 + 5 + 2 = 20 named tests, one per row.

   </details>

5. <!-- q: open id="cc816e4b" -->
   Why do the customer photo row's bytes carry real JPEG magic if the expected answer is a 403?

   <details><summary>Answer</summary>

   So the refusal can only be the gate's: if bytes were read first and sniffed, valid magic would pass that check and fail later for a different reason. Valid bytes plus a 403 proves permission was asked before a single byte mattered — exactly the Security 2 ordering claim.

   </details>

6. <!-- q: exact id="64563ce6" answer="39" -->
   API Docs 2 pinned 30 operations. Auth added 5, Authorization 2 added 1, Security 2 added 3 photo operations, and idempotency and testing added none. What does the contract test assert now?

   <details><summary>Answer</summary>

   39 = 30 + 5 + 1 + 3. Derived mount by mount, moved in the open each time — and the scheme set is pinned beside it at exactly `{bearerAuth}`.

   </details>

## Practice
<!-- bite: adddc1cb-3d57-4dfc-9fa6-1586e26f8802 -->

1. Add rows to the permissions table for every route not yet covered by a row, including the menu reads on the legacy mount and a staff photo upload (201, with a temp folder property pointed at a test directory).
2. Write an integration test for refresh-token reuse against the container database: use a refresh token twice, in parallel threads on two connections, and check that exactly one succeeds and that afterwards *no* refresh token for that user works.

**Done when** `./mvnw test` passes in seconds with no database running, `./mvnw verify` passes the container race against `postgres:17`, and every `curl` check from Input Validation 1 to Idempotency 2 has a test that would catch it breaking.

## Before moving on
<!-- bite: 41720ebe-a214-42cd-84af-8d1c9444d74d -->

Mama Put API is now tested at every level: the rules, every route through the real chain, the permissions table, the documented shapes and guards, and the races on a real database.

Which means we can finally build the scary things with confidence. And the scariest is money. So far, "placing an order" just writes a row. Mama wants to be *paid*. That means talking to Paystack: sending customers to pay, and then believing Paystack, and only Paystack, when it calls *us* back to say "Ada paid ₦3,000". That's payments and webhooks.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/038-payments-and-webhooks-1|Payments and Webhooks 1: Starting a Checkout]]. Why paying spans requests, the payments table, a Paystack client, and starting a checkout.

## Related
<!-- bite: 195d7f50-c5dc-4fbb-9693-f03838902f24 -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/036-testing-1|Previous: Testing 1]]
- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]] — the idea in any framework
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]] — the tests that ask "how many customers before it falls over?"

## About this lesson
<!-- bite: f14c8234-61f7-4b3c-b1b7-0e3209dc8460 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/035-testing-2|Testing 2: Permissions, Contracts and a Real Database]]. Written from that lesson in Spring idiom (a `@TestFactory`-generated permissions table over the Authentication 3 inventory and Authorization policy — 20 rows across four actor classes, asserted in the batch diagram script — the API Docs 2 contract test grown to pin 39 plus the bearerAuth-only scheme set, Testcontainers named and chosen aloud over a hand-made test database as this subject's real-database path, and lesson 017's two-connection serializable race rewritten as a real `*IT` test with the test-managed-transaction trap (`NOT_SUPPORTED`) taught as its centre), against the post-Testing-1 state, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 (JUnit factory/testcontainers APIs stubbed by hand), and the matrix counts (39 = 13 + 5 + 21; 20 = 4 + 9 + 5 + 2), the pin derivation and the 28 + 2 + 2 race arithmetic were modelled in the batch diagram script (`scripts/diagrams/spring_batch6.py`, asserted before drawing) — but no Maven resolution, no Testcontainers lifecycle, no container start, no image pull, no Flyway migration against a container, no race execution and no HTTP answer was observed, there being no Spring jars locally and no network installs and no docker pull made by instruction; the Testcontainers coordinates and version management, the `@DynamicPropertySource` spelling, slice-versus-full-context behaviour inherited from entry 152, and springdoc's scheme rendering head this batch's live-check list. Lessons pin `postgres:17`; scratch SQL in this batch ran on a labelled `postgres:16-alpine`. The subject's earlier honesty stands until that first live run: Java was compiled against stubs and SQL against a scratch container, and these integration tests are written-not-run like the lessons before them.
- **Level:** Intermediate → Advanced. Lesson 37, part 2 of 2 on testing, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers table-driven permission tests over every actor class and route, contract tests grown to the 39 pin and the bearer scheme, integration tests on a Testcontainers `postgres:17` with Flyway, the two-connection race with the test-transaction trap, and what makes tests independent, deterministic and worth keeping. Lesson 37 complete: the who-can-do-what part ends here; the next part builds payments.
