---
id: 1e79a228-aecb-482a-ac0b-6bbe5a874180
---

# Testing

**Testing is executing code against stated expectations automatically — arranging known inputs, running the one action under test, and asserting the outcome, so regressions fail loudly in seconds instead of silently in production.**

## Before you start
<!-- bite: 496552b8-f45a-423f-ade7-e954d1048a89 -->

You need [[languages/01-java/03-tooling/02-dependency-injection|02 — Dependency Injection]] for constructor injection — the mechanism that admits fakes — [[languages/01-java/01-language/03-oop|03 — OOP]] for the service-under-test shapes, and one jar fact stated once: no JUnit, Mockito or AssertJ jar exists in this machine's caches (only their BOM POMs), so every framework spelling below is a labelled fragment and Worked example 1's hand-rolled assert harness is what actually runs, under plain `javac`.

After this lesson you will be able to:

1. Place a test on the pyramid and say why the base catches bugs cheapest.
2. Read a JUnit 5 test — `@Test`, fixtures, `@ParameterizedTest`, assertions — and map each piece onto the hand-rolled harness that ran here.
3. Run a plain-Java assert harness with Arrange–Act–Assert structure, fresh fixtures per check, and a deliberate failure you can read at a glance.
4. Say when to mock, when mocks lie, and what Testcontainers and the wider tool landscape are for.

Study route: the pyramid, JUnit 5 as a fragment, Worked example 1 (harness run) with its intentional failure, then Mockito, integration testing and the landscape — all fragments, labelled.

## What testing is
<!-- bite: 3c28b72d-a9e2-480f-aa19-46368b4a97fc -->

The last lesson left generated and hand-written code making claims — builders that build, guards that preserve, constructors that wire — with nothing yet executing those claims against an expectation. Testing is that execution, systematized: a named scenario with known inputs, one action, and an assertion that turns "probably fine" into a pass or a fail you can re-run forever. Every shape below — pyramid, JUnit, mocks, containers — is a way of arranging those three beats at a chosen scale.

## Think of it like this
<!-- bite: 7da13f41-840b-44b0-983f-95d4609d60db -->

Think of a factory gauge on an assembly line. Every bolt that comes off the line is passed over the gauge — in tolerance or it does not ship — and the gauge never sleeps, never gets bored, and checks the ten-thousandth bolt exactly like the first. A test suite is that gauge for code: the same checks, run every build, catching the bolt that drifted because somebody changed the mould. Writing the gauge is the work; reading its verdict is instant.

**Where the analogy stops working.** A gauge only measures what it was built to measure: a test asserts only what you wrote down, so the untested path ships unmeasured however green the suite looks. And the gauge changes nothing — it detects drift, it does not prevent it. Cohort honesty belongs here too: neither project behind this subject shipped a suite yet, which is why this lesson's framework shapes are labelled fragments under a `[reference]` flag, not battle stories.

## Where we stopped
<!-- bite: 13cb0749-761e-456f-9d87-d226aa7de49b -->

**Source:** **[reference — this is a real gap, not just an unexercised one]**. Neither project shipped a test suite — which is exactly the kind of thing the original knowledgebase critique meant by "signals self-direction, not engineering ability." Automated testing is one of the clearest engineering-maturity signals there is, so this file covers it properly, and the honest next step is to actually write tests against the two Java projects (and the [[languages/01-java/02-jvm-and-concurrency/exercises/index|concurrency exercises]] already ship with a runnable harness as a first move in that direction). There is no project tree here: Worked example 1's `AssertHarnessCheck` is a scratch stand-in for the JUnit shapes, run under plain `javac` because no JUnit jar is on this machine — the cache search found only `junit-bom`, `mockito-bom` and `assertj-bom` POMs, no jars, and `~/.m2/repository` does not exist.

## Terms used in testing
<!-- bite: 860845fa-6d20-4b06-b62b-1011b1cd5662 -->

