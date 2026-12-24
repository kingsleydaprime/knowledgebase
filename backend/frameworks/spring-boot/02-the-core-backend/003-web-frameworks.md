---
id: 06d828a5-52c0-4354-bfa6-3d0e225dcccb
---

# Web Frameworks

**The web-framework choice in Spring is mostly one decision — blocking thread-per-request (Spring MVC) or non-blocking event loop (Spring WebFlux) — and Boot makes it from the starter on your classpath.**

## Before you start
<!-- bite: 895c2d23-140f-4789-9032-2a6bf769bf50 -->

You should have the running controller from [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot & Scheduling]], and be able to name its four layers.

After this lesson you will be able to:

1. Say which starter decides between Spring MVC (model-view-controller, the blocking stack) and WebFlux (the reactive one), and show the property that makes the servlet choice explicit.
2. Explain thread-per-request against the event-loop model, and what virtual threads do and do not change.
3. Place Spring Boot among Quarkus, Micronaut, Javalin, Play and Vert.x by what each optimizes for.
4. Defend the MVC choice for Mama Put in one paragraph a reviewer would accept.

## What the choice actually is
<!-- bite: 202ee497-e74a-4177-bd75-9772e6c273d0 -->

Our first controller answers on embedded Tomcat without you ever choosing a server. But Boot can run two very different web stacks, and other Java frameworks make the same choice other ways. So which stack is Mama Put actually on, what did that choice cost, and when would the neighbours win? With `spring-boot-starter-web`, Boot starts an embedded Tomcat and the DispatcherServlet from the previous lesson runs: every request gets a thread, your method blocks freely on the database, and the thread is busy until the answer is written. With `spring-boot-starter-webflux` instead, Boot starts a Netty server (a non-blocking network library) and your handlers run on a small set of event-loop threads that must never block, so the database driver itself must be non-blocking too.

This subject builds on **Spring MVC**, decided aloud here: Mama Put's data layer will be blocking JDBC (Java database connectivity, the standard Java database application programming interface (API)) and JPA (Java persistence API, the standard Java object-to-table mapping) on ordinary threads, which is the combination MVC was designed for, and thread-per-request code is the easier model to learn tracing, testing and debugging in. WebFlux is named, compared, and left installed-never — the same posture the Flask subject takes toward async views.

## Terms used in this lesson
<!-- bite: b9168420-1798-466f-aed8-56fef784d58a -->

1. **Spring MVC**: This stands for **model-view-controller**, Spring's original web layer: a DispatcherServlet, handler methods, and a thread per request. It is the stack `spring-boot-starter-webmvc` brings.
2. **Spring WebFlux**: Spring's reactive web stack, built on Project Reactor. Handlers typically return `Mono` or `Flux` — types meaning "zero or one result, eventually" and "a stream of results" — and run on an event loop.
3. **Event loop**: A single thread (or a few) that waits for work, runs one piece at a time, and never blocks: while one request waits on the network, the loop serves another. The cost is that blocking work anywhere on the loop stalls everything behind it.
4. **Servlet container**: The server program that accepts HTTP (hypertext transfer protocol) connections and hands requests to Java web code by the servlet standard. Tomcat is the one embedded here.
5. **Blocking**: Code that stops and waits — on a database answer, a network reply — holding its thread the whole time. Blocking is simple to reason about and expensive in threads.
6. **Virtual threads**: Cheap threads the JVM (Java virtual machine) schedules itself, introduced in Java 21: a platform thread can park a virtual thread while it waits, so blocking code can run at event-loop concurrency without being rewritten. They are switched on for a server in Boot, not automatic — step 2 does it by hand.
7. **Native image**: A standalone machine-code binary compiled ahead of time, skipping the JVM warm-up. GraalVM native image is the technology several alternatives below are built around.

## Seeing the two stacks
<!-- bite: ead2d4db-4d53-4c26-9330-e8f998abb7c4 -->

The choice as one picture: which starter is present decides which server starts, and the server decides how your code may behave.

![Two web stacks a Spring Boot app can run: Spring MVC, where the embedded Tomcat gives every request its own thread and blocking code is the norm, and Spring WebFlux, where a Netty event loop carries many requests on few threads and the code must not block.](../../../images/sb1-mvc-vs-webflux.svg)

Notice the annotations look the same in both stacks — `@RestController`, `@GetMapping` — which is precisely why the choice hides in the classpath. What differs underneath is the server, the threading model, and whether your database calls may block. This subject never pays the WebFlux rewrite cost, so it never earns the WebFlux benefit either; step 2 takes the cheaper virtual-threads middle path instead.

