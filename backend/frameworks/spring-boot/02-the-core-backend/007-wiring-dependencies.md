---
id: 2e241caf-30a0-4d0c-8228-281f914de937
---

# Wiring Dependencies

**Wiring dependencies means deciding where each part of your app gets the things it needs, and who puts them together.**

## Before you start
<!-- bite: 3fd255d4-d14e-4ac2-9fd6-4c00db1c7873 -->

You should have the feature packages from [[backend/frameworks/spring-boot/02-the-core-backend/006-structuring-a-spring-boot-app|Structuring a Spring Boot App]]: `@RestController`, `@Service` and `@Repository` beans in `menu/` and `orders/`, services taking interfaces in their constructors, and `shared/` holding the filter, interceptor and advice.

After this lesson you will be able to:

1. Explain who calls your constructors in a running app, and in what order the pieces are built.
2. Choose between a stereotype bean and an explicit `@Bean` method, and say when each is right.
3. Write a first unit test that builds the service by hand with a fake repository, no server and no container.

## What wiring dependencies is
<!-- bite: 4746865b-b9cf-477a-96bf-7b700caaaaa5 -->

In Structuring a Spring Boot App the constructors declared what each class needs, and Spring quietly built the whole graph at startup. So who does that building, and how do you build the same pieces by hand in a test, with a fake? The orders service needs the menu service and the orders repository. Somebody has to call `new OrdersService(ordersRepository, menuService)` with real objects. In Express that somebody is a `buildDeps()` function you write yourself. In Flask it is the factory function that creates the app. In Boot it is a system that already exists: the **container** Spring builds from your classes at startup. This lesson makes that sentence precise, because it is also what makes a test with a fake possible.

## Where we stopped
<!-- bite: 221ee6d2-9879-4b53-bd43-c79e7c3de2ef -->

Open any constructor from Structuring a Spring Boot App. `OrdersService` declares `OrdersRepository` and `MenuService`. `MenuService` declares `MenuRepository`. Nobody calls these constructors in code you wrote. Yet the app runs, and every request finds its pieces ready. Three questions hide inside that "yet":

1. Who creates each bean, and who decides which repository implementation fills the `MenuRepository` slot?
2. When there are two implementations one day (in-memory today, PostgreSQL in Data with PostgreSQL 2), how does the slot get filled without ambiguity?
3. How does a test give the orders service a *fake* menu, when it never constructs anything?

## Think of it like this
<!-- bite: e39bb58f-a051-46db-8ccd-ce146d16d5e0 -->

Mama used to walk to the market herself and buy whatever rice she found. Now she hires a manager who does the morning buying for the whole kitchen: the cook receives rice, the waiter receives plates, nobody goes to market. Want a different rice? You tell the manager once, and every cook gets it.

Boot's container is that manager. It reads your class declarations (the constructors), buys accordingly, and hands each class its ingredients before the first request arrives.

**Where the picture stops working.** A manager chooses sensibly within the rules you set. The container chooses nothing: it fills each constructor slot with the one bean of the declared type, and if two candidates exist it refuses to guess and startup fails. Discretion remains yours — in which classes you write, and in which beans you register.

## Terms used in wiring
<!-- bite: f2e1af7e-85e9-40ba-93aa-8659a5b91ec5 -->

1. **Dependency**: This is something a piece of code needs in order to work. The orders service's dependencies are the menu service and the orders repository. The constructor signature is the list.
2. **Bean**: This is an object the container creates, wires and keeps for the life of the app. Your `@Service` and `@Repository` classes become beans when the scan finds them.
3. **Application context**: This is also called the **container**. It is the running graph of beans Spring builds at startup. When people say "Boot built the app", they mean this graph exists before Tomcat answers anything.
4. **Constructor injection**: This is dependency injection (DI) through a constructor: the parameters are the dependencies, filled by the container in a running app, or by your hand in a test. Structuring already chose this shape over field injection and setters.
5. **Composition root**: This is the one place where the whole graph is decided. In Express it is a function. In Boot it is not a function at all — it is your set of class declarations plus the scan, and the next section argues about the one case where you write it by hand.
6. **Fake**: This is a simple stand-in for a real dependency, used in tests. A fake menu repository returns one hard-coded finished dish and nothing else.
7. **Mock**: This is a fake a library builds for you from a class or interface. Mockito, in the test starter below, generates one whose methods return empty answers until you stub them.
8. **Profile**: This is a named switch that decides which beans exist in a run. The default run uses the in-memory repositories; a run with the `postgres` profile will use the database ones instead. Data with PostgreSQL makes that switch.