1. **Unit test**: One class or method exercised in isolation, collaborators replaced by fakes. Fast (milliseconds) and numerous — the pyramid's wide base.
2. **Integration test**: Several real components together — real database, real broker. Slower and fewer; mocks stop being allowed to lie here.
3. **End-to-end test**: The whole system driven through its public interface. Slowest, fewest, narrowest point of the pyramid.
4. **Fixture**: The arranged state a test starts from — the fresh service, the empty store. `@BeforeEach` builds it per test in JUnit; Worked example 1's `freshService` call is the same beat by hand.

## Terms used in testing: continued
<!-- bite: 5723ae57-e3a8-4ee5-825b-f2ab92dde1c6 -->

5. **Assertion**: A stated expectation the framework checks — `assertEquals("100", …)` in JUnit, `checkEquals` in the harness below. One logical assertion per test is the discipline.
6. **Test double**: A stand-in collaborator — a hand-written `FakeStore` ([[languages/01-java/03-tooling/02-dependency-injection|lesson 02]]) or a generated **mock** whose behaviour you programme with `when(...).thenReturn(...)` and whose calls you verify. Mocks are test doubles a framework generates.
7. **Parameterized test**: One test logic run over many inputs — JUnit's `@ParameterizedTest` with a `@ValueSource`, the harness's loop over blank-string variants below.

**Done when** each term can be pointed at in the harness run: fixture is the fresh-service line, parameterized is the three-variant loop, assertion is every `PASS` line's name.

## The testing pyramid
<!-- bite: 37b6d60f-3b1f-432c-89e4-8a45e981ddee -->

- **Unit tests** — one class/method in isolation, dependencies mocked. Fast (milliseconds), numerous, the base of the pyramid.
- **Integration tests** — several components together, real DB/broker (often via containers). Slower, fewer.
- **End-to-end tests** — the whole system through its public interface. Slowest, fewest.

Keep the base wide and the top narrow: most bugs are cheapest to catch as unit tests.

## JUnit 5 — the standard framework
<!-- bite: 52c5f64b-d181-42e2-a9c7-be159a5fcecc -->

```java
class SubscriptionServiceTest {
    @Test
    void rejectsBlankMerchantId() {
        var service = new SubscriptionService(new InMemoryStore(), stubCallbacks());
        var result = service.subscribe(blankMerchantRequest());
        assertEquals("100", result.get("responseCode"));
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "  ", "\t"})
    void treatsAllBlankVariantsAsInvalid(String merchantId) {   // one test, many inputs
        assertTrue(new Validator().isBlank(merchantId));
    }

    @BeforeEach void setUp() { /* runs before every test */ }
}
```

## JUnit 5 — the standard framework: core pieces
<!-- bite: a6d0cfaf-5cae-4360-ac70-87bb63fbc1ae -->

Core pieces: `@Test` marks a test; `@BeforeEach`/`@AfterEach` (per test) and `@BeforeAll`/`@AfterAll` (once) manage fixtures; `@ParameterizedTest` runs the same logic over many inputs; `@DisplayName` gives readable names. Assertions live in `org.junit.jupiter.api.Assertions` (`assertEquals`, `assertTrue`, `assertThrows`, `assertAll`) — or use **AssertJ** for fluent, readable chains (`assertThat(result).containsEntry("responseCode", "100")`).

**Structure every test as Arrange–Act–Assert** (given/when/then): set up state, perform the one action under test, assert the outcome. One logical assertion per test; the test name states the behavior being verified.

This fragment was **not run**: no `junit-jupiter` jar exists in the local caches, and the two helper calls (`stubCallbacks()`, `blankMerchantRequest()`) are the original's shorthand for fixture builders. Worked example 1 runs the identical scenario shapes — fixture, act, assert, parameterized blanks, a throws-check — in a hand-rolled harness, with every mapping named, so the counts below are measured on the stand-in and modelled onto the fragment.

## Worked example 1: the hand-rolled assert harness, run for real
<!-- bite: 6e787ae3-b000-4270-9978-6b9d172673e1 -->

**Step 1** — save as `AssertHarnessCheck.java` and run it under plain `javac`. No framework: three tiny helpers (`check`, `checkEquals`, `summary`) stand in for JUnit's assertions, `freshService` stands in for `@BeforeEach`, and a `for` loop over the three blank variants stands in for `@ParameterizedTest`. Predict the summary line before running: how many checks, how many pass?

