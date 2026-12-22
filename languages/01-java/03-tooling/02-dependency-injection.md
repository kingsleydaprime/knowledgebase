---
id: 2bdfb929-ee62-4fcc-ba95-35bfa520f96a
---

# Dependency Injection

**Dependency injection is handing a class the collaborators it needs from outside its constructor instead of letting the class build them itself, so the wiring lives in one place and tests can hand in fakes.**

## Before you start
<!-- bite: 14d00b75-2dfe-48aa-a842-da31a1f141de -->

You need [[languages/01-java/01-language/03-oop|03 — OOP]] for interfaces and polymorphism — depending on a `Store` interface is the payoff this lesson makes structural — [[languages/01-java/03-tooling/01-build-tools|01 — Build Tools]] for the jar these classes are packaged into, and plain `javac` only: both programmes below are standard-library scratch programmes, and every Spring spelling is a labelled fragment.

After this lesson you will be able to:

1. Convert a class that `new`s its own dependency into constructor injection and run it against both a real and a fake collaborator.
2. Say why constructor injection is preferred over setter and field injection, in terms of `final`, visibility and test construction.
3. Run a hand-rolled container and predict exact instantiation counts for singleton and prototype registrations.
4. Read a Spring `@Service` + `@RequiredArgsConstructor` class and name the container wiring it declares.

Study route: the idea and why bother, then Worked example 1 (manual injection, run), the three styles, Worked example 2 (the mini container and its counts, run), and Spring's container as a fragment.

## What dependency injection is
<!-- bite: c515962c-d625-4160-a4fb-3ab9432ef546 -->

The last lesson ended with a packaged jar whose objects still construct everything they need by hand: a service that wants a store writes `new InMemoryStore()` inside itself, chooses the implementation, and owns the only instance. But who should choose — the class that merely uses a store, or the code that sets the whole application up? Dependency injection is that choice moved outward: the class declares what it needs, and something external supplies it.

## Think of it like this
<!-- bite: c62a1561-f990-4b5f-95d7-54c7cb7de5f7 -->

Think of ordering food in a restaurant versus cooking everything yourself. A cook who grows the tomatoes, raises the chickens and milks the cow before seasoning a sauce can never change suppliers, never cook a smaller test batch, and spends the morning on farming instead of sauce. A cook who writes "needs: tomatoes, chicken" on the order ticket gets to cook — somebody else's shopping list is their problem, and a trial run can hand them whatever stands in for chicken today. Dependency injection is the order ticket: the class cooks, the outside world shops.

**Where the analogy stops working.** A real ticket leaves the kitchen discretion: "something like chicken" gets interpreted. A constructor signature interprets nothing — the supplied object's type is checked by the compiler, and a hand-rolled container or Spring either finds a bean of exactly the declared type or fails loudly. The ticket also does not say how many chickens exist; that is scope, and Worked example 2 counts it.

## Where we stopped
<!-- bite: a10594d0-3e3d-4fc9-8e20-edb50ef214f9 -->

The payment sandbox uses Spring DI throughout (`@Service` + `@RequiredArgsConstructor` is real code — see [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]]); this file pulls the *concept* out from under the framework, since roadmap.sh lists it as its own topic and it's worth understanding independently of Spring. That source split is preserved exactly here. The two programmes below are scratch programmes, not a project: `ManualInjectionCheck` (constructor and setter injection against real and fake stores) and `MiniContainerCheck` (a hand-rolled container with counted singleton and prototype creations) — both compiled and run with plain `javac`. Spring's container spellings are labelled fragments; no Spring context was run in this lesson.

## Terms used in dependency injection
<!-- bite: c06aa510-78d3-4715-8b61-2880645a6b28 -->

1. **Dependency**: A collaborator a class needs in order to do its work — the `Store` a `SubscriptionService` saves through. The dependency is the interface it declares; the implementation is whoever supplies it.
2. **Inversion of Control (IoC)**: Flipping who chooses and builds dependencies: the class declares what it needs and something external supplies it, instead of the class constructing its own. Dependency injection is the most common form of IoC.
3. **Bean**: A managed object instance — in Spring, a class the container instantiates and wires; in the hand-rolled container below, whatever a registered factory produces.

## Terms used in dependency injection: continued
<!-- bite: 43438ec4-dfcc-472e-be7e-4a5ca57b5a24 -->

