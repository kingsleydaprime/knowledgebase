---
id: 7ffa7a53-4f52-4753-ad58-3b97f871c463
kind: interview-bank
---

# Java Interview Questions: Spring, Persistence and Applied Systems

This is the "have you shipped and operated this" round: dependency injection and transactions in Spring, JPA and concurrency in the database, idempotency, messaging and IDs across services, then containers and tests. Your real projects (direct-debit-sandbox, record-id-generator) are your best material here.

## Spring

### Dependency injection
<!-- q: interview id="ba4b3039" level="intermediate" hot="2" -->

What is dependency injection actually for, and why constructor injection?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- DI turns construction around: the class says what it needs and the container supplies it.
- The real payoff is that you can pass in a fake in a test without a mocking framework rewriting bytecode, and construction order and lifecycle are handled in one place.
- With constructor injection, dependencies can be `final`, so the object is immutable and thread-safe.
- The object is never half-built; with `@Autowired` fields it exists before its dependencies are set.
- You can create it in a plain unit test with `new`, with no Spring context.

**Follow-up:** A class's constructor now takes eight parameters. Is that a problem with constructor injection?

**Detail worth adding:** No, it's constructor injection doing its job: eight parameters is honest feedback that the class does too much and should be split. Field injection hides that pain, which is exactly the argument against it.

**Revise:** [[languages/01-java/03-tooling/02-dependency-injection|Dependency Injection]].

</details>

### How @Transactional fails silently
<!-- q: interview id="bc97b968" level="intermediate" hot="2" -->

How does `@Transactional` work, and what are the two ways it silently doesn't?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Spring wraps the bean in a proxy that starts a transaction before the method and commits or rolls back after it.
- Self-invocation: calling `this.otherTransactionalMethod()` skips the proxy, so there's no transaction; go through the proxy (inject the bean into itself, or move the method to another bean).
- Non-public methods aren't proxied by default, so the annotation does nothing on them.
- By default it rolls back only on *unchecked* exceptions; a checked exception commits unless you set `rollbackFor`, a mistake that has caused real financial bugs.

**Follow-up:** You want an audit log row to be saved even when the main transaction rolls back. How?

**Detail worth adding:** Write it in a method marked `propagation = REQUIRES_NEW`, which suspends the outer transaction and commits its own. The others to know: `REQUIRED` (the default: join one or create one), `MANDATORY` (fail if there isn't one), `NEVER` (fail if there is one). And the self-invocation trap applies here too: the audit method must be called through another bean.

**Revise:** [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]], [[languages/01-java/04-persistence/02-orm-jpa-hibernate|ORM: JPA & Hibernate]].

</details>

## Persistence

### The N+1 query problem
<!-- q: interview id="0129a9d1" level="intermediate" hot="2" -->

Explain the N+1 query problem and how you'd fix it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- You fetch N parents, then touch a lazy collection on each, issuing one query per parent: 1 + N queries.
- It usually shows up when the entity is serialised or looped over outside the transaction that loaded it.
- Best fix: a `JOIN FETCH` in JPQL or an `@EntityGraph` for that one use case.
- Or batch fetching (`@BatchSize` or `hibernate.default_batch_fetch_size`) to turn N queries into N divided by the batch size, or a DTO projection that selects exactly what you need.
- Blanket `FetchType.EAGER` is not a fix: it moves the problem and drags the whole object graph into every query.

**Follow-up:** How do you catch an N+1 before production does?

**Detail worth adding:** Turn on SQL logging in tests and assert the number of queries (datasource-proxy or Hibernate statistics). N+1 is invisible at test-data sizes and becomes an incident at production volumes, so naming the *detection* method is what separates this answer from a textbook one.

**Revise:** [[languages/01-java/04-persistence/02-orm-jpa-hibernate|ORM: JPA & Hibernate]].

</details>

### LazyInitializationException
<!-- q: interview id="47aaf757" level="intermediate" hot="1" -->

Lazy vs eager loading: what is `LazyInitializationException` really telling you?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Lazy loading delays loading a relation until it's touched, using a proxy.
- The exception means you touched that proxy after the persistence context closed, usually in a controller or serialiser, outside the `@Transactional` boundary.
- What it's really telling you: your transaction boundary and your data needs disagree.
- The fix is to decide up front what the use case needs and fetch it explicitly, with an entity graph or a DTO projection.

**Follow-up:** Why not just turn on Open Session in View, which makes the error go away?

**Detail worth adding:** It keeps the session open through view rendering, so the error disappears, but it hides N+1 queries and holds a database connection for the whole request. That's why most experienced teams turn it off, even though Spring Boot enables it by default.

**Revise:** [[languages/01-java/04-persistence/02-orm-jpa-hibernate|ORM: JPA & Hibernate]].

</details>

### Two buyers, one item
<!-- q: interview id="99bb8300" level="advanced" hot="2" -->

Two users buy the last item at the same moment. How do you prevent overselling?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Optimistic locking (`@Version`): on write, check the version hasn't changed, and fail and retry if it has; best when conflicts are rare, no locks held, but the caller must handle `OptimisticLockException`.
- Pessimistic locking (`SELECT ... FOR UPDATE`): take a row lock for the transaction; correct under heavy contention, but it holds a lock and invites deadlocks if lock order isn't consistent.
- An atomic conditional update: `UPDATE stock SET qty = qty - 1 WHERE id = ? AND qty > 0`, then check how many rows changed.
- The conditional update is often the best answer: one statement, no read-then-write race, no lock held across a round trip.