```java
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Objects;

class Harness {
    static int passed;
    static int failed;

    static void check(String name, boolean condition) {
        if (condition) {
            passed++;
            System.out.println("PASS " + name);
        } else {
            failed++;
            System.out.println("FAIL " + name);
        }
    }

    static void checkEquals(String name, Object expected, Object actual) {
        check(name + " expected=" + expected + " actual=" + actual, Objects.equals(expected, actual));
    }

    static void summary() {
        System.out.println("passed=" + passed + " failed=" + failed);
    }
}

class Validator {
    static boolean isBlank(String value) {
        return value == null || value.isBlank();
    }
}

class MemoryStore {
    private final List<String> saved = new ArrayList<>();

    void save(String record) {
        saved.add(record);
    }

    int saves() {
        return saved.size();
    }
}

class SubscriptionService {
    private final MemoryStore store;

    SubscriptionService(MemoryStore store) {
        this.store = store;
    }

    Map<String, String> subscribe(String merchantId) {
        if (merchantId == null) {
            throw new IllegalArgumentException("merchantId is required");
        }
        if (Validator.isBlank(merchantId)) {
            return Map.of("responseCode", "400");
        }
        store.save(merchantId);
        return Map.of("responseCode", "100");
    }
}

public class AssertHarnessCheck {
    static SubscriptionService freshService(MemoryStore store) {
        return new SubscriptionService(store);
    }

    public static void main(String[] args) {
        MemoryStore store = new MemoryStore();
        SubscriptionService service = freshService(store);
        Map<String, String> result = service.subscribe("MERCH_12345");
        Harness.checkEquals("valid merchant accepted", "100", result.get("responseCode"));

        String[] blankVariants = {"", "  ", "\t"};
        for (String variant : blankVariants) {
            Harness.check("blank variant rejected length=" + variant.length(), Validator.isBlank(variant));
        }

        MemoryStore secondStore = new MemoryStore();
        SubscriptionService secondService = freshService(secondStore);
        Harness.check("fresh fixture has its own store",
                secondStore.saves() == 0 && store.saves() == 1);

        boolean threw = false;
        try {
            secondService.subscribe(null);
        } catch (IllegalArgumentException e) {
            threw = true;
        }
        Harness.check("null merchant throws IllegalArgumentException", threw);
        Harness.summary();
    }
}
```

## Worked example 1: what it printed
<!-- bite: fef1a9f8-4925-4615-b76e-78751759110b -->

It printed:

```text
PASS valid merchant accepted expected=100 actual=100
PASS blank variant rejected length=0
PASS blank variant rejected length=2
PASS blank variant rejected length=1
PASS fresh fixture has its own store
PASS null merchant throws IllegalArgumentException
passed=6 failed=0
```

## Worked example 1: what it printed: mapping onto JUnit
<!-- bite: 0c0dce1f-05b8-46ab-9ea8-434d10d88352 -->

Map it onto the fragment above, beat for beat. Arrange–Act–Assert: the fresh service and store are arranged, `subscribe` is the one act, `checkEquals … expected=100` is the assertion — the JUnit fragment's `assertEquals("100", result.get("responseCode"))` with the framework's name filed off. The parameterized loop runs the fragment's `@ValueSource(strings = {"", "  ", "\t"})` set exactly: three variants, lengths $0$, $2$ and $1$, each passing. The fixture line is `@BeforeEach`'s promise measured: a second service over a second store starts at `saves=0` while the first store sits at $1$ — no state leaks between "tests" because each gets a fresh fixture. And the last check is `assertThrows` done by hand: catching `IllegalArgumentException` and asserting it arrived. Total checks: $1$ valid $+ 3$ blank variants $+ 1$ isolation $+ 1$ throws $= \mathbf{6}$, all passing.

**Done when** your run shows the same six `PASS` lines and `passed=6 failed=0`, and you can point at which line plays `@BeforeEach`, which plays `@ParameterizedTest`, and which plays `assertThrows`.

## The failure line, run (intentional failure)
<!-- bite: 1f506ef5-3352-4093-a539-9b2ab9047a2c -->