4. **Container**: The external supplier that builds beans and hands each one its declared dependencies. Spring is the famous one; Worked example 2 is a thirty-line version you can read whole.
5. **Singleton scope**: One shared instance for the whole application — every get returns the same object. Spring's default, and Worked example 2's `repository`.
6. **Prototype scope**: A fresh instance on every get. Worked example 2's `auditLog` — three gets, three creations.

**Done when** each term can be pointed at in the runs: the fake store is problem 1 of the terms list made flesh, and the counts in Worked example 2 are scopes 5 and 6 with numbers attached.

## Inversion of Control — the idea
<!-- bite: 0a870e73-e552-423d-b210-0aa0a86d6a9f -->

Normally a class creates the things it needs:

```java
public class SubscriptionService {
    private final Store store = new InMemoryStore();   // the class chooses and builds its own dependency
}
```

**Inversion of Control (IoC)** flips that: the class *declares* what it needs and something external supplies it. **Dependency Injection (DI)** is the most common form of IoC — dependencies are handed in rather than constructed internally:

```java
public class SubscriptionService {
    private final Store store;
    public SubscriptionService(Store store) { this.store = store; }   // supplied from outside
}
```

The two fragments above are the whole idea in miniature. Worked example 1 runs the second shape in full — against a real store and a fake one — so the claims under it are measured, not asserted.

## Why bother
<!-- bite: ef54ac16-abd1-438a-9a35-c22bab9100da -->

- **Decoupling** — `SubscriptionService` depends on the `Store` *interface*, not `InMemoryStore`. Swap the implementation (in-memory → database-backed) with zero change to the service. This is the [[languages/01-java/01-language/03-oop|polymorphism]] payoff made structural.
- **Testability** — a test injects a *fake* or *mock* `Store` ([[languages/01-java/03-tooling/04-testing|Testing]]) instead of a real database. A class that `new`s its own dependencies can't be tested in isolation; a class that receives them can.
- **Single source of truth** — one shared `Store` instance, not accidental duplicates each holding different data.

## Worked example 1: constructor injection, run against a real store and a fake one
<!-- bite: a05c3762-d43c-48fa-b9bc-784cd0adb59b -->

**Step 1** — save as `ManualInjectionCheck.java` and run it. The service never names `InMemoryStore`: the caller hands a `Store` to the constructor, and hands a `FakeStore` to a second, identically-coded service. Predict both `stored` lines before running — which class name does each print?

```java
import java.util.ArrayList;
import java.util.List;

interface Store {
    void save(String record);
    List<String> all();
    int saves();
}

class InMemoryStore implements Store {
    private final List<String> data = new ArrayList<>();
    private int saves;

    public void save(String record) {
        data.add(record);
        saves++;
    }

    public List<String> all() {
        return List.copyOf(data);
    }

    public int saves() {
        return saves;
    }
}

class FakeStore implements Store {
    private final List<String> saved = new ArrayList<>();

    public void save(String record) {
        saved.add(record);
    }

    public List<String> all() {
        return List.copyOf(saved);
    }

    public int saves() {
        return saved.size();
    }
}

class SubscriptionService {
    private final Store store;
    private Store fallback;

    public SubscriptionService(Store store) {
        this.store = store;
    }

    public void setFallback(Store fallback) {
        this.fallback = fallback;
    }

    public boolean hasFallback() {
        return fallback != null;
    }

    public String subscribe(String subscriptionId) {
        store.save(subscriptionId);
        return "stored " + subscriptionId + " via " + store.getClass().getSimpleName();
    }
}

public class ManualInjectionCheck {
    public static void main(String[] args) {
        InMemoryStore real = new InMemoryStore();
        SubscriptionService service = new SubscriptionService(real);
        System.out.println(service.subscribe("SUB1"));
        System.out.println("real store saves=" + real.saves() + " contents=" + real.all());

        FakeStore fake = new FakeStore();
        SubscriptionService tested = new SubscriptionService(fake);
        System.out.println(tested.subscribe("SUB2"));
        System.out.println("same service code, fake store saves=" + fake.saves() + " contents=" + fake.all());

        System.out.println("fallback before setter=" + service.hasFallback());
        service.setFallback(fake);
        System.out.println("fallback after setter=" + service.hasFallback());
    }
}
```

## Worked example 1: what it printed
<!-- bite: cf706277-7d6f-4bd3-a950-81b8d0caee5a -->

