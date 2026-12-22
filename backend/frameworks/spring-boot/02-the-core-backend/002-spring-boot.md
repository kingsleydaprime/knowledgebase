---
id: 68094549-5371-431b-879c-134b51480bc1
---

# Spring Boot & Scheduling

**A first Spring Boot server is a `@SpringBootApplication` class whose `main` starts the framework, plus your handler methods marked `@RestController`: Boot's embedded Tomcat listens, Spring MVC (model-view-controller, Spring's web layer) matches each request to a method, and Jackson, Spring's JSON library, writes whatever the method returns.**

## Before you start
<!-- bite: c284a276-2c1e-4dc1-bc79-b0d49781695d -->

You should be able to:

1. Have the `mama-put` project from [[backend/frameworks/spring-boot/01-getting-set-up/001-installing-and-setting-up-spring-boot|Installing and Setting Up Spring Boot]], run it with `./mvnw spring-boot:run`, and say why its 404 was a pass.
2. Read a Java class with a constructor and a `final` field. If records are new, [[languages/01-java/01-language/08-modern-java|Modern Java]] covers them; the first half is enough for now.
3. Explain what a request and a response are, in a sentence. If you can't yet, read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]] first.

After this lesson you will be able to:

1. Name the layers under every Boot web app (your controllers, Spring MVC (model-view-controller), Boot with its embedded Tomcat, the JVM (Java virtual machine)) and what each one does.
2. Write a controller method with `@RestController` and `@GetMapping`, and send back JSON (JavaScript object notation) from a Java record without touching JSON text.
3. Say what Boot answers for an unknown path and for a known path with the wrong method, before you customise either.
4. Explain why annotations alone do nothing, why constructor injection replaced `new` in this subject, and when work belongs on `@Async` or `@Scheduled` instead of the request thread.

## What a first Spring Boot server is
<!-- bite: 5e503f8f-0354-44eb-9965-54441bd35228 -->

In Installing and Setting Up Spring Boot we generated the `mama-put` project and watched its empty app answer 404. So what does Spring Boot actually do for you, and what does it take to make that project answer a request of your own? You write no server, no socket code and no JSON text. What you write is methods, and annotations that tell Boot which requests they answer.

In this lesson we write that first controller in the generated project, follow one request through the layers, meet dependency injection and the layered shape, and then keep the overview sections this slot arrived with — validation in preview, explicit statuses, header handling, interceptors, `@Async`, `@Scheduled` and a retry pattern — each of which gets its own lesson later in the subject. Scheduling is in the title because the sandbox material this lesson was merged from needed it from day one; Mama Put meets it properly in Background Jobs.

## What Spring Boot actually does
<!-- bite: 18df85c0-4626-4fb0-80aa-356dd86090c5 -->

Without a framework, standing up an HTTP service means writing your own server, manually wiring every class to every dependency it needs, and hand-rolling JSON parsing (JSON is JavaScript object notation, the text format every API here speaks). Spring Boot handles all of it — you annotate classes and it wires the object graph at startup:

```java
@SpringBootApplication
public class MamaPutApplication {

    public static void main(String[] args) {
        SpringApplication.run(MamaPutApplication.class, args);
    }
}
```