**Step 2** — a suite that cannot fail cannot be trusted, so here is one failing on purpose. A scratch copy of the harness with exactly one change — the expected response code `"100"` replaced by `"999"` in the first check — prints:

```java
        Harness.checkEquals("valid merchant accepted", "999", result.get("responseCode"));
```

```text
FAIL valid merchant accepted expected=999 actual=100
PASS blank variant rejected length=0
PASS blank variant rejected length=2
PASS blank variant rejected length=1
PASS fresh fixture has its own store
PASS null merchant throws IllegalArgumentException
passed=5 failed=1
```

This failure was run on purpose (the copy differs from Worked example 1 only in that one expected value) and quoted from its real output. Read the `FAIL` line the way you would read JUnit's: test name, expected, actual — diagnosis in one glance, no debugger needed. One check in six failed, $5$ passed — a suite reporting $\mathbf{failed=1}$ is doing its job; the danger is the suite that was never written to fail at all.

## Seeing the pyramid and the fixture flow pictured
<!-- bite: 602e284a-4ccb-4486-9710-01b039c83814 -->

The pyramid shape is **modelled** from the fragment above — no JUnit run stands behind its levels, because no JUnit jar exists here. The harness box is **measured** from Worked example 1 and its failure copy: $6$ checks passing, $5$ passing and $1$ failing when the expectation was deliberately wrong.

![Testing pyramid and fixture flow modelled beside the measured harness run: many fast unit tests form the wide base with dependencies faked and a fresh fixture per test, fewer integration tests against real infrastructure sit in the middle, the fewest end to end tests through the public interface sit at the narrow top, and the hand rolled plain javac harness passed 6 checks including three blank variants while its wrong expectation copy at 999 passed 5 and failed 1, with JUnit Mockito and Testcontainers shapes labelled fragments because no such jars were on this machine](images/java-test-pyramid.svg)

## Mockito — isolating the unit
<!-- bite: 32e8a425-a423-40e1-a5a8-dd18b76e54a6 -->

Constructor injection ([[languages/01-java/03-tooling/02-dependency-injection|Dependency Injection]]) is what makes this possible: you inject *test doubles* instead of real collaborators. A **mock** is a stand-in whose behavior you program and whose interactions you verify:

```java
@ExtendWith(MockitoExtension.class)
class CallbackServiceTest {
    @Mock Store store;                       // a fake Store
    @InjectMocks CallbackService service;    // real service, mocks injected into it

    @Test
    void resolvesCallbackUrlFromProvision() {
        when(store.getProvision("M1", "P1"))                     // stub: program the mock's response
            .thenReturn(new ProvisionRecord("https://hook.url"));

        String url = service.resolveCallbackUrl("M1", "P1", "fallback");

        assertEquals("https://hook.url", url);
        verify(store).getProvision("M1", "P1");                  // verify the interaction happened
    }
}
```

## Mockito — isolating the unit: the discipline
<!-- bite: 14287f7f-5ca7-4df7-b0c7-8d213699cb0a -->

`when(...).thenReturn(...)` stubs a return; `verify(...)` asserts a call was made; `any()`/`eq()` are argument matchers; `ArgumentCaptor` captures what a mock was called with. The discipline: **mock the boundaries you don't own** (the DB, the HTTP client), test the real logic in between. Over-mocking (mocking the class under test's own internals) tests the mocks, not the code.

Labelled fragment, like the JUnit shapes: no `mockito-core` jar exists in the local caches (only `mockito-bom`), so this test was not run. Its hand-rolled ancestor *was* run — [[languages/01-java/03-tooling/02-dependency-injection|lesson 02]]'s `FakeStore`, whose `saves()` count is `verify` by hand, and Worked example 1's `MemoryStore` counts play the same role here.

## Integration testing
<!-- bite: e9fcaf8f-f090-4742-a652-853d36ab787f -->

For anything that must exercise a real database or broker, mocks lie — you need the real thing. **Testcontainers** spins up a throwaway Docker container (a real MySQL, a real RabbitMQ) per test run, so integration tests hit genuine infrastructure and clean up after themselves:

```java
@Testcontainers
class TransactionRepositoryIT {
    @Container static MySQLContainer<?> mysql = new MySQLContainer<>("mysql:8");
    // point the repository at mysql.getJdbcUrl(), run real inserts, assert on real rows
}
```

## Integration testing: where the pipeline belongs
<!-- bite: 3e961f74-6322-4f76-adc3-fe8cb522c72d -->

Spring Boot's `@SpringBootTest` boots the actual application context for full-slice tests; `@DataJpaTest`/`@WebMvcTest` boot only one slice (persistence, or the web layer with `MockMvc`) for faster focused tests. This is where the JDBC pipeline and the Spring endpoints ([[languages/01-java/04-persistence/01-jdbc-and-data-modeling|JDBC]], [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]]) *should* be tested — against a real containerized MySQL, not a mock.

Also a labelled fragment: no Docker container, Testcontainers jar or Spring test context ran here. The claim it carries is architectural, not measured — that a repository's SQL deserves a real MySQL under it, which is exactly the "mocks lie" boundary the Mockito bite stops at.

## The wider landscape (roadmap.sh breadth)
<!-- bite: 4659003c-3508-4913-b835-f222e00151f8 -->

| Tool | Niche |
|---|---|
| **JUnit 5** | the default unit/integration framework |
| **Mockito** | mocking/stubbing collaborators |
| **AssertJ** | fluent assertions (pairs with JUnit) |
| **TestNG** | JUnit alternative, richer suite/grouping config; common in older/enterprise suites |
| **Cucumber-JVM** | BDD — tests written as `Given/When/Then` plain-language scenarios, mapped to step code; for business-readable acceptance tests |
| **REST Assured** | fluent HTTP API testing (`given().when().get().then().statusCode(200)`) — ideal for the sandbox's endpoints |
| **JMeter** | load/performance testing — throughput and latency under concurrent load, not correctness |
| **JMH** | the JVM microbenchmark harness — the *only* correct way to benchmark Java, because it handles JIT warmup and dead-code elimination that naive `System.nanoTime()` benchmarks get wrong ([[languages/01-java/02-jvm-and-concurrency/01-jvm-internals\|JVM Internals]]) |

Coverage honesty is part of the landscape: a green suite measures only the paths its assertions reach, so "tested" claims name the behaviour covered, never a percentage of lines as if lines were behaviour. The single measuring instrument run in this lesson is the harness above — six named checks, each pointing at one behaviour.

## Seen in the wild
<!-- bite: 693ee24e-d031-4c9f-8435-7add7b23ba63 -->

- Neither SIWES project shipped a test suite — the gap this lesson is labelled for, stated in its source line rather than papered over
- [[languages/01-java/02-jvm-and-concurrency/exercises/index|Concurrency Exercises]] — the runnable harness that is the first real reps, red until the implementation is correct

## The Java in this lesson
<!-- bite: 80628046-ee9b-4555-bd3f-ad5bd4020350 -->

1. **Harness, run**: `AssertHarnessCheck` under plain `javac` printed six `PASS` lines and `passed=6 failed=0` — $1$ valid-merchant assertion, $3$ parameterized blank variants (lengths $0$, $2$, $1$), $1$ fresh-fixture isolation check, $1$ manual `assertThrows`.
2. **Failure, run on purpose**: the one-line copy with expected `"999"` printed `FAIL … expected=999 actual=100` and `passed=5 failed=1` — the failure line read exactly like a framework's.
3. **JUnit 5, Mockito, AssertJ, Testcontainers (fragments)**: `@Test`/`@ParameterizedTest`/`@BeforeEach`/`@DisplayName`, `Assertions` and AssertJ chains, Mockito's `@Mock`/`@InjectMocks`/`when(...).thenReturn(...)`/`verify(...)`, and Testcontainers' throwaway MySQL — all labelled fragments, because only BOM POMs for junit/mockito/assertj exist in the local caches and no jars were run. The pyramid and the landscape table are modelled shapes, asserted as such in the diagram script.

## Common pitfalls and traps
<!-- bite: 76088d94-92c3-452a-85fb-12f7472d02f3 -->

