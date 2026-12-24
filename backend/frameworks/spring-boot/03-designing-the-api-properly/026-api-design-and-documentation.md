---
id: 2d058202-4d12-454b-a6a9-8721f3ae9e61
---

# API Design & Documentation

**API design patterns are proven ways of shaping an API's calls, errors, settings and documentation so every client can rely on it.**

## Before you start
<!-- bite: c19cf225-c539-4e63-9faa-307f02139a76 -->

You should have the documented v1 and v2 API from [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]], with springdoc serving one document of 30 operations.

After this lesson you will be able to:

1. Recognise seven patterns you'll meet in other people's APIs, and say which ones Mama Put uses.
2. Tell the difference between errors that use the HTTP status and errors that answer 200 with a code inside.
3. Call another service with `RestClient`, and recognise `RestTemplate` in older code.

## What API design patterns are
<!-- bite: 7f9ebd20-e8cd-440c-ba63-bad3774ed215 -->

API Docs with OpenAPI 2 ended with a documented, counted API and one staff key that everyone in the kitchen shares. Now, what will you find when you work on *other* people's APIs? These seven patterns come from a real payments project: outbound calls, a list of common errors, config fallbacks, enum validation, business codes, OpenAPI and a docs portal. None of them changes Mama Put's code. They're patterns you'll meet in other people's projects, and later in this one.

Two of them were rewritten for Spring Boot 4: the outbound call and the springdoc version.

![The overview note as a map: seven kept sections from the outbound RestClient bean through config fallback, enum shims and business codes to springdoc generating the document this subject counted at 30 operations.](../../../images/sb5-overview-patterns.svg)

## Where we stopped
<!-- bite: d2356cae-3fa9-4708-a943-804021437bad -->

Mama Put's API is documented and tested. Two things are still missing:

1. The staff key is one shared password. It doesn't say *who* is calling.
2. Customers have no accounts, so nobody can say whose order is whose.

The next lessons fix both. This one is a short stop before them.

## Terms used in this lesson
<!-- bite: ea925779-f421-4609-8503-247b708ad407 -->

1. **Outbound call**: A request your server sends to another service, as opposed to one it answers. Webhooks and payment providers live here.
2. **Provision pattern**: Registering a caller's configuration once (a webhook address, retry limits), then resolving it by lookup on each operation instead of carrying it on every request.
3. **Migration shim**: A small translation where a request comes in. It turns an old name into the new one, so the rest of the code only ever sees the new one.
4. **Business code**: A code in the response body (a `responseCode` field) carrying the outcome, instead of the HTTP (hypertext transfer protocol) status alone.

## RestClient: calling another service
<!-- bite: 24980ee6-7c93-4d6d-8f56-b1ea09584c98 -->

Sometimes your server has to call another server: to start a payment, or to tell a partner that something happened. In Spring, the tool for that is `RestClient`. Make one, once, as a bean:

```java
@Bean
RestClient restClient() {
    return RestClient.create();
}
```

Then ask for it in a constructor, like any other bean, and use it:

```java
String answer = restClient.post()
        .uri(url)
        .contentType(MediaType.APPLICATION_JSON)
        .body(payload)
        .retrieve()
        .body(String.class);
```

It turns `payload` into JSON, sends it, waits, and gives you the answer. If the other server answers with a 4xx or 5xx, `RestClient` throws an exception, so a failure can't pass unnoticed.

**You will meet `RestTemplate` in older code.** It does the same job with `restTemplate.exchange(url, HttpMethod.POST, entity, String.class)`. Since Spring 7.1 it's marked as deprecated, so don't use it in new code. Mama Put's own outbound calls come with the payments lessons.

## A catalogue of common Spring/Java runtime errors
<!-- bite: d994c792-2af4-4b1b-8547-b1eef6dafa76 -->