## Step 1: make the servlet choice explicit
<!-- bite: 29476ea5-3656-4463-9a41-4cf8f42ffa5e -->

Boot's default is already this subject's choice — web starter present, servlet stack — but a default you cannot see is a decision you did not make. In `src/main/resources/application.properties`, beside the generated `spring.application.name=mama-put`, add:

```properties
spring.main.web-application-type=servlet
```

That property names the three things Boot will select between: `servlet` (MVC on an embedded servlet container), `reactive` (WebFlux on Netty) and `none` (no web server at all, a plain context — the shape the app would have had with neither starter). With the property written, Boot no longer has to infer the stack from the classpath. It still must agree with the starter: `servlet` beside `spring-boot-starter-webflux` would be a contradiction Boot refuses, which is the point of writing it down.

Run `./mvnw spring-boot:run` and read the startup log like a checklist before you curl anything:

```text
Tomcat started on port 8080 (http) with context path '/'
Started MamaPutApplication in ... seconds
```

The first line is the embedded server reporting for duty, the second is Boot saying the context is up. (The DispatcherServlet looking itself up in the same log is Spring MVC announcing it is the stack answering.) Then the step-3 curls from the previous lesson should still answer exactly as before.

**Done when** the property is in `application.properties`, the log shows Tomcat on 8080, and `curl http://localhost:8080/menu` answers the same JSON (JavaScript object notation) as before.

## Step 2: try virtual threads, then put them back
<!-- bite: 48056a4a-1b80-4ad5-80f8-5eb9f7321d11 -->

Java 21's virtual threads are the one modern change to the thread-per-request story, and they do **not** arrive "without a code change". The code is unchanged, but Boot must be told, with one property, to serve requests on virtual threads instead of platform threads from the pool:

```properties
spring.threads.virtual.enabled=true
```

Add that line, restart, and run the menu curls again. They should answer the same JSON — that sameness is the feature: your blocking methods did not change, only which kind of thread carried them. Now a blocking database call parks a cheap virtual thread instead of occupying an expensive platform thread, so far more requests can be in flight than pool threads would allow.

Then remove the line again. This subject's baseline stays platform threads, for one honest reason: every later lesson's numbers — pool sizes, timeouts, the load tests — are written against the plain model, and a reader comparing their run to the lesson's should not have an invisible executor change in the middle. Virtual threads are the named upgrade when a Mama Put deployment actually measures thread starvation; [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|Virtual Threads]] goes into what they are.

**Done when** the app restarted with the property, `curl http://localhost:8080/menu` answered the same JSON, and the property is removed again, leaving only the explicit `servlet` choice from step 1.

## The landscape
<!-- bite: 75b6f4b5-44fc-4e9c-bb81-f04ff4551eab -->

| Framework | Optimizes for | Character |
|---|---|---|
| **Spring / Spring Boot** | ecosystem breadth, convention-over-configuration | The default. Enormous ecosystem (Data, Security, Cloud), huge hiring pool, "batteries included." Heavier startup and memory than the compile-time frameworks — by seconds and hundreds of megabytes on a cold start, varying with the machine. What the sandbox used, and what this subject uses. |
| **Quarkus** | cloud-native, fast startup, low memory | Built for containers/serverless. Ahead-of-time compilation and first-class **GraalVM native image** support slash startup and memory, at the cost of some runtime dynamism — "millisecond startup" claims belong to the native-image builds on warm hardware, not to every Quarkus app. |
| **Micronaut** | compile-time dependency injection (DI), fast startup | Does dependency injection and AOP (aspect-oriented programming, cross-cutting behaviour woven around methods) at **compile time** (no runtime reflection), so startup is fast and it's GraalVM-friendly — a direct reaction to Spring's reflection-heavy startup. |
| **Javalin** | simplicity, minimalism | A thin, unopinionated layer over Jetty. Explicit route handlers, no annotation magic — reach for it when Spring is overkill. |
| **Play** | reactive, stateless, JVM-polyglot | Reactive and non-blocking by design, Scala roots, popular for high-concurrency real-time apps. |
| **Helidon / Vert.x** | reactive, low-level control | Vert.x is an event-loop toolkit (Node-like) for maximum-throughput non-blocking services. |

## What actually drives the choice
<!-- bite: 2b0f72fd-5476-43e4-b77a-a68429b08917 -->