It printed:

```text
stored SUB1 via InMemoryStore
real store saves=1 contents=[SUB1]
stored SUB2 via FakeStore
same service code, fake store saves=1 contents=[SUB2]
fallback before setter=false
fallback after setter=true
```

The service code is identical in both runs — only the object handed to the constructor differs, and the printed implementation name changes with it. That is decoupling and testability with the wrapping off: the second service *is* the test shape, a real service over a fake store, no framework involved. The fallback lines are setter injection measured: absent (hence `false`) until the setter runs, present (`true`) after — an optional dependency arriving after construction, which is exactly the niche set out in the styles bite next.

**Done when** your run shows the same six lines, and you can say which line would be impossible if `SubscriptionService` still wrote `new InMemoryStore()` inside itself.

## The three injection styles
<!-- bite: 28c1af34-cb0d-4416-b698-74cad314f072 -->

```java
// 1. Constructor injection — PREFERRED
public SubscriptionService(Store store) { this.store = store; }

// 2. Setter injection — for genuinely optional dependencies
public void setStore(Store store) { this.store = store; }

// 3. Field injection — convenient, discouraged
@Autowired private Store store;
```

**Prefer constructor injection.** It lets the field be `final` (immutable, can't be reassigned mid-request), makes dependencies explicit in the signature (a constructor with ten parameters is a visible "this class does too much" smell), and needs no framework to construct in a test — you just call `new`. Field injection hides dependencies and can't be `final`, and a field-injected class can't be instantiated without the framework's reflection.

Worked example 1 ran styles 1 and 2: the constructor carried the required `Store` into a `final` field, the setter carried the optional fallback in afterwards. Style 3 stays a labelled fragment — `@Autowired` field injection needs a container setting a private field by reflection, which is why its class cannot be used with a plain `new` the way both run styles above can.

## Worked example 2: a hand-rolled container, with instantiation counts
<!-- bite: 2050e94a-8bbb-4481-9e22-b4c255936a48 -->

**Step 2** — save as `MiniContainerCheck.java` and run it. A thirty-line container registers factories under names, caches singletons, creates prototypes fresh, and counts every creation. `OrderService` is wired entirely from container gets — nobody writes `new Repository()` for it. Predict the two `created=` counts after wiring before running: how many times was each factory actually invoked?

```java
import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;

class Container {
    private final Map<String, Supplier<?>> factories = new HashMap<>();
    private final Map<String, Object> singletons = new HashMap<>();
    private final Map<String, Boolean> shared = new HashMap<>();
    private final Map<String, Integer> created = new HashMap<>();

    void registerSingleton(String name, Supplier<?> factory) {
        factories.put(name, factory);
        shared.put(name, Boolean.TRUE);
    }

    void registerPrototype(String name, Supplier<?> factory) {
        factories.put(name, factory);
        shared.put(name, Boolean.FALSE);
    }

    Object get(String name) {
        Supplier<?> factory = factories.get(name);
        if (factory == null) {
            throw new IllegalArgumentException("unknown bean: " + name);
        }
        if (Boolean.TRUE.equals(shared.get(name))) {
            return singletons.computeIfAbsent(name, key -> {
                created.merge(key, 1, Integer::sum);
                return factory.get();
            });
        }
        created.merge(name, 1, Integer::sum);
        return factory.get();
    }

    int createdCount(String name) {
        return created.getOrDefault(name, 0);
    }
}

class Repository {
    String name() {
        return "repository";
    }
}

class AuditLog {
    String name() {
        return "audit-log";
    }
}

class OrderService {
    private final Repository repository;
    private final AuditLog auditLog;

    OrderService(Repository repository, AuditLog auditLog) {
        this.repository = repository;
        this.auditLog = auditLog;
    }

    String describe() {
        return repository.name() + "+" + auditLog.name();
    }
}

public class MiniContainerCheck {
    public static void main(String[] args) {
        Container container = new Container();
        container.registerSingleton("repository", Repository::new);
        container.registerPrototype("auditLog", AuditLog::new);

        Object firstRepository = container.get("repository");
        Object secondRepository = container.get("repository");
        System.out.println("repository gets=2 same instance=" + (firstRepository == secondRepository)
                + " created=" + container.createdCount("repository"));

        Object firstAudit = container.get("auditLog");
        Object secondAudit = container.get("auditLog");
        System.out.println("auditLog gets=2 same instance=" + (firstAudit == secondAudit)
                + " created=" + container.createdCount("auditLog"));

        OrderService service = new OrderService(
                (Repository) container.get("repository"),
                (AuditLog) container.get("auditLog"));
        System.out.println("wired service=" + service.describe());
        System.out.println("after wiring repository created=" + container.createdCount("repository")
                + " auditLog created=" + container.createdCount("auditLog"));

        try {
            container.get("missing");
            System.out.println("missing bean unexpectedly found");
        } catch (IllegalArgumentException e) {
            System.out.println("unknown bean handling=" + e.getMessage());
        }
    }
}
```

## Worked example 2: what it printed
<!-- bite: 2ac6a0b8-3eae-43ca-bce1-03a475385dab -->

It printed:

```text
repository gets=2 same instance=true created=1
auditLog gets=2 same instance=false created=2
wired service=repository+audit-log
after wiring repository created=1 auditLog created=3
unknown bean handling=unknown bean: missing
```

## Worked example 2: what it printed: the container contract
<!-- bite: 0aebd3e5-962b-4e78-a9e7-8c2a449cba71 -->

Count the gets, then the creations. The repository was got twice directly and once more for wiring — $3$ gets, $1$ creation, `same instance=true` because the cache returned the identical object. The audit log was got the same $3$ times but created $3$ times, `same instance=false` — prototype means the factory runs per get. And an unregistered name fails immediately with `unknown bean: missing` instead of handing back a silent `null` to explode three calls later. Those three behaviours — cache singletons, recreate prototypes, fail on unknown — are the container contract in miniature; Spring's container below is this programme grown up, with type matching instead of name strings.

**Done when** your run shows `created=1` for the repository after three gets, `created=3` for the audit log, and the unknown-bean line — and you can say which line of `get` makes the singleton count stay at $1$.

## Seeing the wiring pictured
<!-- bite: 7a199c97-eb46-4c82-955a-d85d01eac710 -->

The counts above as a wiring graph. Every number in this picture is **measured** from Worked example 2's run — the Spring container in the next bite is the same shape at framework scale, shown there as a fragment.

![DI wiring graph traced from the lesson runs: the container registers repository as a singleton and auditLog as a prototype, three gets of the singleton create one instance returned identically every time, three gets of the prototype create three distinct instances, both are supplied by constructor into the order service describing repository+audit-log, and an unknown bean name is rejected outright](images/java-di-wiring.svg)

## How Spring does it
<!-- bite: 79fea211-45ba-4473-a6f1-9c848c6839df -->

Spring is an **IoC container**: at startup it scans for classes annotated as components, instantiates them as **beans**, and wires each bean's dependencies by matching types:

```java
@Service                       // "manage this class as a bean"
@RequiredArgsConstructor       // Lombok generates a constructor for every `private final` field
public class SubscriptionService {
    private final Store store;             // Spring injects the registered Store bean
    private final CallbackService callbacks;
}
```

`@RequiredArgsConstructor` + `final` fields is the idiomatic modern pattern — it *is* constructor injection, with Lombok writing the constructor. Spring sees that constructor and calls it with the beans it manages. Component stereotypes (`@Component`, `@Service`, `@Repository`, `@Configuration`) all register a bean; `@Bean` methods register one explicitly. When two beans satisfy the same type, `@Qualifier` or `@Primary` disambiguates.

## How Spring does it: lifecycle, scope and the alternatives
<!-- bite: 2965804e-0a05-4570-8181-426c3e72edd0 -->

The container also owns each bean's **lifecycle** and **scope** (singleton by default — one shared instance — or `prototype`/`request`/`session`). Spring's whole framework, and everything in [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]], is built on this container.