| Exception | Usual cause |
|---|---|
| `NullPointerException` | Called a method on a `null` reference — guard with a null check before use (see [[languages/01-java/01-language/02-fundamentals]]) |
| `HttpMessageNotReadableException` | Malformed JSON body, wrong field type, or an enum value that doesn't match any constant |
| `MethodArgumentNotValidException` | A `@NotBlank`/`@NotNull` field failed validation |
| `NoSuchBeanDefinitionException` | Spring can't find a dependency to inject — the target class is missing `@Service`/`@Component`/`@Bean`, or sits outside the scanned package |
| `ConcurrentModificationException` | A plain `HashMap`/`ArrayList` mutated while another thread iterates it — use `ConcurrentHashMap` (see [[languages/01-java/02-jvm-and-concurrency/02-concurrency]]) |
| `@Async` method runs synchronously with no error | Called from inside the same class — Spring's proxy is bypassed (see [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot]]) |

In Mama Put, `ApiErrors` ([[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2]]) already turns the second and third rows into clear 400 answers. Use the table when you read a log and wonder what an exception means.

## The config-resolution / fallback pattern
<!-- bite: 05cb4531-0e02-4434-86e5-45af53dee5a1 -->

A common shape: a caller *may* supply configuration per-request, but should fall back to a default registered once elsewhere (at onboarding, in a cache, in an env var) if they don't:

```java
private List<ConfigurationItem> resolveEffectiveConfig(List<ConfigurationItem> requested, ProvisionRecord defaults) {
    List<ConfigurationItem> resolved = requested != null ? new ArrayList<>(requested) : new ArrayList<>();
    Set<String> present = resolved.stream().map(ConfigurationItem::getName).collect(Collectors.toSet());
    if (defaults != null && !present.contains("retryAttempts") && defaults.getRetryAttempts() != null) {
        resolved.add(new ConfigurationItem("retryAttempts", defaults.getRetryAttempts().toString()));
    }
    return resolved;
}
```

Three design choices worth naming explicitly: **caller wins** (an explicit value always beats a registered default), **never overwrite** (build the set of already-present keys first, only fill gaps), and **null-safe** (no config supplied at all still produces a valid, empty starting list). The same shape recurs constantly — cache-then-database, env-var-then-default, per-request-then-account-level-setting.

This is also the mechanism behind the **provision pattern**: instead of every request carrying repeated per-caller config (a webhook URL, retry limits), a caller registers it once, and every subsequent operation resolves it via a lookup rather than requiring it inline — a normalization decision at the API-design level, not just the schema level (see [[languages/01-java/04-persistence/01-jdbc-and-data-modeling]] for the same idea applied to storage).

## Enum-based validation and value migration shims
<!-- bite: 95e77033-eef0-4cbc-99c3-ff8754549e70 -->

Accepting a field as a plain `String` accepts *anything*; typos and invalid values only surface downstream. Typing the field as an enum gets free validation from the JSON deserializer — an unmatched value throws before any handler code runs:

```java
public enum Channel { MTN, TELECEL, AT, AIRTEL, BANK, CARD }
@NotNull private Channel channel;   // was: @NotBlank private String channel
```

**When a value gets renamed but old callers still send the old one** (e.g. a rebrand), reject nothing — keep the old value as a valid enum constant and remap it internally before any business logic runs:

```java
public enum Channel { MTN, TELECEL, AT, AIRTEL, BANK, CARD, VODAFONE /* alias for TELECEL */ }

if (Channel.VODAFONE == req.getChannel()) {
    req.setChannel(Channel.TELECEL);
    log.info("Channel changed from VODAFONE to TELECEL");   // auditable in production
}
```