- **Startup time & memory** — the axis most alternatives compete on. Spring Boot's reflection-based startup costs seconds and (typically) hundreds of MB to warm up; Quarkus/Micronaut do work at compile time to slash both, which matters enormously for serverless (cold starts) and dense container deployments. **GraalVM native image** compiles a JVM app to a standalone native binary with near-instant startup and low memory — the headline reason Quarkus/Micronaut exist, and a claim with warm-hardware and workload caveats attached, not a law.
- **Blocking vs reactive** — Spring MVC is thread-per-request and blocking (simple to reason about); Spring WebFlux, Play, and Vert.x are reactive/non-blocking (scale to high concurrency on few threads, harder to write and debug). **Virtual threads ([[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|Virtual Threads]]) change this calculus** — they give blocking-style code much of reactive-style scaling, which undercuts much of the reason to adopt a reactive framework purely for IO concurrency. The correction to the index's phrasing: the *code* needs no change, but the feature needs the `spring.threads.virtual.enabled=true` property (step 2), and it does nothing for CPU-bound work or for a database driver that is slow for its own reasons.
- **Ecosystem vs footprint** — Spring's gravity is its ecosystem and hiring pool; you trade startup/memory for that. For most business backends, Spring Boot remains the pragmatic default precisely because everything integrates and everyone knows it.

## Why Spring Boot was right for the sandbox
<!-- bite: 6c027ad0-9300-4344-b29a-097b9300ee3e -->

The payment sandbox needed validation, JSON binding, DI, scheduling, and auto-generated OpenAPI docs — all things Spring Boot provides out of the box with one starter dependency each. Startup time and native-image footprint were irrelevant for a sandbox service. The alternatives above win on *deployment density and cold-start latency*, which a long-running internal sandbox doesn't optimize for — so the "heavy but complete" framework was the correct call, the same kind of fit-the-tool-to-the-workload reasoning as the [[languages/01-java/04-persistence/02-orm-jpa-hibernate|JDBC-over-ORM]] decision.

Mama Put inherits the same reasoning, with the workload named: a long-running restaurant API whose costs are database calls and Paystack round-trips, not cold starts. Nobody is billed per millisecond of boot; somebody is billed when the lunch queue stalls behind a blocked thread, which is a pool-sizing and query problem, not a framework-identity problem. Spring MVC thread-per-request, with virtual threads as the measured upgrade, is the fit.

## The Java in this lesson
<!-- bite: 77103ac9-7202-45da-b0f4-3aa36988677a -->

1. **`spring.main.web-application-type=servlet`**: A Boot property is a key-value line in `application.properties`. This one is an enum value in words — `servlet`, `reactive` or `none` — chosen against the starters on the classpath.
2. **`spring.threads.virtual.enabled=true`**: A boolean property. Boot reads it at startup and, when true, configures the embedded server to run request handling on virtual threads. Nothing in your code references it.
3. **The startup log**: `Tomcat started on port 8080` is a log line from the embedded server, and `Started MamaPutApplication in ... seconds` from Boot itself. Reading your own stack's announcement in the log is a real debugging skill in this framework family.

## Common pitfalls
<!-- bite: 70000a90-576f-42c5-bad5-bfc4798f79f7 -->

1. **Swapping the starter and expecting the same app.** `spring-boot-starter-webflux` in place of the web starter changes the server, the threading model and which database drivers may be used — under the same annotations. Half a swap produces a Boot that refuses to start or, worse, starts reactive over blocking calls.
2. **Expecting virtual threads for free.** The code needs no change, but the property does: without `spring.threads.virtual.enabled=true`, Java 21's virtual threads sit unused by the server and every measurement stays platform-thread-shaped.
3. **Crediting virtual threads for CPU work.** Parking helps while a thread *waits*. A request computing for two seconds occupies its carrier either way; virtual threads multiply waiting, not cores.
4. **Believing native-image startup numbers as constants.** "Millisecond startup" describes particular builds on particular hardware. Judge Quarkus or Micronaut on a startup measured for your workload, not on a keynote.
5. **Treating the explicit-stack property as decoration.** `spring.main.web-application-type=servlet` is the record of a decision, and a guard: a future starter change that contradicts it fails loudly instead of silently changing the server.

## Check your understanding
<!-- bite: 0ec460b9-74a4-431c-8aec-2fb3824fe069 -->

Try each one before you open the answer.