Beyond Spring, the same idea appears as **CDI** (Jakarta EE / `@Inject`), **Guice** (Google's standalone injector), and **Dagger** (compile-time DI, popular on Android for zero reflection overhead) — but the concept is identical: declare dependencies, let a container supply them.

Everything in this bite is a labelled fragment: no Spring context was started on the authoring machine for this lesson. The mapping to the runs above is exact, though — the scanning container is `MiniContainerCheck`'s registry with annotations instead of method calls, singleton-by-default is its `registerSingleton`, and `@RequiredArgsConstructor` is Worked example 1's hand-written constructor, generated. The framework itself lives in [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]], where this concept is applied across a real service.

## Seen in the wild
<!-- bite: c914f263-6e67-4b14-b17b-dae93d332f63 -->

- direct-debit-sandbox — `@Service` + `@RequiredArgsConstructor` over `final` fields is the sandbox's real wiring shape, lifted into this lesson as the fragment above
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]] — DI applied across a real service, stereotype by stereotype

## The Java in this lesson
<!-- bite: 7a7c6fa6-0900-4ec1-a1ff-bda77eada52a -->

1. **Manual injection, run**: one `SubscriptionService` code body stored `SUB1` via `InMemoryStore` and `SUB2` via `FakeStore` (saves $1$ each, contents asserted in the output) — the constructor chooses nothing, the caller chooses everything. Setter injection measured beside it: fallback `false` before, `true` after.
2. **Mini container, run**: singleton `repository` — $3$ gets (two direct, one wiring), $1$ creation, identical instance; prototype `auditLog` — $3$ gets, $3$ creations, distinct instances; wired service printed `repository+audit-log`; unknown name rejected with `unknown bean: missing`.
3. **Spring's container (fragment)**: scan for stereotypes, instantiate beans, wire by type through the constructor `@RequiredArgsConstructor` generates; `@Bean` registers explicitly, `@Qualifier`/`@Primary` disambiguate, scope defaults to singleton — the same three behaviours the mini container ran, at framework scale, cross-linked rather than taught here.