[[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection and Wiring]] explains the idea in any language. Here is the Boot way, said out loud.

## The container is the composition root, said out loud
<!-- bite: bf995a11-13d5-4608-9959-0c503eec2f6d -->

Three honest mechanisms can put objects into your constructors, and this subject picks the first as the default:

1. **Stereotype scanning (this subject's default).** Annotate the class `@Service`, `@Repository` or `@RestController`, and the scan from `MamaPutApplication` registers it. The container then satisfies every constructor by type: one candidate bean per parameter type, built bottom-up (repositories before services before controllers). Structuring a Spring Boot App already runs this way, so nothing to change.
2. **Explicit `@Bean` methods.** A `@Configuration` class can declare how to build a bean by hand: `@Bean MenuRepository menuRepository() { return new InMemoryMenuRepository(); }`. You write the construction, so the wiring diagram is one readable file. This is the right tool when the container cannot deduce the arguments: a bean needing a plain value such as a seed list or a file path, a third-party class you cannot annotate, or a method that must choose between implementations by some condition. It is the wrong default here because it duplicates what the scan already does and hides the graph in method bodies.
3. **Building by hand everywhere.** Factories and a `buildDeps()` function, the Express shape. Perfectly respectable where no container exists. In Boot it fights the framework: manually built controllers are invisible to MVC, manually built services miss the proxies later lessons add, and you would rebuild at every startup what the scan builds for free.

The decision that matters most is the day-two problem from Where we stopped: **two implementations, one slot**. Constructor injection by type works because exactly one candidate exists. Add a second scanned `MenuRepository` and startup fails rather than guessing. The deliberate choices are a profile (only one candidate exists per run) or naming one `@Primary`. This subject chooses **profiles**, previewed now and used in Data with PostgreSQL 2: each implementation carries its own profile, the in-memory one is the default, and exactly one candidate exists in any run. The reasoning is that the choice is about the deployment (does this run have a database?), not about preference between equals.

One honesty note before the test. There is no compile-time gate for wiring in any of these mechanisms: `javac` checks that the classes and constructor types exist, and the container checks at startup that a bean exists for each slot, failing loudly and by name when one is missing. That loud failure is stronger than Flask's equivalent, where a forgotten registration fails silently until a test audits it. But neither check proves behaviour — that the finished dish is actually refused is a test's job, which is the rest of this lesson.

## Seeing the wiring
<!-- bite: e72d6ac4-b660-44c8-9d45-10589b630c04 -->

The graph the container builds, and the by-hand graph a test builds instead.

![The container scans from the application class and calls each constructor with the one candidate bean of the declared type, so each controller receives its service and each service its repository, while a hand-built test constructs the orders service itself with a fake and no container at all.](../../../images/sb2-wiring.svg)

## Step 1: add the test starter
<!-- bite: 658f6874-a742-4ab0-b6bb-5ed7e08b2746 -->

Tests need their own libraries: something to run the tests, something to check the answers, and something to make stand-ins. Boot packs them in a starter too, and Initializr already added it when you made the project. Open `pom.xml` and find it (add it if it isn't there):

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-webmvc-test</artifactId>
    <scope>test</scope>
</dependency>
```

The `scope` says these libraries exist only while compiling and running tests. The parent manages every version, as it does for the web starter, so the block names no version. What arrives: JUnit 5 (the test runner and assertions), Mockito (the mock maker), AssertJ (fluent assertions), and Spring's test support including MockMvc for HTTP-level tests. You will not use most of it today.

## Step 2: a first test with a fake repository
<!-- bite: 352fc267-fa63-4fc7-8d9e-d959b769b726 -->

Here is the payoff question from Where we stopped, answered with plain construction. The orders service takes a `MenuService`, which takes a `MenuRepository` interface — so the fake sits at the storage seam, and the real menu service sits on top of it. Structuring's layers make this the natural place: the fake only has to answer `findById` honestly.

Create `src/test/java/com/mamaput/mamaput/orders/OrdersServiceTest.java`:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.menu.MenuService;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class OrdersServiceTest {

    // A fake menu store: dish 9 exists, but it is finished.
    static class FakeMenuRepository implements MenuRepository {

        @Override
        public List<Dish> list() {
            return List.of();
        }

        @Override
        public Optional<Dish> findById(long dishId) {
            return dishId == 9
                    ? Optional.of(new Dish(9, "Ofada", 2000, false))
                    : Optional.empty();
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
    }

    private final OrdersService orders = new OrdersService(
            new InMemoryOrdersRepository(), new MenuService(new FakeMenuRepository()));

    @Test
    void cannotOrderAFinishedDish() {
        assertThrows(DishUnavailableException.class,
                () -> orders.place(new PlaceOrder(9, 1)));
    }

    @Test
    void cannotOrderTwentyOnePlates() {
        assertThrows(BadQuantityException.class,
                () -> orders.place(new PlaceOrder(9, 21)));
    }
}
```

Run it:

```bash
./mvnw test -Dtest=OrdersServiceTest
```

No server starts, no port opens, no container exists. The test constructs the same three objects the container would, with the fake swapped in at the repository seam, and checks the two refusals Structuring put in the service. The methods the fake never serves throw `UnsupportedOperationException`, loudly, in case a future change calls one by accident.

Notice what the fake replaces and what it does not. The menu *rules* under test are the real `MenuService`'s (find it or throw), because the fake answers at storage level. If the rule being tested lived in the menu service itself, the fake would move one layer up. Choosing the seam is choosing what the test is about.

## Step 3: the other lever, a context-slice test
<!-- bite: 8ad6376d-d3c7-4f8a-8b76-b0abf971e776 -->

Later lessons test controllers over HTTP, and Boot offers a narrower tool for that: a **slice test**, which loads only the web layer (controllers, advice, filters) and replaces the services with mocks. `@WebMvcTest` names the slice; `@MockitoBean` supplies the mock (the stand-in) the controller's constructor asks for. Older tutorials call it `@MockBean`, which Boot 4 no longer has:

```java
package com.mamaput.mamaput.menu;

import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(MenuController.class)
class MenuControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private MenuService menuService;

    @Test
    void listsTheMenu() throws Exception {
        when(menuService.list(null)).thenReturn(
                List.of(new Dish(1, "Jollof rice", 1500, true)));
        mockMvc.perform(get("/menu"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$[0].name").value("Jollof rice"));
    }
}
```

Say the honesty out loud, because this is the Flask and FastAPI audit-test caveat in Java shape. A slice test proves the controller against a *stubbed* service: the mock returns `null` for anything unstubbed, and `null` flowing into a response fails in confusing ways far from the cause. It proves nothing about the real service behind the mock, and nothing about the full graph — for that you need the app to start, which the container checks loudly. The slice earns its keep for HTTP-contract questions (statuses, JSON field names) without paying for the whole context. The hand-built unit test above remains the tool for business rules, because there the graph is three `new` expressions you can read.

## The Java in this lesson
<!-- bite: b2d84404-4d02-48ba-a4f7-d85bacbe56aa -->

1. **A nested static fake class**: `static class FakeMenuRepository` inside the test class needs no instance of the outer test to exist. `@Override` on each method makes the compiler check the fake really satisfies the interface — add a method to `MenuRepository` tomorrow and this fake stops compiling until it grows that method. That is the compile gate's honest scope: shapes, not behaviour.
2. **`assertThrows(Type.class, executable)`**: JUnit's way to say "this call must throw this type". The lambda is the call under test; if nothing throws, or the wrong type throws, the test fails with both types named.
3. **`@WebMvcTest(MenuController.class)`**: The argument scopes the slice to one controller. Without it the slice loads every controller in the app.
4. **`@MockitoBean`**: Instructs the slice context to put a Mockito mock where the real bean would go. The controller's constructor cannot tell the difference — which is precisely the point, and precisely the caveat.
5. **`when(...).thenReturn(...)`**: Mockito's stubbing sentence, read as English: "when the service is called this way, return this". Unstubbed calls return empty answers (`null`, empty collections), a default that fails quietly enough to teach reading mock setups carefully.

## Common pitfalls
<!-- bite: bd8d3a64-9a4c-4494-be1c-fe4dcfb5595e -->

1. **Two scanned candidates, no choice.** Add the PostgreSQL repository as a plain `@Repository` beside the in-memory one and startup fails ambiguous. The profile decision exists so this never happens by accident.
2. **A fake at the wrong seam.** Faking the menu service to test a menu rule tests your fake. Fake storage to test ordering rules; fake the service to test the controller. The seam decides what the test proves.
3. **Testing through the container what a constructor can prove.** A `@SpringBootTest` that loads the whole context to check `place()` is slower and tells you less: was it the rule, or the wiring? Hand-build first; use slices for HTTP contracts; reserve full-context tests for integration.
4. **Expecting the mock to be the service.** A slice test green against a mock says the controller renders what the mock returns. It says nothing about dishes, prices or rules. Never let it stand in for the unit test.
5. **Reaching for `@Bean` to hide a missing stereotype.** If a bean should exist in every run, annotate the class. `@Bean` methods are for construction the container cannot deduce; using them as a second registration system splits the wiring diagram in two places.

## Check your understanding
<!-- bite: 5b26a90a-560a-4dc1-9a7b-1c74b53e688e -->

Try each one before you open the answer.

1. <!-- q: mcq id="dd222107" -->
   In a running Boot app, who calls `new OrdersService(...)`?

   - [x] The container, satisfying the constructor from scanned beans
   - [ ] `MamaPutApplication.main`, written by hand
   - [ ] The first HTTP request, per request
   - [ ] Maven, at compile time

   <details><summary>Answer</summary>

   Boot builds the graph once at startup: scan, instantiate, inject constructors bottom-up. Requests afterwards reuse the same beans. Building by hand is the test's move, not the app's.

   </details>

2. <!-- q: mcq id="4d5d6c31" -->
   A second `MenuRepository` implementation is added as a scanned bean, with no profile and no other change. What happens?

   - [x] Startup fails: two candidates for one constructor slot, and the container will not guess
   - [ ] The first one scanned wins silently
   - [ ] Both are injected, alternating per request
   - [ ] The interface is ignored and the class must be used directly

   <details><summary>Answer</summary>

   Constructor injection by type needs exactly one candidate. The remedy chosen in this subject is a profile per implementation, so each run has one candidate; `@Primary` is the other deliberate lever.

   </details>

3. <!-- q: open id="a236e3b0" -->
   The fake in `OrdersServiceTest` implements `MenuRepository`, not `MenuService`. What does that choice make the test prove, and what would it prove instead at the other seam?

   <details><summary>Answer</summary>

   Faking storage means the real `MenuService` rules (find it or throw) run inside the test, so the test proves the ordering rules over honest menu behaviour. Faking the service would prove only that `OrdersService` reacts to whatever the fake menu says — the availability rule itself would be assumed, not tested.

   </details>

4. <!-- q: mcq id="a06cc83c" -->
   `@WebMvcTest(MenuController.class)` runs green with a `@MockitoBean` service. What has it actually proved?

   - [x] The controller answers the HTTP contract correctly for the answers the mock was stubbed to return
   - [ ] The real menu service returns correct dishes
   - [ ] The whole application context wires correctly
   - [ ] The database holds the right rows

   <details><summary>Answer</summary>

   The slice loads the web layer only and substitutes a mock, which returns empty answers unless stubbed. Green means the rendering contract held for the stubbed case — nothing about the real service beneath it.

   </details>

5. <!-- q: gap id="b1e37d8a" answers="profile" -->
   The deliberate mechanism that leaves exactly one `MenuRepository` candidate per run is a ___.

   <details><summary>Answer</summary>

   A profile. `@Profile("postgres")` on the database implementation and the negated default on the in-memory one keep the one-candidate rule true in every run.

   </details>

6. <!-- q: open id="2bca172d" -->
   When is an explicit `@Bean` method the right choice over a stereotype annotation?

   <details><summary>Answer</summary>

   When the container cannot deduce the construction: the bean needs a plain value (a path, a seed, a URL), it is a third-party class you cannot annotate, or a condition must choose the implementation. For beans built from other beans, the annotation is the honest default.

   </details>

7. <!-- q: mcq id="8e3f5e06" -->
   The hand-built test passes, but the app fails to start with a missing-bean error for `MenuService`. Which testing claim was never established?

   - [x] That the container can build the real graph — the test bypassed the container on purpose
   - [ ] That the finished dish is refused
   - [ ] That 21 plates are refused
   - [ ] That the fake returns a finished dish

   <details><summary>Answer</summary>

   Hand construction proves the rules with the objects you supplied. Whether the scan finds and wires the real beans is a startup property, checked by starting the app — the container names the missing bean loudly when it cannot.

   </details>

8. <!-- q: exact id="1b153555" answer="test" -->
   The starter added in Step 1 carries `<scope>___</scope>`, keeping its libraries out of the running app.

   <details><summary>Answer</summary>

   `test`: JUnit, Mockito and friends exist only while compiling and running tests.

   </details>

## Practice
<!-- bite: efb4d4bd-d5bf-42c3-a2b2-c99ecc00836e -->

1. Add a third test to `OrdersServiceTest`: ordering dish 9 with quantity 3 still refuses as finished (the fake's call count, if you add one, shows the quantity rule was checked first only in the 21-plate case — put the quantity check's position in your own words in a comment).
2. Add a test that placing a valid order through the real in-memory menu totals correctly: beans (dish 2) at quantity 3 totals 3600, using `new MenuService(new InMemoryMenuRepository())`.
3. Run the slice test from Step 3, then delete the `when(...)` stubbing line and predict the failure before running it.

**Done when** `./mvnw test` passes all tests you added, the unstubbed slice test fails in a way you can explain (an empty answer where a list was expected), and `grep -rn "new OrdersService" src/test` shows hand construction only in tests.

## Your project so far
<!-- bite: ab0c8e3f-5bf1-4080-a6e5-cea6d11a40f2 -->

```text
mama-put/
├── pom.xml                           ← spring-boot-starter-webmvc-test, there since the set-up lesson
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── menu/                     ← unchanged: container-built beans
    │   ├── orders/                   ← unchanged
    │   └── shared/                   ← unchanged
    └── test/java/com/mamaput/mamaput/
        ├── orders/
        │   └── OrdersServiceTest.java  ← NEW: hand-built, fake menu repository
        └── menu/
            └── MenuControllerTest.java ← NEW: @WebMvcTest slice with a mock service
```

No production class changed. What Step 2 and Step 3 added is proof of two different things: the rules, by hand; and the HTTP contract, by slice — each honest about the layer it cannot see.

## Before moving on
<!-- bite: 463c54e3-1887-4866-a420-bc58ed8848de -->

The graph is no longer magic: the container builds it from your declarations in a running app, you build it by hand in a test, and a profile will one day choose which repository fills the slot. The inside of the app is clean and provable.

Now remember the hole from [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Routing]]? We still trust whatever the client sends. A dish with no name and a price of zero goes straight to the service. Wiring cleaned the inside. Next, guard the door.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1: Describing Good Input]]. Describing good input with constraint annotations on the input records, stripping unknown fields, and one record giving one type.

## Related
<!-- bite: 6f8a3686-31f5-426b-86ab-45c694fe3fe0 -->

- [[backend/04-structuring-a-backend/07-dependency-injection-1/index|Dependency Injection and Wiring]] — the idea in every language
- [[backend/frameworks/spring-boot/02-the-core-backend/006-structuring-a-spring-boot-app|Previous: Structuring a Spring Boot App]]

## About this lesson
<!-- bite: 8a28e95d-71b5-4784-9a8a-5b8038d97086 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 and Java 21.0.13. `./mvnw test` ran both printed test classes and the generated one: 4 tests, all passing.
- **Level:** Intermediate. Lesson 07 of [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the application context as composition root, stereotype beans versus explicit `@Bean` methods, the one-candidate rule and profiles as the deliberate choice, a first hand-built unit test with a fake repository, and context-slice honesty.
