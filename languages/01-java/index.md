# Java

## What Java is

**Java is a programming language for building large programs that run on almost any computer, from bank servers to Android phones.** You write the code once, and a program called the JVM runs it anywhere.

Part of the [[languages/index|languages]] course: the language, the JVM, and the backend ecosystem built on top of it. The sections run top to bottom: the **language** itself, how it **runs** (JVM and concurrency), the **tooling** around it, **persistence**, **web and API**, and **applied systems** built from real projects.

## By the end you'll be able to

- write modern Java: classes and interfaces, generics, collections, streams, records and pattern matching;
- explain how the JVM loads, compiles and collects your code, and write thread-safe code with `java.util.concurrent` and virtual threads;
- build, test and log a project with Gradle or Maven, JUnit and SLF4J;
- talk to a database with JDBC, Flyway and JPA;
- build a CSV-to-database pipeline with generated ids, idempotent stores, a Docker image and measured throughput.

## Sections

- [[languages/01-java/00-introduction|00 — Introduction to Java]] — what Java and the JVM are for, and the six-section route.
### [[languages/01-java/01-language/index|01 — Language]]
The language itself, beginner to fluent.
1. [[languages/01-java/01-language/01-installing-and-setting-up-java|01 — Installing and Setting Up Java]] — install a JDK per OS, record `java -version`, IntelliJ IDEA (or VS Code), `java-course/` and a first program compiled with `javac` and run with `java`
2. [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] — syntax, types, variables, operators, strings, arrays, control flow, packages, access modifiers, `static`/`final`, pass-by-value, `null`, `BigDecimal`
3. [[languages/01-java/01-language/03-oop|03 — OOP]] — classes/objects, the four pillars, inheritance, interfaces vs abstract classes, overloading/overriding, static vs dynamic binding, nested classes, `equals`/`hashCode`
4. [[languages/01-java/01-language/04-generics|04 — Generics]] — type parameters, bounded types, wildcards, type erasure
5. [[languages/01-java/01-language/05-collections|05 — Collections]] — `List`/`Set`/`Map`/`Queue`/`Deque`, implementation tradeoffs + Big-O, `Iterator`, `Comparable`/`Comparator`
6. [[languages/01-java/01-language/06-functional-programming|06 — Functional Programming]] — functional interfaces, lambdas, method references, the Stream API, higher-order functions, `Optional`
7. [[languages/01-java/01-language/07-exceptions|07 — Exceptions]] — checked vs unchecked, the hierarchy, custom exceptions, try-with-resources
8. [[languages/01-java/01-language/08-modern-java|08 — Modern Java]] — records, sealed classes, pattern matching, `var`, text blocks, switch expressions
9. [[languages/01-java/01-language/09-core-apis|09 — Core APIs]] — date/time, regex, IO/NIO, files, networking, modules, annotations, cryptography

### [[languages/01-java/02-jvm-and-concurrency/index|02 — JVM & Concurrency]]
How Java actually runs — the section that matters most for a low-latency/systems target.
1. [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|01 — JVM Internals]] — class loading, bytecode, JIT, memory areas, garbage collection, tuning
2. [[languages/01-java/02-jvm-and-concurrency/02-concurrency|02 — Concurrency]] — threads, the memory model, `java.util.concurrent`, locks, atomics/CAS, shutdown
3. [[languages/01-java/02-jvm-and-concurrency/03-virtual-threads|03 — Virtual Threads]] — Project Loom, structured concurrency
- [[languages/01-java/02-jvm-and-concurrency/exercises/index|Exercises]] — unsolved, runnable reps (bounded blocking queue, token-bucket rate limiter)

### [[languages/01-java/03-tooling/index|03 — Tooling]]
Building, wiring, testing, and observing.
1. [[languages/01-java/03-tooling/01-build-tools|01 — Build Tools]] — Maven, Gradle, Bazel, the wrapper, project structure
2. [[languages/01-java/03-tooling/02-dependency-injection|02 — Dependency Injection]] — IoC, DI styles, Spring's container
3. [[languages/01-java/03-tooling/03-lombok-and-builders|03 — Lombok & Builders]] — `@Data`/`@Builder`, DTOs, the builder pattern
4. [[languages/01-java/03-tooling/04-testing|04 — Testing]] — JUnit, Mockito, and the TestNG/Cucumber/REST Assured/JMeter landscape
5. [[languages/01-java/03-tooling/05-logging-and-observability|05 — Logging & Observability]] — SLF4J, Logback, Log4j2, the log-table pattern, metrics