1. **No suite at all** — the gap this lesson is labelled `[reference]` for: neither SIWES project shipped tests, so every claim in sections 03–06 rested on manual runs instead of a gauge that re-checks itself every build.
2. **Shared mutable fixtures** — tests that reuse one store leak state into each other and pass or fail by order; the fresh-fixture-per-test beat (`@BeforeEach`, `freshService`) is what Worked example 1's isolation check measured.

## Common pitfalls and traps: continued
<!-- bite: efbdf831-6583-4dfa-8122-d9706cde2c9c -->

3. **Over-mocking** — mocking the class under test's own internals tests the mocks, not the code; mock the boundaries you don't own (DB, HTTP client) and let the logic between them be real.
4. **Mocking where integration belongs** — a mocked database cannot lie about SQL syntax, dialect or constraints; the JDBC pipeline belongs against a real containerized MySQL (integration bite), with mocks at the unit base only.
5. **Many behaviours per test** — one logical assertion per test, name stating the behaviour; a test asserting six things fails ambiguously and reads like a specification of nothing.
6. **Reading coverage as correctness** — green lines measure asserted paths only; the gauge never checks what it was not built to measure.

## Check your understanding
<!-- bite: c9610891-62b5-4353-8532-57dff2f70360 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c7d7f581" -->
   On the testing pyramid, where are most bugs cheapest to catch, and what shape keeps them there?

   - [ ] At the top — end-to-end tests catch everything first
   - [x] At the wide base — numerous fast unit tests, with integration and end-to-end tests narrowing above
   - [ ] In the middle — integration tests are the cheapest

   <details><summary>Answer</summary>

   At the wide base. Unit tests are fast (milliseconds) and numerous, so most bugs are cheapest to catch there; integration tests (real DB/broker) are slower and fewer, end-to-end slowest and fewest — keep the base wide and the top narrow.

   </details>

2. <!-- q: exact id="29741454" answer="6" -->
   Worked example 1's harness runs one valid check, three blank variants, one isolation check and one throws check. Type the `passed=` total it prints.

   <details><summary>Answer</summary>

   $6$. One step at a time: $1$ valid $+ 3$ blank variants $= 4$; plus $1$ isolation $= 5$; plus $1$ throws $= \mathbf{6}$ — `passed=6 failed=0`.

   </details>

3. <!-- q: gap id="21a890ba" answers="Assert" -->
   Structure every test as Arrange–Act–___: set up state, perform the one action under test, assert the outcome.

   <details><summary>Answer</summary>

   Assert. The third beat checks the stated expectation — JUnit's `assertEquals`, the harness's `checkEquals` — with one logical assertion per test and the behaviour in the test's name.

   </details>

4. <!-- q: mcq id="ca9760dc" -->
   Worked example 1's closing check catches `IllegalArgumentException` from `subscribe(null)` and asserts it arrived. Which JUnit shape is that, played by hand?

   - [ ] `@ParameterizedTest`
   - [x] `assertThrows`
   - [ ] `@BeforeAll`

   <details><summary>Answer</summary>

   `assertThrows`. The harness wraps the act in try/catch, records that the expected exception arrived, and checks the record — the same beat JUnit's `assertThrows` performs, run here without the framework.

   </details>

5. <!-- q: open id="17ee946b" -->
   Why does each harness check get a fresh fixture (`freshService` over a new store)? What measured line proves the isolation works?

   <details><summary>Answer</summary>

   Model answer: shared state leaks between checks, so a later check can pass or fail because of an earlier check's leftovers rather than the code under test — `@BeforeEach` exists to rebuild the fixture per test for exactly this reason. Worked example 1 measured it: the second store sat at `saves=0` while the first sat at $1$ (`fresh fixture has its own store` PASS) — each check started from a known-empty arrangement.

   </details>

6. <!-- q: exact id="463de81e" answer="3" -->
   The parameterized set is `{"", "  ", "\t"}`. Type how many invocations one `@ParameterizedTest` (or the harness loop) runs for it.

   <details><summary>Answer</summary>

   $3$. One step at a time: the empty string ($1$), two spaces ($2$), one tab ($3$) — $\mathbf{3}$ invocations of one logic over many inputs, lengths $0$, $2$ and $1$ in the printed `PASS` lines.

   </details>