(`log` here is the class's logger field, as in the sandbox original.)

This is a **value migration shim**. The old name is handled in one place, so the rest of the code never needs to check `if (x == OLD || x == NEW)`.

You'll use enums in this project soon: the lessons on who can do what have a `Role` and an `Action`.

## Business codes over raw HTTP status
<!-- bite: 52c71888-8eb5-4e15-b452-1b31345a8397 -->

Real payment/banking APIs commonly return `HTTP 200` for nearly everything and communicate outcome through a `responseCode` field in the body — this avoids clients needing two separate error-handling paths (HTTP status *and* body):

```java
// Before: relies on the client correctly branching on HTTP status
return ResponseEntity.status(HttpStatus.UNAUTHORIZED).body(errorDto);

// After: one path — client always parses the body
return ResponseEntity.ok(ApiResponseDto.builder().responseCode("107").responseMessage("...").build());
```

Not universally correct (it breaks tooling and conventions that assume HTTP status carries meaning) — but it's a deliberate, common convention in this domain worth recognizing rather than "fixing" when working in an existing fintech API.

Mama Put's own choice is the other one, and it is already built: statuses carry meaning and the body carries a branchable code beside them (the problem shape from [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]]). Recognising the business-code convention matters at integration boundaries — when a partner API speaks it, you translate at your edge, you do not import their dialect into your own answers.

## OpenAPI and springdoc
<!-- bite: 9c206b87-d637-46a0-8454-25df1e782374 -->

OpenAPI (formerly Swagger) is a machine-readable JSON/YAML description of an HTTP API — every endpoint, header, request/response shape, in a format tooling (docs portals, code generators, Postman) can consume without custom integration per API. (JSON is JavaScript object notation; YAML names the human-readable text spelling of the same document.)

`springdoc-openapi` generates this spec **from your code** at startup — no YAML hand-written — by scanning `@RestController` classes, reading each mapped method's parameters and `@RequestBody` DTO, and serving the result at `/v3/api-docs`. It's one dependency, the one you added in [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]]:

```xml
<dependency>
    <groupId>org.springdoc</groupId>
    <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
    <version>3.3.1</version>
</dependency>
```

Swagger UI comes with it, at `/swagger-ui.html`. In a project built with Gradle instead of Maven, the same dependency is one line: `implementation("org.springdoc:springdoc-openapi-starter-webmvc-ui:3.3.1")`.

Annotations shape what the generated spec says without changing runtime behavior:

```java
@Tag(name = "Subscriptions", description = "Create and manage recurring debit subscriptions")   // groups endpoints in the sidebar
@Operation(summary = "Create a subscription", description = "Markdown supported here")           // per-endpoint docs
@Parameter(hidden = true)                                                                         // exclude from the docs form (still injected at runtime)
@Schema(description = "...", example = "0241234001")                                              // per-field docs + pre-filled example
@ApiResponses({ @ApiResponse(responseCode = "401", description = "Missing required headers") })   // document non-200 outcomes
```

**Security schemes** let a UI's "Authorize" button fill in custom auth headers once instead of repeating them on every endpoint's form:

```java
@SecurityScheme(name = "transflowId", type = SecuritySchemeType.APIKEY,
        in = SecuritySchemeIn.HEADER, paramName = "x-transflowId")
```

paired with `.addSecurityItem(new SecurityRequirement().addList("transflowId"))` on the spec's `@Bean` definition, and `@Parameter(hidden = true)` on the corresponding `@RequestHeader` parameters so they don't also appear as redundant per-endpoint fields.

This subject's own security scheme already lives in that shape: [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]] registered the stand-in `staffKey` scheme (`X-Staff-Key`) and tested that the document holds 30 operations. When real logging in replaces the staff key, that scheme changes too.

## Consuming the spec — Swagger UI vs. a custom portal
<!-- bite: 6c85a123-bf9c-4bb3-8d3f-fb3c9182e0bb -->

Swagger UI is a JavaScript single-page application (SPA) bundled inside the springdoc jar — it fetches `/v3/api-docs` and renders a full docs UI from that JSON, knowing nothing about Java or Spring specifically (the same UI documents a Go or Node backend, given the same spec shape). "Try it out" fires a genuine HTTP request from the browser directly at the running server, not a simulation.