### [[languages/01-java/04-persistence/index|04 — Persistence]]
1. [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|01 — JDBC & Data Modeling]] — HikariCP, Flyway, SQL, primary-key design, normalization
2. [[languages/01-java/04-persistence/02-orm-jpa-hibernate|02 — ORM: JPA & Hibernate]] — JPA, Hibernate, Spring Data JPA, Ebean

### 05 — Web & API → [[backend/frameworks/spring-boot/index|moved to backend/frameworks/spring-boot/]]
`languages/` teaches the language; `backend/frameworks/` teaches the frameworks built on it. [[languages/01-java/05-web-and-api|Signpost page]].
1. [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]] — DI, the controller/service layering, validation, `@Async`, `@Scheduled`
2. [[backend/frameworks/spring-boot/02-the-core-backend/003-web-frameworks|Web Frameworks]] — the Spring/Quarkus/Javalin/Play landscape
3. [[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|API Design & Documentation]] — RestTemplate, config-resolution patterns, OpenAPI/springdoc

### [[languages/01-java/06-applied-systems/index|06 — Applied Systems]]
High-throughput work from the two SIWES projects, ending in a three-lesson capstone.
1. [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|01 — Messaging with RabbitMQ]] — queues, DLQs, backpressure, competing consumers
2. [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|02 — ID Generation & Idempotency]] — collision math, UUID/Snowflake/ULID, idempotent pipelines
3. [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|03 — Batch Processing & Performance]] — streaming vs batching, JDBC batch inserts, bulk-load tuning
4. [[languages/01-java/06-applied-systems/04-docker-for-java-apps|04 — Docker for Java Apps]] — multi-stage builds, dev compose, resource limits
5. [[languages/01-java/06-applied-systems/05-capstone-1-ingest-and-name-every-record|05 — Capstone 1: Ingest and Name Every Record]] — the capstone contract, streaming CSV ingestion with quote tracking, Snowflake-shaped ids and the deterministic source hash (run: 6 rows read, 5 parsed, 4 distinct hashes, 1 bad row)
6. [[languages/01-java/06-applied-systems/06-capstone-2-store-idempotently-and-package|06 — Capstone 2: Store Idempotently and Package It]] — the assembled programme's dedup store (pass 1 applied 4, pass 2 applied 0), its SQL-verified twin on scratch Postgres, the labelled JDBC fragment, and a real jar-plus-image build and container run
7. [[languages/01-java/06-applied-systems/07-capstone-3-measure-it-and-prove-it|07 — Capstone 3: Measure It and Prove It]] — batch-sweep flush arithmetic (3000 > 300 > 30) beside specimen elapsed inequalities, the dedup lookup pair, and the eleven-check hand harness proving the assembly

## About this subject

- **Level:** beginner to advanced.
- **Where the content comes from:** two threads. Sections 01–04 and 06 lean on two projects built during SIWES at IT Consortium: a Spring Boot payment sandbox (`direct-debit-sandbox-java`) and a CSV-to-MySQL pipeline over RabbitMQ (`record-id-generator-java`). Lessons drawn from them carry a **Source** line and real code; the longer originals live under record-id-generator-java/learning/ and direct-debit-sandbox-java/learning/. The rest fills the [roadmap.sh Java](https://roadmap.sh/java) topics those projects never touched (generics, the collections framework, GC internals, testing, ORM, virtual threads), tied back to project code where the link is real. Reading about a topic is not the same as practising it: the [[languages/01-java/02-jvm-and-concurrency/exercises/index|concurrency exercises]] are where that shows.
- **Checked:** every complete programme was compiled and run under javac 21.0.13 with `-Xlint:all`; intentional failures quote real diagnostics. JDBC ran against a scratch postgres:16-alpine where the driver was available; elsewhere the SQL itself was run and the lesson says so. No PostgreSQL driver, JUnit or RabbitMQ client jar was available, so tests use a hand-written harness. The capstone image was built and run on `eclipse-temurin:21-jdk-alpine`.
- **Section 05** points to [[backend/frameworks/spring-boot/index|backend/frameworks/spring-boot/]], where Spring Boot is taught.

## Related
- [[languages/index|languages course map]]
- [[backend/index|backend]] — the Node.js/Express/Nest equivalent
- [[dsa/index|DSA]] — language-agnostic algorithms behind [[languages/01-java/01-language/05-collections|collections]]
- [[concepts/02-design-patterns/index|design patterns]]
- [[devops/03-docker/index|Docker]]
- [[languages/01-java/interview/index|Java interview prep]]: what interviewers ask about all this.