## Check your understanding: worked problems
<!-- bite: a7e112a0-e1b4-4613-810a-7f0ae0383ba3 -->

1. <!-- q: exact id="505f01e9" answer="4" -->
   A parameterized test takes the blank set `{"", " ", "  ", "\t"}` — four variants. Type how many times the test logic executes.

   <details><summary>Answer</summary>

   $4$. One step at a time: count the source values — `""` ($1$), `" "` ($2$), `"  "` ($3$), `"\t"` ($4$) — one invocation per value, $\mathbf{4}$ executions of the single test body.

   </details>

2. <!-- q: exact id="618fa7f6" answer="1" -->
   The intentional-failure copy changes one expected value in a $6$-check harness. Type how many checks fail in its summary.

   <details><summary>Answer</summary>

   $1$. One step at a time: $6$ checks run; the altered expectation mismatches exactly one (`expected=999 actual=100`); $6 - 1 = 5$ pass — $\mathbf{1}$ failure, `passed=5 failed=1`.

   </details>

3. <!-- q: mcq id="0e1571c5" -->
   A test mocks the very class under test's internal helper calls and asserts those mocks were invoked. What is wrong?

   - [ ] Nothing — mocking internals is the recommended discipline
   - [x] Over-mocking: it tests the mocks, not the code; mock the boundaries you don't own instead
   - [ ] Mocks cannot be verified, so the test proves nothing at all

   <details><summary>Answer</summary>

   Over-mocking. The discipline is to mock the boundaries you don't own — the DB, the HTTP client — and test the real logic in between; mocking the unit's own internals makes green mean "the mocks agreed with themselves" while the real behaviour goes unexamined.

   </details>

4. <!-- q: open id="c344b732" -->
   A repository test stubs `store.save(...)` with a mock and asserts the mock was called. Why does the lesson insist the JDBC pipeline instead gets a real containerized MySQL, and which tool shape is that?

   <details><summary>Answer</summary>

   Model answer: for anything that must exercise a real database, mocks lie — a stubbed save cannot catch wrong SQL, a missing column, or a dialect difference, because no SQL ever ran. The integration shape is Testcontainers: a throwaway Docker MySQL per run (`@Container static MySQLContainer<>`), the repository pointed at its real JDBC URL, real inserts asserted on real rows — where the pipeline *should* be tested, against genuine infrastructure that cleans up after itself.

   </details>

## Practice, not just theory
<!-- bite: 45a1f734-ef47-459c-b4c7-2aa034573331 -->

Everything above is vocabulary until a gauge runs on code you wrote. In your own scratch folder:

## Practice, not just theory: continued
<!-- bite: 36be737f-f4d5-49a6-a531-906844d52c44 -->