**Follow-up:** Does the isolation level change your answer?

**Detail worth adding:** Yes, so state the one you're assuming. Under `READ COMMITTED` (the Postgres and Oracle default) a naive read-then-write is a lost-update race; MySQL's default `REPEATABLE READ` behaves differently. "It depends on the isolation level, and here's how" is the senior answer. See [[architecture/04-distributed-systems/10-distributed-transactions|isolation levels]].

**Revise:** [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]].

</details>

## Across services

### Idempotency
<!-- q: interview id="f3e51604" level="intermediate" hot="2" -->

How do you make an operation idempotent, and why does it matter?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The client sends a unique idempotency key with the request.
- On the first run the server stores the key with the result; on a retry it returns the stored result instead of running again.
- The key must be saved in the same transaction as the effect (or guarded by a unique constraint), or you've only moved the race.
- It matters because a network failure *after* the server did the work looks exactly like one *before*, so the client must retry and the server must make retries safe.
- This is the practical form of "exactly-once delivery is impossible": at-least-once delivery plus an idempotent receiver.

**Follow-up:** Where have you built this?

**Detail worth adding:** Lead with the real example: the direct-debit sandbox and the [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID generation and idempotency]] work. Payments is exactly the domain where this is non-negotiable, because a retried charge that runs twice is someone's money. See also [[architecture/04-distributed-systems/10-distributed-transactions|distributed transactions]].

**Revise:** [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]].

</details>

### Message queue guarantees
<!-- q: interview id="5d44dd98" level="intermediate" hot="1" -->

What guarantees does a message queue give you, and what does "at-least-once" force you to build?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Most brokers (RabbitMQ, Kafka) give at-least-once delivery with acknowledgements: if you don't ack, the message comes again.
- So a consumer that crashes after processing but before acking sees the message twice.
- At-most-once loses messages instead.
- Exactly-once is only ever *effectively* once: at-least-once delivery plus an idempotent consumer, or an atomic commit inside one system.
- Therefore consumers must be idempotent, the same lesson as idempotent APIs, one layer out.

**Follow-up:** What operational details do you set up around a consumer?

**Detail worth adding:** A dead-letter queue for poison messages that fail every time; prefetch (QoS) limits so one consumer doesn't hoard messages; and the ordering caveat: order only holds per queue or partition, so any parallel consumption gives it up.

**Revise:** [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ]].

</details>

### IDs in a distributed system
<!-- q: interview id="e2acd81b" level="intermediate" hot="1" -->

How do you generate IDs in a distributed system?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Auto-increment is compact and ordered, but needs a single coordinator and leaks how many records you have.
- UUIDv4 needs no coordination, but it's 128 bits and random, which is terrible as a clustered primary key: random inserts fragment the B-tree and destroy write locality.
- UUIDv7, ULID and Snowflake put a time-ordered prefix in front of randomness or a node id, so they need no coordination *and* index well.
- A time-ordered ID is usually the right answer now.

**Follow-up:** What can go wrong with Snowflake-style IDs, and what do you lose with UUIDv4?

**Detail worth adding:** Snowflake needs each node to get a unique node id, and it's sensitive to clock skew: a clock that jumps backwards can produce duplicates. With v4 you lose "sortable by ID", which makes pagination and range scans much cheaper.

**Revise:** [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation & Idempotency]].

</details>

## Shipping it

### Small, fast-starting containers
<!-- q: interview id="1ea54101" level="intermediate" hot="1" -->

How do you keep a Java container image small and starting fast?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Use a multi-stage build: build with the full JDK, then copy only the artifact into a JRE (or a `jlink`-trimmed runtime) image.
- Layer the image so dependencies are cached apart from your classes (Jib and Spring Boot layered jars both do this), so a code change doesn't re-push 200 MB of dependencies.
- Check the JVM sees the *container's* limits: one that sees the host's CPU count sizes its GC threads and common `ForkJoinPool` wrongly.
- Set `-XX:MaxRAMPercentage` instead of a fixed `-Xmx`, so the heap follows the container's memory limit.

**Follow-up:** Startup time matters most for this service. What are your options?

**Detail worth adding:** Class data sharing (CDS/AppCDS) cuts startup cheaply. If startup dominates everything, GraalVM native image, with two costs to name: reflection needs configuration, and peak throughput is lower than on a warmed-up JIT.

**Revise:** [[languages/01-java/06-applied-systems/04-docker-for-java-apps|Docker for Java Apps]].

</details>

### Testing it properly
<!-- q: interview id="61f9baf5" level="intermediate" hot="2" -->

How would you test this service properly?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Many fast unit tests with no Spring context; constructor injection makes that easy.
- Fewer integration tests with Testcontainers against a real Postgres or RabbitMQ, not H2.
- H2 isn't the database you deploy on, and the bugs you care about are dialect, isolation and constraint bugs.
- A thin layer of end-to-end tests on top.
- Mock what you don't own (external APIs) and use the real thing for what you do own (your database); over-mocking gives tests that pass while the system is broken.

**Follow-up:** Your own Java projects shipped without tests. What do you say?

**Detail worth adding:** Say so honestly, and what you'd do about it: "they shipped without tests, and adding a Testcontainers suite is on my list". That's a *stronger* answer than pretending, because interviewers trust a calibrated self-assessment far more than polish. It's a 🟢 in [[project-ideas|project ideas]] for exactly this reason.

**Revise:** [[languages/01-java/03-tooling/04-testing|Testing]].

</details>