## Common pitfalls and traps
<!-- bite: e7c1e794-abe2-4cc5-817d-f0fae8131300 -->

1. **`new` inside the class** — the service that constructs its own `InMemoryStore` cannot be given a fake, a database store or a shared instance; every test pays for the real collaborator.
2. **Field injection as the default** — `@Autowired` on a private field hides the dependency from the class's shape, forbids `final`, and makes the class unusable without reflection; the ten-parameter constructor smell is information field injection throws away.

## Common pitfalls and traps: continued
<!-- bite: e14725c1-c17f-4447-b321-10c548f8641b -->

3. **Setter injection for required dependencies** — a required collaborator delivered by setter can be forgotten, leaving a half-built object that fails later; required goes in the constructor, genuinely optional goes in the setter.
4. **Assuming the container reads your mind** — two beans of one type need `@Qualifier` or `@Primary`; without a rule the wiring is ambiguous and fails at startup, which is the container being honest.
5. **Rebuilding instead of sharing** — every `new Store()` is a separate store with separate state; the single-source-of-truth point is a scope decision (singleton), counted in Worked example 2, not a hope.

## Check your understanding
<!-- bite: 3a9249f4-634e-4412-b9a1-e766b8987a11 -->

Try each one before you open the answer.

1. <!-- q: mcq id="dd4cc2c5" -->
   A `SubscriptionService` field reads `private final Store store = new InMemoryStore();`. What does constructor injection change about that line?

   - [ ] Nothing — the field still builds the store
   - [x] The field is assigned from a constructor parameter, so the caller chooses which `Store` implementation is supplied
   - [ ] The field becomes a setter-injected field

   <details><summary>Answer</summary>

   The caller chooses. IoC flips who builds the dependency: the class declares the `Store` it needs and the constructor receives it, so the same service runs over `InMemoryStore` in production and `FakeStore` in a test — exactly Worked example 1's two `stored` lines, one service code body.

   </details>

2. <!-- q: exact id="fece471e" answer="1" -->
   In Worked example 2 the singleton `repository` is got twice directly and once more for wiring. Type how many times its factory ran in total.

   <details><summary>Answer</summary>

   $1$. One step at a time: the first get finds no cached instance, so the factory runs once and the result is cached; get two and the wiring get both return the cache — $\mathbf{1}$ creation for $3$ gets, `same instance=true`.

   </details>

3. <!-- q: gap id="55359c12" answers="singleton" -->
   A bean scope where every get returns the same shared instance, created once and cached by the container, is called ___ scope.

   <details><summary>Answer</summary>

   Singleton. The container caches the first creation and hands that identical object to every caller — Worked example 2's `repository` (`created=1`, `same instance=true`), and Spring's default for `@Service` beans.

   </details>