`SpringApplication.run()` scans the classpath for annotated classes, instantiates them, wires their dependencies, and — because the web starter is on the classpath — starts the embedded server listening on a port. Annotations are inert metadata by themselves — `@RestController`, `@Service`, `@RequestMapping` do nothing unless something (Spring's startup scan) reads and acts on them. Forget an annotation and Spring simply doesn't know the class exists. That sentence is the source of half of all beginner "why isn't my route working" bugs in Boot: nine times in ten the class was never picked up.

## The app we will build in this subject
<!-- bite: 731ef9b6-ba2c-457d-893c-5fd44069f939 -->

Every lesson in this subject adds to one app, so you never start from zero again.

Imagine a **Mama Put**: the woman by the roadside with the big pots, selling jollof, beans, plantain and stew. Her customers are now ordering on their phones, so she needs a backend. That backend is what we will build, and we will call it **Mama Put API** — while the project folder keeps the name `mama-put` from Installing and Setting Up Spring Boot.

By the last lesson it will show the menu, take orders and Paystack payments, keep only kitchen staff able to mark an order ready, store everything in PostgreSQL with Redis beside it, offer the same data over GraphQL and as an MCP server, and run as a deployed service with tests, logs and metrics. It is the same app the [[backend/frameworks/express/index|Express]], [[backend/frameworks/flask/index|Flask]] and [[backend/frameworks/fastapi/index|FastAPI]] subjects build, so you can put any lesson next to its twin and see what Java and this framework change. Today we just get the pot on the fire: a controller that answers, and an honest map of the machinery doing the answering.

## Think of it like this
<!-- bite: 29e5868e-c459-4f79-934a-3c90d8cc6201 -->

Think of Mama Put's stand. A customer walks up and says "one plate of jollof". Mama listens, picks the right pot, dishes the food and hands it over.

A Spring Boot server is Mama for the internet. A request comes in ("give me the menu"). Tomcat, the server Boot embeds, accepts it on its own thread, Spring MVC picks the method you wrote for that request, and your method hands back Java objects that Jackson turns into JSON.

**Where the picture stops working.** Mama serves one customer at a time; a Boot server serves many at once, one **thread** per request, which is a Java virtual machine (JVM) concept: a thread is a line of execution the JVM schedules, and your method runs start-to-finish on the one that took the request. Block that thread on a slow database call and it is busy for the whole call — there is no pausing it to serve someone else. Concurrency comes from having a pool of threads, which is the thread-per-request model the next lesson weighs against the reactive alternative. For the lifetime of most of this subject you will mostly write here, in your handler methods.

## Terms used in this lesson
<!-- bite: 2ddb77f2-7876-4a97-9960-62d94c865a6f -->

1. **Spring Boot**: This is the framework that starts the server, scans your classes, wires them together and applies defaults, so a web app is annotations plus methods instead of hand-written plumbing. It sits on the Spring Framework.
2. **Spring MVC**: This stands for **model-view-controller**, Spring's web layer, inherited from the older Spring Framework. Its DispatcherServlet receives every web request, finds the handler method, binds the request's pieces to method arguments, and writes the return value back out.
3. **Embedded Tomcat**: Tomcat is the servlet container — the server program that accepts HTTP connections and hands requests to Java web code — and *embedded* means the web starter brings it inside your app's own process and Boot starts and stops it with the app. There is no separate server to install.
4. **Controller, handler method**: A **controller** is a class marked `@RestController`; a **handler method** is one of its methods decorated with something like `@GetMapping("/menu")`: "when a request like this arrives, run this method."
5. **Annotation**: A label on a class or method, written `@Name`, that startup code reads later. An annotation changes nothing by itself; it is data for the framework to act on, which is why forgetting one fails silently.
6. **Bean**: A **bean** is an object Spring creates, wires and manages for you: your controllers, services and repositories are beans, built once at startup and shared, rather than objects your code news up itself.
7. **Jackson**: The JSON library Spring MVC uses by default. It turns a returned record or `Map` into JSON text and parses request bodies into Java objects, so your code never writes JSON by hand.

## Step 1: see the starter you already have
<!-- bite: d0dec2b5-a12b-46be-aa7f-f9cec923cbda -->

In Installing and Setting Up Spring Boot, Initializr put one dependency in `pom.xml`. Nothing is added in this lesson, which is itself a Boot lesson: the starter *is* the server. Open `pom.xml` and find:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-web</artifactId>
</dependency>
```

That one block, version managed by the parent, brings Spring MVC (above), the embedded Tomcat, and Jackson. Everything you will write today is ordinary Java classes on top of it. There is no `spring-boot:run` configuration to write and no server to configure: the Maven Spring Boot plugin knows that `MamaPutApplication.main` is the entry point, and running it is running the app.

## Step 2: four layers, one server
<!-- bite: 36fe91bb-c580-4bc8-aff7-67958ff43354 -->

Before the code, the picture, because Boot is also a stack, each layer made for one job:

![The stack under every Spring Boot web app, top to bottom: your controllers, then Spring MVC with its DispatcherServlet doing the routing and argument binding, then Spring Boot auto-configuration with the embedded Tomcat the web starter brings, then JVM threads, one per request at a time.](../../../images/sb1-four-layers.svg)

1. **Your controllers** are your classes: the menu, orders and payments handlers. This is where you will spend the subject.
2. **Spring MVC** receives each request through its DispatcherServlet, finds the handler method, fills its arguments from the path, query and body, calls it, and writes the return value — through Jackson — as the response.
3. **Spring Boot with embedded Tomcat** is underneath and started by `main`: auto-configuration creates the MVC machinery and the Tomcat server, and the same process serves the app. "Embedded" is the word to keep: the server is a library inside your jar, not a separate install.
4. **JVM threads** run it all: Tomcat takes requests from a thread pool, one thread per request in the MVC stack, and your methods run on those threads.

## Step 3: your first controller
<!-- bite: a66b79fb-8f3c-4769-ad31-927349582345 -->

In `src/main/java/com/mamaput/mamaput/`, beside `MamaPutApplication.java`, create `Dish.java` first — a Java **record**, an immutable bundle of named values that Jackson already knows how to write and read:

```java
package com.mamaput.mamaput;

public record Dish(long id, String name, int priceNaira, boolean available) {
}
```

Then `MenuController.java` in the same package:

```java
package com.mamaput.mamaput;

import java.util.List;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class MenuController {

    @GetMapping("/")
    public Map<String, String> openShop() {
        return Map.of("message", "Mama Put is open!");
    }

    @GetMapping("/menu")
    public List<Dish> listMenu() {
        return List.of(
                new Dish(1, "Jollof rice", 1500, true),
                new Dish(2, "Beans and plantain", 1200, true));
    }
}
```

Run it the way step 4 of the set-up lesson did:

```bash
./mvnw spring-boot:run
```

When it logs that Tomcat started on port 8080 and the application is up, open a second terminal:

```bash
curl http://localhost:8080/
# {"message":"Mama Put is open!"}

curl http://localhost:8080/menu
# [{"id":1,"name":"Jollof rice","priceNaira":1500,"available":true},{"id":2,"name":"Beans and plantain","priceNaira":1200,"available":true}]

curl -i http://localhost:8080/suya
# HTTP/1.1 404 ...
# (Boot's default error JSON, not a menu — nobody claimed /suya)
```

Before you run that last one, predict: what will Boot send back for a path you never wrote? Then run it. The `-i` flag shows the status line and headers too.

Notice what compiling alone would do: `./mvnw compile` builds the class files and exits, listening on nothing. The annotations only become behaviour when `main` runs and Boot's scan reads them — the build/start split from the set-up lesson, now with your own class on the scanned side of it.

Okay!!!!! The pot is on the fire.

## Seeing one request's trip
<!-- bite: 4f226962-f892-477b-b076-045b6104d5ed -->

Here's that trip as one picture, before we read the code line by line:

![One request, GET /menu: curl reaches the embedded Tomcat, the DispatcherServlet matches it to the menu controller method, Jackson writes the returned records as JSON back to curl; an unknown path is 404 and a known path with the wrong method is 405.](../../../images/sb1-request-path.svg)

1. **curl sends a request** to port 8080: method GET, path `/menu`.
2. **A pool thread in the embedded Tomcat receives it** and hands it to Spring MVC as a servlet request.
3. **The DispatcherServlet maps it** to a handler method by method and path. `GET /` doesn't match. `GET /menu` does.
4. **Your controller method runs** and returns records — no response object to fill in, no send step to forget.
5. **Jackson serialises the return value** — status 200, `Content-Type: application/json` — and the response goes back out through Tomcat to curl.

Try what you didn't write, to see the two free answers:

```bash
curl -i -X POST http://localhost:8080/
# HTTP/1.1 405 ...
```

You should get **405** for a path that exists with the wrong method, and **404** for a path that doesn't exist — Boot's default error JSON, because nobody has customised it yet. Both answers come from the mapping machinery, free. [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]] gives the 404 your own shape.

## Dependency injection
<!-- bite: 7bc4f76c-384f-4214-81b1-f0b8e0094127 -->

Without injection, a class constructs its own dependencies directly, coupling it to one concrete implementation and making it hard to test:

```java
public class MenuService {
    private final InMemoryMenuRepository repository = new InMemoryMenuRepository();  // hardcoded — can't substitute a test double
}
```

With dependency injection (DI), a class declares what it needs and Spring supplies it through the constructor:

```java
@Service
public class MenuService {
    private final MenuRepository repository;

    public MenuService(MenuRepository repository) {   // Spring calls this with the bean it manages
        this.repository = repository;
    }
}
```

Spring sees the single constructor and calls it with the beans it manages. Consequences: implementations become swappable (a test can construct the service with a fake repository), and `final` prevents any code from reassigning the dependency mid-lifetime — a class can't accidentally end up split across two different repository instances with diverging data.

That constructor is written out by hand all through this subject, on purpose. The sandbox code this lesson was merged from used Lombok's `@RequiredArgsConstructor`, which generates exactly that constructor from the `final` fields — one annotation fewer to type, and one layer of generation a learner cannot see through yet. When the wiring is understood, Lombok is a fine shortening; while it is being learned, the explicit constructor *is* the lesson. [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|Wiring Dependencies]] returns to what the container is doing for you here, and how a test hands over a fake instead.

## The layered architecture
<!-- bite: ae70f54c-7589-4c6d-9bd7-3af3f8621d5f -->

```text
HTTP request → Controller (headers/body in, calls the service)
             → Service (business logic: validate, decide, orchestrate)
             → Store/Repository (persistence)
             → (async) downstream effects — e.g. firing webhooks
```

Each layer talks only to the layer directly below it. The controller never touches the store; the store never knows HTTP exists. This isolation is what makes each layer independently testable and independently replaceable.

```java
@RestController
@RequestMapping("/menu")
public class MenuController {

    @GetMapping("/{dishId}")
    public Dish getDish(long dishId) { ... }   // the body, in full, is in Routing and structuring
}
```

`@RestController` = `@Controller` + automatic JSON serialization of return values (without it, Spring expects a view name for templating, not JSON). `@RequestMapping` scopes every method's path under a prefix; `@GetMapping("/menu")` maps one method to one route + verb. Routing does the whole menu this way, and [[backend/frameworks/spring-boot/02-the-core-backend/006-structuring-a-spring-boot-app|Structuring a Spring Boot App]] gives each layer its own class and package.

## Validation
<!-- bite: 2b3d9f79-5afc-44c9-8092-4bfd54fa8c4f -->

```java
public record NewDish(
        @NotBlank String name,          // not null, not empty, not whitespace-only
        @NotNull Integer priceNaira) {  // absence is visible as null, which a primitive would hide
}
```

`@Valid` on the controller parameter triggers the check before the method body runs:

```java
@PostMapping
public Dish add(@Valid @RequestBody NewDish input) { ... }
```

Without `@Valid`, the annotations on the input type are inert — the same silent-nothing as a forgotten stereotype annotation, one level down. A failed check short-circuits into a `400 Bad Request` — see the header-handling section below for when you'd rather intercept that manually. This subject's own validation lessons, [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1]] and [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|Input Validation 2]], model what "good input" means for Mama Put properly; here it is a preview of the mechanism, not the policy.

## ResponseEntity and explicit status codes
<!-- bite: 2a20a5f3-b693-4457-8a2d-1f18d0a60abf -->

A plain return type (`Dish`, a list) always serializes with `200 OK`. `ResponseEntity<?>` gives explicit control over status code, body, and headers when different outcomes need different HTTP codes:

```java
@PostMapping
public ResponseEntity<Dish> addDish(@RequestBody NewDish input) {
    Dish dish = menuService.add(input);
    return ResponseEntity.status(201)
            .header("Location", "/menu/" + dish.id())
            .body(dish);
}
```

`ResponseEntity.status(201).header(...).body(dish)` is one fluent sentence: the status you chose, a header clients rely on, and the body. Use `ResponseEntity` when status codes genuinely branch — creation is 201, deletion is 204 — and return the object directly when every path is `200 OK`. Routing uses both shapes for real, on every menu route.

## Manual vs automatic header validation
<!-- bite: 95827995-ed3b-4749-ad43-4922b5157e73 -->

```java
@RequestHeader("X-Request-Id") String requestId                          // strict: Spring 400s automatically if missing
@RequestHeader(value = "X-Request-Id", required = false) String requestId  // lenient: id is null, you decide the response
```

The lenient form lets you return a structured error body with your own error code instead of Spring's generic 400 — useful when a missing auth header should read as `401`, not `400`, which Spring's automatic strict-header rejection can't express. Which form a header gets is a small decision with a visible consequence, so make it on purpose and the same way everywhere: this subject's later lessons state each header's form when they introduce it.

## HandlerInterceptor — a gate before every controller
<!-- bite: 037688d1-2222-4f1a-8573-84735051e765 -->

An interceptor runs before any matching controller method executes. Returning `false` from `preHandle()` stops the request there — the controller body never runs:

```java
@Component
public class KitchenOnlyInterceptor implements HandlerInterceptor {

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) throws Exception {
        if (!"jollof123".equals(request.getHeader("X-Staff-Key"))) {
            response.setStatus(HttpServletResponse.SC_UNAUTHORIZED);  // 401, in this subject's problem shape
            objectMapper.writeValue(response.getWriter(), problemBody);
            return false;
        }
        return true;
    }
}
```

Registered with path exclusions for public routes:

```java
@Override
public void addInterceptors(InterceptorRegistry registry) {
    registry.addInterceptor(kitchenOnlyInterceptor)
            .addPathPatterns("/menu/**", "/orders/**")
            .excludePathPatterns("/menu");   // reads stay public; the write check sorts methods itself
}
```

The pattern is worth one caution in Boot 3.x: interceptor path patterns are matched by Spring's `PathPattern` parser, where `/**` at the end means that path and everything under it, so `/menu/**` covers `/menu` itself and `/menu/2` — one pattern, no bare-path twin needed, unlike the older Ant-style matching the sandbox was written against. [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]] builds this interceptor and the filter outside it in full, against the real menu routes.

## @Async — offloading work from the request thread
<!-- bite: b12ff08f-8491-439a-a286-f3591a5ea230 -->

A caller shouldn't block on slow downstream work (e.g. firing a webhook) that doesn't affect the HTTP response:

```java
@Async("callbackExecutor")
public void fireCallbacks(OrderRecord order) {
    // slow downstream work on a background thread
}
```

`@Async` tells Spring to run the method on a background thread pool and return immediately — configured with the same `corePoolSize`/`maxPoolSize`/`queueCapacity` knobs covered in [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]], and switched on with `@EnableAsync` on a configuration class (without it, `@Async` is inert: another annotation that silently does nothing). **Gotcha**: `@Async` only takes effect when the method is called from **outside** the declaring class. Spring implements it via a runtime proxy; an internal call (`this.fireCallbacks(order)`) bypasses the proxy entirely and runs synchronously with no warning. Background Jobs, later in the subject, is where Mama Put's own off-request work lives; this section is the mechanism it will not use.

## @Scheduled — periodic background tasks
<!-- bite: f171328a-cd9b-4a18-9b1b-1e884ad52b78 -->

```java
@SpringBootApplication
@EnableScheduling   // without this, every @Scheduled method in the app is silently ignored — no error
public class MamaPutApplication { ... }
```

```java
@Service
public class RetryScheduler {

    @Scheduled(fixedDelay = 30_000)   // 30_000 — underscore digit separators, purely a readability feature
    public void processRetries() { ... }
}
```

The annotated class must itself be a Spring-managed bean (`@Component`/`@Service`) for the schedule to register.

**`fixedDelay` vs `fixedRate`**: `fixedDelay` waits N ms *after the previous run finishes* before starting again — runs never overlap or pile up, correct for anything where concurrent runs would conflict (like a retry pass). `fixedRate` starts a new run every N ms *regardless of how long the previous run took* — if a run overruns the interval, Spring queues the next one to start immediately after, which can pile up under sustained slowness. Use `fixedDelay` for polling/retry/cleanup jobs that need a cooldown; `fixedRate` for time-sensitive heartbeats where cadence matters more than run duration.

## A retry state machine, as a general pattern
<!-- bite: e13db90a-11a8-46bf-8c53-30f892733227 -->

A failed operation isn't always left at a bare `FAILED` — a proper retry loop needs states beyond success/failure:

| Status | Meaning |
|---|---|
| `PROCESSING` | Initial state, result not yet known |
| `SUCCESS` | Terminal — succeeded |
| `FAILED` | Failed, eligible for another retry attempt |
| `RETRYING` | A retry attempt is currently in flight — blocks a concurrent manual retry |
| `EXHAUSTED` | Terminal — all attempts used, will never be retried again |

The `RETRYING` state exists specifically to close a race condition: without it, a scheduled retry firing at the same moment as a manual retry trigger produces two concurrent attempts for the same operation. `EXHAUSTED` is redundant for a filter query (`status = FAILED AND attempts < max` already excludes it) but essential for a human — or another engineer — reading a record and immediately knowing it's permanently done, rather than back-computing that from a field comparison. This is a reusable shape for **any** retry-with-limit system, not specific to payments: Mama Put's webhook deliveries and background jobs re-derive the same states in their own lessons, because the race it closes is the same race.

## The Java in this lesson
<!-- bite: dc048314-ce01-4137-9c31-7724406a1ae1 -->

1. **`@SpringBootApplication` on the class**: An annotation is metadata the framework reads at startup. Nothing in the annotation itself runs code; `SpringApplication.run` is the code that reads it.
2. **`public record Dish(long id, String name, int priceNaira, boolean available)`**: A **record** is Java's immutable data bundle: its components become fields, accessors (`dish.id()`), equality and a readable `toString` for free. Jackson serializes a record by its component names, which is why the JSON says `priceNaira`.
3. **`Map.of("message", "Mama Put is open!")`**: `Map.of` builds an immutable map from key-value pairs. Returning it from a `@RestController` method is the whole response: Spring MVC writes it as JSON with status 200.
4. **`List.of(new Dish(...), new Dish(...))`**: An immutable list built inline. Fine for a first answer that forgets nothing; the next lessons need a list that can change, and say so when they swap it.
5. **`private final MenuRepository repository` with an explicit constructor**: `final` means the reference is set once, in the constructor, and never reassigned. Spring calls that constructor — the injection — because it is the class's only constructor.
6. **`@Override` and `implements HandlerInterceptor`**: `implements` says the class promises an interface's methods; `@Override` asks the compiler to check that the method above really is one of them, so a mistyped signature is a build error, not a silent non-override.

## Common pitfalls
<!-- bite: 6e492270-88c6-4873-b940-4734913c7af7 -->

1. **Running the classes instead of the app.** `./mvnw compile` listening on nothing is not a bug: compiling builds class files, and `main` — run by `spring-boot:run` now, by the packaged jar later — is what starts Boot and Tomcat.
2. **Forgetting the stereotype annotation.** No `@RestController` on the class, no bean, and no route: requests to its paths answer 404 with no error anywhere, because to Spring the class does not exist.
3. **Expecting `./mvnw spring-boot:run` to appear in `pom.xml`.** It is the Boot plugin bound by the parent declaration. Nothing to add, and nothing to configure, for the run-the-app verb.
4. **Hand-writing JSON text.** Returning a `String` built by hand loses the content type and the escaping Jackson does for a returned value. Return the record or the map.
5. **Assuming the 404 and 405 answers are yours.** Until Middleware gives them a shape, they are Boot's default error JSON — fine to learn from, not fine to ship as the API's dialect.
6. **Defining dependencies inside the class.** `= new InMemoryMenuRepository()` as a field initializer makes the class untestable with a fake and is exactly what the explicit-constructor section above replaces.
7. **Leaving `@Async` or `@Scheduled` switched off.** Without `@EnableAsync` or `@EnableScheduling` on a configuration class, those annotations are inert and nothing complains. If the background work "never runs", check the switch first.

## Check your understanding
<!-- bite: ca4dd29d-1bec-4f95-bf19-b368d970700b -->

Try each one before you open the answer.

1. <!-- q: mcq id="176dd6d9" -->
   `MenuController` loses its `@RestController` annotation, everything else unchanged, and the app still starts. What happens to `GET /menu`?

   - [x] It answers 404: the class was never scanned into a bean, so no handler claims the path, and nothing logs an error about it
   - [ ] Spring refuses to start and names the missing annotation
   - [ ] It still works, because `@GetMapping` alone registers the route
   - [ ] It answers with an HTML view name instead of JSON

   <details><summary>Answer</summary>

   Annotations are inert metadata until startup reads them, and the scan only picks up bean stereotypes. No bean, no mapping, no handler — a 404 with no complaint. Nine times in ten, a missing Boot route is a missing annotation, not a wrong path.

   </details>

2. <!-- q: mcq id="9c0d13fd" -->
   The app has only `GET /` and `GET /menu`. A request for `POST /menu` arrives. What does the client get?

   - [x] 405 Method Not Allowed: the path exists, but no handler accepts POST for it
   - [ ] 200 with the menu
   - [ ] 404 Not Found, because there is no POST route
   - [ ] Nothing; the request hangs until a handler returns

   <details><summary>Answer</summary>

   The DispatcherServlet found the path but not the method, so Spring MVC answers 405. A path matching nothing at all (`GET /suya`) gets Boot's default 404 instead. Both come from the mapping machinery, free — and both are on this batch's live-check list to re-confirm against the pinned Boot line, since neither was run here.

   </details>

3. <!-- q: exact id="8aedc699" answer="8080" -->
   The generated app, and step 3's controller, listen on which port by default?

   <details><summary>Answer</summary>

   `8080`, Spring Boot's default server port, which is the port in every `curl` in this lesson. It is one property (`server.port`) away when a later lesson needs a different one.

   </details>

4. <!-- q: mcq id="5921362b" -->
   `Dish` is `record Dish(long id, String name, int priceNaira, boolean available)`. What does Jackson write for the price field?

   - [x] `"priceNaira"`, the record component's name, unchanged
   - [ ] `"price_naira"`, converted to snake case for JSON
   - [ ] `"PriceNaira"`, capitalized like a getter
   - [ ] Nothing; records are not serializable without a separate data object

   <details><summary>Answer</summary>

   Jackson serializes record components by name. The field you want in JSON is the field you declare in Java, which is why this subject's records are named in the API's dialect from the start.

   </details>

5. <!-- q: gap id="d69b75c1" answers="Get" -->
   `@___Mapping("/menu")` maps a GET request for `/menu` to the method below it.

   <details><summary>Answer</summary>

   `@GetMapping("/menu")`. The mapping annotation names the HTTP method and the path together; its siblings `@PostMapping`, `@PatchMapping` and `@DeleteMapping` are Routing's vocabulary.

   </details>

6. <!-- q: open id="8037f184" -->
   You run `./mvnw compile` and nothing listens, then `./mvnw spring-boot:run` and it does. What is each command actually doing?

   <details><summary>Answer</summary>

   Compile builds `target/classes` and exits — class files on disk, no process. `spring-boot:run` invokes `MamaPutApplication.main` through the Boot plugin, and `SpringApplication.run` is what performs the scan, the wiring and the embedded Tomcat start. Building and running are different verbs with different outputs, in Java as in every framework in this vault.

   </details>

7. <!-- q: mcq id="47bd25b7" -->
   Why does this subject write constructors out longhand instead of using Lombok's `@RequiredArgsConstructor`?

   - [x] So the injection is visible: the constructor is the exact code Spring calls, and a learner can see what the container does before anything generates it for them
   - [ ] Lombok cannot generate a constructor for a `final` field
   - [ ] Spring refuses to inject into Lombok-generated constructors
   - [ ] Records make Lombok stop working entirely

   <details><summary>Answer</summary>

   `@RequiredArgsConstructor` generates precisely the constructor this lesson writes by hand, from the `final` fields. There is no technical block; the choice is pedagogical — name the mechanism first, shorten it later if you like — and [[languages/01-java/03-tooling/03-lombok-and-builders|Lombok & the Builder Pattern]] covers the annotation itself.

   </details>

8. <!-- q: open id="c5b9187e" -->
   `@Async fireCallbacks(...)` is called from another method in the same class as `this.fireCallbacks(...)`, and it runs slowly on the request thread with no error. Why?

   <details><summary>Answer</summary>

   `@Async` works through a proxy wrapped around the bean: calls arriving from outside pass through the proxy and are offloaded, calls from inside the class itself go straight to the method and bypass it. The fix is architectural — call it from another bean, or don't rely on the annotation for that path. (And both forms need `@EnableAsync` somewhere, or nothing offloads at all.)

   </details>

9. <!-- q: exact id="cad8eb84" answer="30000" -->
   `@Scheduled(fixedDelay = 30_000)` — how many milliseconds pass between the end of one run and the start of the next, and what is the number without its separators?

   <details><summary>Answer</summary>

   `30000`: thirty seconds, with underscores as readability separators that change nothing. `fixedDelay` counts from the *end* of the previous run, which is the whole difference from `fixedRate`.

   </details>

10. <!-- q: mcq id="4bcd41b6" -->
    What does `@RestController` add over a plain `@Controller`?

    - [x] Automatic JSON serialization of return values, so a returned record or map *is* the response body
    - [ ] An embedded web server, where `@Controller` needs an external one
    - [ ] Dependency injection, where `@Controller` classes must `new` their collaborators
    - [ ] Nothing; the two annotations are aliases

    <details><summary>Answer</summary>

    `@RestController` is `@Controller` plus response-body semantics: return values are written as the body (JSON by default) instead of being treated as view names for a template engine. Boot decides the rest from the classpath either way.

    </details>

## Practice
<!-- bite: 9b9d2d24-4239-4ee1-8f94-e619e25947ed -->

Add two routes to `MenuController`, in the same `@RestController` class:

1. `GET /hours` returns a map with `opens` set to `"07:00"` and `closes` set to `"21:00"`.
2. `GET /health` returns a map with `status` set to `"ok"`. Real servers have a route like this so other programs can check the app is alive. Production lessons later replace it with Boot's own health plumbing, properly.

**Done when** `curl` against both shows JSON with status 200, and `curl -i http://localhost:8080/hourz` still shows Boot's default 404.

## Your project so far
<!-- bite: 459d3d91-4a1e-4e89-85dc-d03e46c613ab -->

```text
mama-put/
├── pom.xml            ← the Boot parent, java.version 21, the web starter
├── mvnw               ← the Maven wrapper script (mvnw.cmd on Windows)
├── src/
│   ├── main/
│   │   ├── java/com/mamaput/mamaput/
│   │   │   ├── MamaPutApplication.java   ← @SpringBootApplication; main runs Boot
│   │   │   ├── MenuController.java       ← @RestController: GET / and GET /menu
│   │   │   └── Dish.java                 ← the record both routes speak
│   │   └── resources/
│   │       └── application.properties    ← spring.application.name=mama-put
│   └── test/
│       └── java/com/mamaput/mamaput/
│           └── MamaPutApplicationTests.java  ← the generated context test (Practice adds /hours and /health to the controller)
└── target/            ← build output from ./mvnw runs (never commit)
```

## Before moving on
<!-- bite: 704188d0-815f-4c2c-afe3-de38715676e4 -->

You have a Boot server: a generated `main` that starts the framework and its embedded Tomcat, a `@RestController` whose methods return records Jackson writes as JSON, and a clear map of the four layers underneath. You also know the three habits this subject keeps from the sandbox sections above: declare dependencies in the constructor, keep HTTP out of the layers below the controller, and make statuses explicit with `ResponseEntity` where they branch.

Right now the menu is two records written straight into a method, and a client can only read it. A real menu needs one dish by its ID, new dishes, changes and removals — and each of those is read from a different place in the request. Before that, one choice is worth making consciously, because Boot makes it for you by default: which web stack is actually running under you.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/003-web-frameworks|Web Frameworks]]. Spring MVC on embedded Tomcat with a thread per request, or reactive WebFlux on an event loop — what each costs, what virtual threads change about the answer, and the one property that makes this subject's choice explicit.

## Related
<!-- bite: 4eb20528-f5ae-4bd5-a9ae-e9711f771afc -->

- [[backend/frameworks/spring-boot/01-getting-set-up/001-installing-and-setting-up-spring-boot|Previous: Installing and Setting Up Spring Boot]]
- [[backend/frameworks/spring-boot/02-the-core-backend/003-web-frameworks|Next: Web Frameworks]]
- [[languages/01-java/03-tooling/02-dependency-injection|Dependency Injection]] — the container concept, pulled out from under the framework
- [[languages/01-java/03-tooling/03-lombok-and-builders|Lombok & the Builder Pattern]] — `@RequiredArgsConstructor` and DI
- [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] — the thread pool sizing behind `@Async`
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-design-and-documentation|API Design & Documentation]] — config-resolution and validation patterns that build on this layering

## Seen in the wild
<!-- bite: 01df8e5b-0a5e-4129-b172-d0166e1b9db4 -->
- direct-debit-sandbox — Spring Boot on a real payments domain
- its interview notes — the same material as questions

## About this lesson
<!-- bite: 0ba99a11-57e4-49a1-9270-89831bfc5762 -->

- **Not run yet:** brought to the standard on 2026-12-14 (question line, "What a first Spring Boot server is" bite, pictures, tagged quiz, named lesson links; all twelve overview sections and their bite ids kept, bodies lightly trimmed and corrected where the sandbox code had dated — the interceptor example now answers 401 in this subject's shape instead of the sandbox's 200-with-a-code, the interceptor pattern note reflects the Boot 3.x path parser, and `@Async` now says `@EnableAsync` is required). Compiled while writing against hand-written Spring stubs with the local Java 21: the controller and record above, and every class in the lessons through Structuring a Spring Boot App, type-check; the service rules (price times quantity, the unavailable and bad-quantity refusals) also ran in a scratch harness. No Maven, Spring jars or network were available, so `./mvnw spring-boot:run`, the 404/405 claims and every printed response here are on this batch's live-check list, not observations.
- **Level:** Beginner → Intermediate. Lesson 02 of the [[backend/frameworks/spring-boot/index|Spring Boot]] subject. Covers the four layers under a Boot web app, the first `@RestController`, returning records as JSON, Boot's free 404 and 405, constructor injection without Lombok, and the kept sandbox overview: layering, validation in preview, `ResponseEntity`, header forms, interceptors, `@Async`, `@Scheduled` and the retry state machine. The setup moved to Installing and Setting Up Spring Boot.
- **Written:** 2026-12-14, from the overview note that sat in this slot (merged originally from a payments sandbox's Spring notes). *Source: the kept sections above, retold against the Mama Put project this subject builds.*