1. <!-- q: mcq id="67e0562f" -->
   A project's `pom.xml` swaps `spring-boot-starter-webmvc` for `spring-boot-starter-webflux`. What changed, underneath the same `@RestController` annotations?

   - [x] The server and threading model: Netty event loops instead of embedded Tomcat threads, and database calls must no longer block
   - [ ] Nothing; the starters are aliases that Boot treats identically
   - [ ] Only the JSON library, from Jackson to a reactive alternative
   - [ ] The port, from 8080 to a WebFlux default

   <details><summary>Answer</summary>

   The starter on the classpath is how Boot chooses the stack. WebFlux handlers run on event-loop threads that must never block, which is why the database driver has to be non-blocking too — the annotation surface hides a genuinely different runtime.

   </details>

2. <!-- q: mcq id="4f39770e" -->
   Virtual threads are often said to give reactive-style scaling "without a code change". What is the accurate version?

   - [x] Your code is unchanged, but Boot must be told with `spring.threads.virtual.enabled=true`, and it helps waiting work, not CPU-bound work
   - [ ] Virtual threads are on by default in every Java 21 server
   - [ ] The annotation `@VirtualThreads` replaces the property
   - [ ] They remove the need for a thread pool entirely, in all models

   <details><summary>Answer</summary>

   Step 2 is the correction made by hand: add the property, the same blocking code runs on virtual threads; remove it, back to the platform pool. "No code change" is true of your methods and false of the deployment — and parked threads were never going to multiply your cores.

   </details>

3. <!-- q: gap id="6fcbbd9b" answers="servlet" -->
   `spring.main.web-application-type=___` records this subject's explicit choice of stack in `application.properties`.

   <details><summary>Answer</summary>

   `servlet`: Spring MVC on the embedded Tomcat. The other values Boot accepts are `reactive` (WebFlux) and `none` (no web server).

   </details>

4. <!-- q: mcq id="25fefee0" -->
   Why can't a WebFlux handler simply call the blocking JDBC driver the MVC app uses?

   - [x] The call would block an event-loop thread, stalling every other request that thread was serving
   - [ ] JDBC does not work on the Java versions WebFlux targets
   - [ ] WebFlux refuses to start if a JDBC starter is present, as a hard rule
   - [ ] The driver would need to be rewritten as annotations first

   <details><summary>Answer</summary>

   An event loop carries many requests on few threads precisely by never waiting. One blocking call parks the loop thread it ran on, and the requests queued behind it wait with it — so reactive stacks pair with non-blocking drivers, and the swap is a data-layer decision, not just a web one.

   </details>

5. <!-- q: open id="e67b05e6" -->
   Thread-per-request is called simple to reason about and expensive at scale. What makes each half true?

   <details><summary>Answer</summary>

   Simple, because your method runs start-to-finish on one thread: local variables mean what they always mean, blocking calls read like straight-line code, and a stack trace is your request's story. Expensive, because a thread is held for the whole request — threads are a finite pool, so concurrency costs memory and scheduling, and a thousand waiting requests want a thousand threads the event-loop model would carry on a handful.

   </details>

6. <!-- q: mcq id="0fd637ce" -->
   Micronaut's startup pitch is compile-time dependency injection. What does moving that work to compile time buy, and what does it cost in feel?

   - [x] Faster startup and a native-image-friendly build, at the price of behaviour decided by annotation processing you read in generated code rather than at run time
   - [ ] A larger ecosystem than Spring's, with more starters
   - [ ] Thread-per-request serving with no thread pool at all
   - [ ] Nothing; it is the same runtime reflection, renamed

   <details><summary>Answer</summary>

   Reflection at startup is most of Boot's cold-start cost; doing the wiring at compile time sidesteps it. The trade is the usual one: less runtime magic to observe, more generated code to believe. For a long-running restaurant API paying seconds once at deploy, Spring's side of that trade is the right one here.

   </details>

7. <!-- q: gap id="ac260414" answers="enabled" -->
   `spring.threads.virtual.___=true` switches the embedded server to virtual threads for requests.

   <details><summary>Answer</summary>

   `enabled`. One boolean property, read at startup — which is why "without a code change" needs a footnote: no code, but a property.

   </details>

8. <!-- q: open id="639801b2" -->
   A reviewer asks why Mama Put, a brand-new API, is not on WebFlux "for scale". Give the one-paragraph answer this lesson defends.

   <details><summary>Answer</summary>

   Scale for this workload is bounded by database calls and a payment provider, not by web-framework threading; MVC's thread-per-request matches the blocking JDBC and JPA drivers the data lessons build on, and its code reads and debugs as straight-line blocking code. Virtual threads recover much of the concurrency argument when measurement says threads are the bottleneck — without rewriting handlers and drivers around a reactive model. If the workload were millions of mostly-idle connections, that answer flips; a lunch rush is not that workload.

   </details>

