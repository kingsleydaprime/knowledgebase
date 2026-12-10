---
lesson: false
id: 3495907b-5d29-46cc-b2e5-e71bbe130598
---

# 05 — Web & API → moved to `backend/frameworks/spring-boot/`

**This section's notes were moved, not duplicated.** Spring Boot, the Java web-framework landscape, and API design/documentation now live at:

### → **[[backend/frameworks/spring-boot/index|backend/frameworks/spring-boot/]]**

- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot & Scheduling]] — DI, the controller/service/store layering, validation, `@Async`, `@Scheduled`, retry state machines
- [[backend/frameworks/spring-boot/02-the-core-backend/003-web-frameworks|The Java Web Landscape]] — Quarkus, Micronaut, Javalin, Play **[reference]**
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-design-and-documentation|API Design & Documentation]] — `RestTemplate`, config-resolution patterns, business codes, OpenAPI/springdoc

There is **one copy** of that material and it's the one linked above. Nothing was left behind here and nothing was cloned — this page is a signpost, not a stub.

## Why it moved
<!-- bite: 4f175355-7a55-45f4-a01c-c8fb9effab81 -->

A rule that now holds across the vault:

> **`languages/` teaches the language. `backend/frameworks/` teaches the frameworks built on it.**

Java the language — the JVM, concurrency, generics, collections, tooling, persistence — stays in this course, because it's true whether or not you ever serve HTTP. Spring Boot is a web framework, and it's more useful sitting beside Express, NestJS, Axum and Gin than filed under the language it happens to be written in: that's the only arrangement where you can see that `@RestController`/`@Service` and Nest's `@Controller`/`@Injectable` are the same idea in different spelling.

The same rule puts Go's Gin and Rust's Axum in `backend/frameworks/` rather than in their language courses.

## If you're here for Java
<!-- bite: d0dfedb4-a17d-4a70-8f95-c1192b7a9cf9 -->

You probably want one of these instead:

| You want | Go to |
|---|---|
| To build an HTTP service in Java | [[backend/frameworks/spring-boot/index\|backend/frameworks/spring-boot/]] |
| The DI concept, not Spring's version of it | [[languages/01-java/03-tooling/02-dependency-injection\|03-tooling/02-dependency-injection]] |
| Threads, virtual threads, the memory model | [[languages/01-java/02-jvm-and-concurrency/index\|02-jvm-and-concurrency/]] |
| JDBC, JPA, transactions | [[languages/01-java/04-persistence/index\|04-persistence/]] |
| The rest of the Java course | [[languages/01-java/index\|Java course index]] |

## Related
<!-- bite: e4f72f30-def6-45ba-98ad-ddef64ba7cb3 -->
- [[backend/frameworks/spring-boot/index|backend/frameworks/spring-boot/]] — where this went
- [[backend/frameworks/index|frameworks/]] — every stack, compared
- [[languages/01-java/index|Java course index]]