4. <!-- q: mcq id="8c93ed29" -->
   Why is field injection (`@Autowired private Store store;`) discouraged as the default style?

   - [ ] It is slower at runtime than constructor injection
   - [x] It hides the dependency, forbids `final`, and the class cannot be built with a plain `new` in a test
   - [ ] Spring does not support it

   <details><summary>Answer</summary>

   It hides the wiring. The field cannot be `final`, the constructor signature advertises nothing (a long constructor is the useful "does too much" smell), and without the container's reflection the field stays `null` — where Worked example 1's constructor-injected service needs nothing but `new SubscriptionService(fake)`.

   </details>

5. <!-- q: open id="5404b99b" -->
   Explain why Worked example 1's second service — the one over `FakeStore` — is the testability argument for DI made concrete, and what breaks if the service goes back to `new`-ing its store.

   <details><summary>Answer</summary>

   Model answer: the identical service code runs over a fake collaborator whose saves are countable (`saves=1`, `contents=[SUB2]`), so a test can drive and observe the service in isolation with no database — constructor injection is what admits the fake. If the service constructs `InMemoryStore` internally, the caller cannot substitute anything: tests are forced onto the real store, and swapping implementations means editing the service.

   </details>

6. <!-- q: exact id="741cc346" answer="3" -->
   After Worked example 2's wiring get for the prototype `auditLog`, type its total creation count.

   <details><summary>Answer</summary>

   $3$. One step at a time: two direct gets create two instances (prototype scope, factory per get); the wiring get creates a third; $2 + 1 = \mathbf{3}$ — `after wiring ... auditLog created=3`.

   </details>

## Check your understanding: worked problems
<!-- bite: 89d91d3f-3293-477d-a1e7-e0b4207337c1 -->

1. <!-- q: exact id="cc434c39" answer="5" -->
   A prototype bean is got $5$ times and never wired anywhere else. Type how many instances its factory creates.

   <details><summary>Answer</summary>

   $5$. One step at a time: prototype scope runs the factory on every get and caches nothing; $5$ gets $\times$ $1$ creation per get $= \mathbf{5}$ instances — the `auditLog` shape (`same instance=false`) with fresh numbers.

   </details>

2. <!-- q: exact id="72e33bce" answer="1" -->
   A singleton bean is got $7$ times across an application. Type how many instances its factory creates.

   <details><summary>Answer</summary>

   $1$. One step at a time: the first get creates and caches; the remaining $7 - 1 = 6$ gets return the cache untouched — $\mathbf{1}$ creation, the `repository` shape (`created=1`) with fresh numbers.

   </details>

3. <!-- q: mcq id="988eb059" -->
   Two beans both satisfy a service's declared `Store` type, and the container cannot choose. What does the lesson give for disambiguating?

   - [ ] Rename one bean's class
   - [x] `@Qualifier` or `@Primary` declares which bean the wiring takes
   - [ ] Switch the service to field injection

   <details><summary>Answer</summary>

   `@Qualifier` or `@Primary`. When two beans satisfy the same type those annotations declare the intended one; renaming or re-injecting by field changes nothing the container can match on, because the ambiguity is in the type, not the class name or the injection style.

   </details>

4. <!-- q: open id="2775a72e" -->
   A service needs a `Store` it cannot run without, and a callback `Fallback` it runs fine without. Assign each to an injection style and justify both choices in the lesson's terms.

   <details><summary>Answer</summary>

   Model answer: `Store` by constructor — required dependencies belong in the signature, the field stays `final`, and the object can never exist half-built. `Fallback` by setter — genuinely optional dependencies arrive after construction, as Worked example 1 measured (`false` before the setter, `true` after); a constructor parameter for something most callers omit would force a dummy argument on every construction.

   </details>

## Practice, not just theory
<!-- bite: 5c55f52f-e5ab-4364-b36b-3ad361fdefe2 -->

Everything above is vocabulary until you wire something yourself. In your own scratch folder:

## Practice, not just theory: continued
<!-- bite: 88c0b9d2-410b-4c5e-9804-b93bd9b065a9 -->

1. Extend `MiniContainerCheck` in your scratch folder: register a third bean as singleton and a fourth as prototype, get each a different number of times, and predict both `created=` counts on paper before running.
2. Write a `FallbackService` variant of Worked example 1 where the fallback, when present, is the store actually used for a second subscription — print which store received it.
3. Take the Spring fragment's `SubscriptionService` (`@Service` + `@RequiredArgsConstructor`, two `final` fields) and write the hand-written constructor Lombok would generate for it, labelled as your expansion, not a framework run.