1. Extend `AssertHarnessCheck`: add a check that a blank merchant returns code `"400"` (the service's other branch), a fourth blank variant `" "` in the loop, and a second throws-shape (empty-store subscribe) — predict the new `passed=` total before running.
2. Make the failure copy again with a *different* wrong expectation (say `"200"`) and read the `FAIL` line: name, expected, actual.
3. Write, labelled as a fragment exercise, the JUnit 5 version of Worked example 1's first two checks (`@Test` + `@ParameterizedTest` over the same three blanks) — do not claim it ran; no JUnit jar is available here.

**Done when** your extended harness prints your predicted pass total with `failed=0`, your second failure copy fails exactly the one altered check, and your fragment exercise maps every harness helper to its JUnit counterpart (`checkEquals` → `assertEquals`, loop → `@ParameterizedTest`, `freshService` → `@BeforeEach`).

## Tradeoffs, limits and extensions
<!-- bite: fc881698-5665-40b6-8069-0f3c22a812a7 -->

Measured here: the Arrange–Act–Assert harness beats (valid, parameterized blanks, fixture isolation, throws) and its deliberate one-line failure, all under plain `javac` — stdlib only. Labelled fragments, never run: every JUnit 5, AssertJ, Mockito, Testcontainers and Spring-slice spelling, and the landscape's TestNG, Cucumber-JVM, REST Assured, JMeter and JMH rows — because the bounded cache search found only BOM POMs (`junit-bom`, `mockito-bom`, `assertj-bom`) and no jars, `~/.m2/repository` does not exist, and neither SIWES project shipped a suite to learn their behaviour from; this lesson carries the `[reference — real gap]` flag for exactly that reason. The tradeoffs are the pyramid's: unit speed and count at the base against integration truth in the middle and end-to-end confidence at the top, with mocks trusted only at boundaries you don't own. Coverage honesty closes it: the run here proves six named behaviours on a stand-in harness, and a green suite anywhere proves only its asserted paths — the honest next step remains writing tests against the two projects themselves.

## Before moving on
<!-- bite: 83a3c785-c6a9-4801-862b-e07b222076ad -->

Claims now execute against expectations: fixtures arrange, actions run, assertions verdict, and a deliberately wrong expectation fails in one readable line. The shapes are fragments where the jars are missing, and the gap is labelled where the projects had none. One execution output remains unexamined — everything above printed to the console by hand, the throwaway way. Production code must say what happened, at the right severity, in a form a later reader can search, filter and correlate.

**Next:** [[languages/01-java/03-tooling/05-logging-and-observability|05 — Logging & Observability]] (section 03 — Tooling). Replacing `System.out` with a logging facade, its backends, the log-table pattern and pipeline metrics is the last tooling lesson.

## Related
<!-- bite: 54b15142-fa14-47f5-8b52-debd0140d586 -->
- [[languages/01-java/03-tooling/02-dependency-injection|Dependency Injection]] — what makes a class mockable in the first place
- [[languages/01-java/02-jvm-and-concurrency/exercises/index|Concurrency Exercises]] — a runnable test harness you implement against, the first real reps
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]] — `@SpringBootTest` slices for the web layer

## About this lesson
<!-- bite: 11469126-8358-4d5f-aaca-c168f23934ee -->

- **Source:** **[reference — this is a real gap, not just an unexercised one]**. Neither project shipped a test suite — which is exactly the kind of thing the original knowledgebase critique meant by "signals self-direction, not engineering ability." Automated testing is one of the clearest engineering-maturity signals there is, so this file covers it properly, and the honest next step is to actually write tests against the two Java projects (and the [[languages/01-java/02-jvm-and-concurrency/exercises/index|concurrency exercises]] already ship with a runnable harness as a first move in that direction). Reference-side content preserved exactly under that flag; no project tree is claimed for section 03.
- **Run status — ran:** `AssertHarnessCheck.java` compiled warning-free with `javac -Xlint:all -d out AssertHarnessCheck.java` and run as `java -cp out AssertHarnessCheck` — six `PASS` lines, `passed=6 failed=0`; the intentional-failure copy (same file, expected `"999"` for `"100"`, class renamed) run the same way — `FAIL valid merchant accepted expected=999 actual=100`, `passed=5 failed=1`. Plain `javac` only (Temurin 21.0.13). **Fragments, never run:** the JUnit 5 fragment (including its `stubCallbacks()`/`blankMerchantRequest()` shorthand helpers), AssertJ's fluent chain, the Mockito fragment, the Testcontainers and Spring-slice fragments, and the TestNG/Cucumber-JVM/REST Assured/JMeter/JMH landscape rows — the bounded cache search (`~/.m2/repository` absent; Gradle cache holds only `junit-bom`/`mockito-bom`/`assertj-bom` POMs, no junit-jupiter/mockito/assertj jars) found no test-framework jars to run, so expected counts for those shapes are modelled in `scripts/diagrams/java_course.py` and labelled as such, never presented as test output.
- **Level:** Intermediate (reference-side, against two untested projects). **Covers:** the testing pyramid, JUnit 5's core pieces and Arrange–Act–Assert as fragments, a hand-rolled assert harness run for real with its deliberate failure, Mockito's stub/verify discipline, integration testing with Testcontainers and Spring slices, and the wider landscape (JUnit 5, Mockito, AssertJ, TestNG, Cucumber-JVM, REST Assured, JMeter, JMH) with coverage honesty.