9. <!-- q: mcq id="9d40884c" -->
   Quarkus marketing promises millisecond startup in a native image. How should this subject's reader hear that claim?

   - [x] As a best-case measurement for a specific build on specific hardware — real, and decisive for cold-start workloads, not a property of every Quarkus app
   - [ ] As a guarantee that applies to the JVM mode as well
   - [ ] As proof Spring Boot can never start quickly enough for anything
   - [ ] As a misprint for seconds, in all cases

   <details><summary>Answer</summary>

   Ahead-of-time compilation removes the JVM warm-up, so the best native builds do start in milliseconds — on warm hardware, for workloads shaped for it. The claim becomes false only when it is read as a constant. Long-running services pay startup once; serverless pays it per invocation, which is why the same number argues opposite choices in the two worlds.

   </details>

## Practice
<!-- bite: bfb8bc3f-4629-4d1a-8390-7155be1f56c9 -->

1. Restart once with `spring.threads.virtual.enabled=true` and once without. In each run, `curl http://localhost:8080/menu` and note from the log any line that mentions threads or the executor, if your Boot version prints one.
2. In a comment at the top of `application.properties`, write the one-sentence reason the stack is `servlet` for Mama Put, in your own words. (Files in this subject carry their decisions in comments where a future reader will look.)

**Done when** both runs answered the same menu JSON, the virtual-threads property is absent again, and the comment sits above the `web-application-type` line.

## Your project so far
<!-- bite: 2e906e55-7396-4e0b-a841-2c72d830dadb -->

```text
mama-put/
├── pom.xml            ← the Boot parent, java.version 21, the web starter (the stack choice)
├── mvnw               ← the Maven wrapper script (mvnw.cmd on Windows)
├── src/
│   ├── main/
│   │   ├── java/com/mamaput/mamaput/
│   │   │   ├── MamaPutApplication.java   ← @SpringBootApplication; main runs Boot
│   │   │   ├── MenuController.java       ← @RestController: GET / and GET /menu (Practice hours/health may join it)
│   │   │   └── Dish.java                 ← the record both routes speak
│   │   └── resources/
│   │       └── application.properties    ← spring.application.name=mama-put
│   │                                       web-application-type=servlet (the explicit stack choice)
│   └── test/
│       └── java/com/mamaput/mamaput/
│           └── MamaPutApplicationTests.java  ← the generated context test
└── target/            ← build output from ./mvnw runs (never commit)
```

## Before moving on
<!-- bite: 591f7e42-1664-4612-85fe-43f4ba20b42d -->

You can now name the stack under the app and defend it: servlet MVC on embedded Tomcat, thread-per-request, virtual threads a property away when measurement asks. The choice every framework subject makes somewhere — blocking server, blocking code — is made here consciously, with its neighbours and their prices on the table.

Next, the menu stops being read-only. One dish by its ID, a new dish, a changed price, a removal: five jobs, three different places in the request, and a route order question Spring answers its own way — which is not Express's way and not Flask's.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Routing]]. The menu as a resource — methods, typed path variables, query parameters Spring converts, bodies Jackson binds, and the literal-route trap a `long` path variable sets for you.

## Related
<!-- bite: 2e0563ce-5818-4da9-824c-9baddc6b6e7b -->

- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Previous: Spring Boot & Scheduling]] — the framework the projects used, in depth
- [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Next: Routing]]
- [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|Virtual Threads]] — why the blocking-vs-reactive tradeoff is shifting
- [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|JVM Internals]] — startup/JIT warmup, what native-image compilation sidesteps
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime & concurrency models]] — the models themselves, across languages

## About this lesson
<!-- bite: 39f9b6fe-9597-4412-abdb-dd89f9905512 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 and Java 21.0.13. The app started with both properties, and the Tomcat line appeared. With `spring.threads.virtual.enabled=true`, a handler that prints its own thread answered `VirtualThread[#39,tomcat-handler-0]`. Without the property it answered `Thread[#36,http-nio-...-exec-1]`, an ordinary thread. WebFlux is only described, not run.
- **Level:** Beginner → Intermediate. Lesson 03 of [[backend/frameworks/spring-boot/index|Spring Boot]]: the web-stack choice (MVC servlet on embedded Tomcat versus reactive WebFlux), virtual threads with their property, and the Java framework landscape the choice sits in.
- **Written:** 2026-12-14, from the landscape note that sat in this slot.