**Done when** your predicted counts match your run exactly for both scopes, your fallback variant prints the receiving store's name, and your hand-written constructor takes both fields in declaration order — all compiled warning-free under `-Xlint:all`.

## Tradeoffs, limits and extensions
<!-- bite: 4483d9a9-cb2e-490b-8ca3-e95151f5f989 -->

Measured here, plain `javac` only: constructor and setter injection against real and fake stores (identical service code, `saves=1` each), and the container's three behaviours — singleton cached ($1$ creation, identical instance), prototype recreated ($3$ creations, distinct), unknown name rejected. Labelled fragments, never run: field injection by reflection, and every Spring spelling — stereotype scanning, `@Bean`, `@Qualifier`/`@Primary`, lifecycle and `request`/`session` scopes — because this lesson teaches the concept the sandbox's Spring code is built on, and the framework itself lives in [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]]. The alternatives keep the original's one-line verdicts: CDI (`@Inject`) is the Jakarta EE shape, Guice the standalone injector, Dagger the compile-time, reflection-free Android shape — same contract, different mechanism. The hand container's limits are its honesty: name-string keys instead of type matching, no lifecycle callbacks, no scoping beyond the two counted here.

## Before moving on
<!-- bite: fcf62563-55e5-4de7-a109-f83e9a8592c1 -->

Collaborators are now handed in, counted and cached — the service no longer builds its own store. One shape in the Spring fragment is still written by hand everywhere it appears: that constructor taking every `private final` field. In the sandbox it was Lombok's `@RequiredArgsConstructor` doing the writing, and the same tool writes the getters, setters, `equals` and builders this lesson's hand-written classes spelled out in full.

**Next:** [[languages/01-java/03-tooling/03-lombok-and-builders|03 — Lombok & Builders]] (section 03 — Tooling). The boilerplate this lesson just wrote by hand is the next lesson's raw material.

## Related
<!-- bite: 3e2a8ba1-876c-4925-a064-2cf29c02024e -->
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]] — DI applied across a real service
- [[languages/01-java/03-tooling/04-testing|Testing]] — injecting mocks is why DI makes code testable
- [[languages/01-java/01-language/03-oop|OOP]] — depending on interfaces, the abstraction DI exploits
- [[concepts/02-design-patterns/index|Design Patterns]] — DI vs the Factory/Service Locator patterns

## About this lesson
<!-- bite: 84066d81-141f-486d-b036-0a3e27f87aa4 -->

- **Source:** the payment sandbox uses Spring DI throughout (`@Service` + `@RequiredArgsConstructor` is real code — see [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]]); this file pulls the *concept* out from under the framework, since roadmap.sh lists it as its own topic and it's worth understanding independently of Spring. Project-grounded on the Spring side (the sandbox's wiring shape preserved exactly as a fragment); the manual-injection and mini-container programmes are labelled scratch programmes, not project code, and no project tree is claimed for section 03.
- **Run status — ran:** `ManualInjectionCheck.java` and `MiniContainerCheck.java`, each compiled warning-free with `javac -Xlint:all -d out <file>.java` and run as `java -cp out <Class>` (plain `javac` only, Temurin 21.0.13) — manual injection printed `stored SUB1 via InMemoryStore`, `stored SUB2 via FakeStore`, `saves=1` on both stores, fallback `false` then `true`; the mini container printed repository `created=1`/`same instance=true` across $3$ gets, auditLog `created=3`/`same instance=false`, wired `repository+audit-log`, unknown bean rejected. **Fragments, never run:** the two opening `SubscriptionService` fragments as printed in the original (their full forms are the run programmes), the field-injection spelling, and every Spring/CDI/Guice/Dagger spelling in "How Spring does it" — cross-linked to Spring Boot rather than taught here. The wiring picture's counts are asserted by `scripts/diagrams/java_course.py` from these runs.
- **Level:** Intermediate (concept under the framework). **Covers:** Inversion of Control, why bother (decoupling, testability, single source of truth), the three injection styles with constructor preferred, a hand-rolled container with singleton/prototype counts run for real, and Spring's IoC container as a labelled fragment — stereotypes, `@RequiredArgsConstructor`, `@Bean`, `@Qualifier`/`@Primary`, lifecycle and scope, with CDI, Guice and Dagger as the same contract in other mechanisms.