A hand-built portal can do exactly the same thing — fetch `/v3/api-docs`, walk the JSON (resolving `$ref` pointers into `components.schemas` manually), and render a custom UI — trading Swagger UI's zero-maintenance battle-testing for full control over branding and layout. Both read the same spec, so they never drift apart; this is the practical value of generating the spec from code rather than hand-maintaining a YAML file that two consumers could each go stale against independently.

![One generated document with three consumers: springdoc serves the OpenAPI document, Swagger UI draws it and fires real requests, and a custom portal or a code generator reads the same JSON.](../../../images/sb5-spec-consumers.svg)

## The Java in this lesson
<!-- bite: f09f708b-8d2b-43c5-a44e-86bb4e35027e -->

1. **`restClient.post().uri(url).body(payload).retrieve().body(String.class)`**: Each step returns something you can call the next step on. Read it as a sentence: post to this address, with this body, get the answer, as text.
2. **`resolved.stream().map(...).collect(Collectors.toSet())`**: Building the present-key set before filling gaps — the line that makes "never overwrite" a property of the code rather than a promise.
3. **`Channel.VODAFONE == req.getChannel()`**: Enum comparison by identity. Constants are singletons, so `==` is the correct test (unlike strings, where it would be a bug).
4. **A `<dependency>` with its own `<version>`**: Needed for libraries whose version Spring Boot doesn't choose for you.

## Common pitfalls
<!-- bite: b8a80ea9-3bc2-4099-8363-e62ceff9f6c7 -->

1. **Pasting a Gradle line into a Maven project.** `implementation(...)` is Gradle, not Maven and not Java; in a Maven project, write the same library as a `<dependency>` block.
2. **Importing a partner's business-code dialect into your own API.** Translate at the edge. Mama Put's answers keep status plus problem `code` ([[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]]); a partner that speaks `responseCode` gets translated, not imitated.
3. **Scattering a value shim through the codebase.** Remap the stale enum value once at the boundary and log it; an `if (old || new)` in every service is the disease the shim exists to cure.
4. **Overwriting caller-supplied config while filling defaults.** Build the present-key set first. "Caller wins" only holds if the fill code checks it.
5. **Hand-maintaining a spec beside generated consumers.** Two copies drift independently. Generate from the code, snapshot for review, and let portals and generators read the one document.

## Check your understanding
<!-- bite: 7a335f53-a913-4e7a-b8f4-e28faecefc32 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a33d34e1" -->
   You find the line `implementation("org.springdoc:springdoc-openapi-starter-webmvc-ui:3.3.1")` in a tutorial. Your project uses Maven. What is wrong with pasting it as-is?

   - [x] It is Gradle's dependency spelling, not Maven's `<dependency>` block (and not Java), so write it as a `<dependency>` with the same version
   - [ ] Nothing; Maven reads `implementation(...)` as a plugin
   - [ ] Only the version format differs
   - [ ] It needs a Kotlin compiler setting in `pom.xml`

   <details><summary>Answer</summary>

   Gradle and Maven are two different build tools. The library and the version are the same; only the way you write them changes.

   </details>

2. <!-- q: exact id="88094fcd" answer="30" -->
   The contract test in API Docs with OpenAPI 2 counts the operations in the document. How many does it expect?

   <details><summary>Answer</summary>

   30: 8 menu operations under each of three mounts, plus 6 orders operations.

   </details>

3. <!-- q: open id="896ba0b6" -->
   A partner API answers `200` with `responseCode: "107"` for a refused payment. What should Mama Put's own API do with that convention?

   <details><summary>Answer</summary>

   Recognise it at the integration boundary and translate there. Mama Put's own answers keep the status-carrying problem shape with a branchable `code`; importing the partner's 200-for-everything dialect would break clients and tooling that read statuses.

   </details>

4. <!-- q: mcq id="0a349290" -->
   In the config-resolution snippet, why is the set of present keys built before any default is added?

   - [x] So filling gaps can never overwrite a caller-supplied value — "caller wins" holds by construction
   - [ ] Sets sort the keys alphabetically for display
   - [ ] The list might contain duplicates that must be removed
   - [ ] Java requires a set before adding to a list

   <details><summary>Answer</summary>

   The snippet adds a default only when its key is absent from `present`. Without that check, a later default would silently replace the caller's explicit setting.

   </details>

5. <!-- q: gap id="498ebad6" answers="RestClient" -->
   In new Spring code, the tool for calling another service, made once as a bean, is ___.

   <details><summary>Answer</summary>

   `RestClient`. Older code uses `RestTemplate`, which is deprecated since Spring 7.1.

   </details>

6. <!-- q: open id="8160252e" -->
   Old callers still send `channel: "VODAFONE"` after the rename to `TELECEL`. Where does the remap happen, and why there?

   <details><summary>Answer</summary>

   Once, at the API boundary, before business logic — keeping `VODAFONE` as a valid enum constant and remapping it (logged) so every downstream path reasons about the one canonical value. Scattering the check through services is exactly what the shim prevents.

   </details>

## Practice
<!-- bite: f2ebb4e5-9cff-4ec3-bc91-f929cd663389 -->

1. In `pom.xml`, find the springdoc `<dependency>` block and confirm its version matches the one printed above. Then open `http://localhost:8080/v3/api-docs` and count one menu path and one orders path in the document by hand.
2. Write the present-key check from the config section for a two-key example of your own (a webhook URL and a retry count): caller supplies only the URL; show the resolved list keeps the caller's URL and fills the retry default.

**Done when** the document you fetch shows both a menu and an orders operation, and your two-key resolution names which value won and which gap was filled.

## Limits and extensions
<!-- bite: 82c401ff-043f-4dac-889a-2cc04a1f2be3 -->

1. **Outbound calls here are synchronous and blocking.** `RestClient` waits for the other server, so a slow partner makes your own API slow. The payments lessons add time limits.
2. **The error table is short.** It lists the ones you meet most, not all of them.
3. **Business codes are a boundary dialect.** They describe how some existing APIs speak, never how this one answers.

## Before moving on
<!-- bite: bc6cf006-43d2-4934-8e86-898a96499922 -->

You can now recognise seven patterns in other people's APIs, and call another service with `RestClient`.

Mama Put still can't say who is calling. Everyone in the kitchen shares one key, and orders belong to nobody. The next lessons fix that, starting with passwords.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|Authentication 1: Passwords, Sessions and Tokens]]. Password hashing with a delegating encoder, sessions versus tokens chosen for a phone app, and the users and refresh-token tables.

## Related
<!-- bite: dfa155ca-2686-4b9f-91cc-aadb3a3d8c8f -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|Previous: API Docs with OpenAPI 2]]
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot & Scheduling]] — the controller layer this whole file annotates
- [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]] — the provision pattern as a normalization decision
- [[languages/01-java/01-language/02-fundamentals|Fundamentals]] — enums as a language feature, before their use here as a validation mechanism

## About this lesson
<!-- bite: 520ae722-cf28-47dc-a6f8-fb09dceba436 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 and Java 21.0.13. `RestClient` sent JSON to a small test server and got it back, and threw an exception on a 422. The config fallback kept the caller's value, filled only the gap, and worked with no config at all. An unknown enum value was refused. These were short versions of the code shown here, with records instead of getters. Not run: the business-code, `VODAFONE` and security-scheme snippets, which come from a real payments project and aren't part of Mama Put.
- **Level:** Intermediate. Lesson 26 of [[backend/frameworks/spring-boot/index|Spring Boot]], the overview note between API Docs 2 and Authentication 1. Covers outbound calls, the runtime error catalogue, config fallback and the provision pattern, enum validation shims, business codes at boundaries, and consuming one generated OpenAPI document.
