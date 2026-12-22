---
id: 2d058202-4d12-454b-a6a9-8721f3ae9e61
---

# API Design & Documentation

**API design patterns are proven ways of shaping an API's calls, errors, settings and documentation so every client can rely on it.**

## Before you start
<!-- bite: c19cf225-c539-4e63-9faa-307f02139a76 -->

You should have the documented v1 and v2 API from [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]], with springdoc serving one document at the pinned count of 30 operations.

After this lesson you will be able to:

1. Recognise seven design patterns from the sandbox years, and say where this subject already uses each one or deliberately does not.
2. Tell the difference between this subject's chosen error dialect (a status-carrying problem) and the business-code convention existing fintech APIs speak.
3. Add the mailing-address pieces of this subject's idiom — Maven dependency blocks, Java usage — wherever the overview's sandbox spelling differs.

## What API design patterns are
<!-- bite: 7f9ebd20-e8cd-440c-ba63-bad3774ed215 -->

API Docs with OpenAPI 2 ended with a documented, counted API and one shared staff key standing in for authorship. So what general API-design patterns did the sandbox years actually teach, and how do they read beside the Mama Put API this arc built? Seven of them came out of a real payments sandbox: outbound calls, a catalogue of runtime errors, config fallbacks, enum validation, business codes, OpenAPI and a docs portal. None of them changes Mama Put's code; they are the shelf the next arc (who can do what) will keep reaching for, read beside what the listing, versioning and docs arcs already settled.

One spelling correction, said once here so the sections can stay as written: the sandbox snippet in the OpenAPI section arrived in Kotlin-flavoured Gradle (`implementation(...)`). This subject builds with Maven, so that block is converted below to a Maven `<dependency>` plus Java usage — the same library, this subject's dialect, no re-derivation. The springdoc version it names (`2.8.9`) is the version [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]] already decided aloud; that decision stands.

![The overview note as a map: seven kept sections from the outbound RestTemplate bean through config fallback, enum shims and business codes to springdoc generating the document this subject counted at 30 operations.](../../../images/sb5-overview-patterns.svg)

## Where we stopped
<!-- bite: d2356cae-3fa9-4708-a943-804021437bad -->

API Docs with OpenAPI 2 left three honest edges:

1. The document describes a guard (`X-Staff-Key`) that is a stand-in, not authorship.
2. Customers have no accounts, so nobody can say whose order anything is.
3. Several patterns the sandbox relied on daily — outbound calls, value shims, config fallback — have no home yet in this subject's telling, even where its code already embodies them.

This note gathers those patterns before the who-can-do-what arc needs authorship, permissions and tokens.

## Terms used in this lesson
<!-- bite: ea925779-f421-4609-8503-247b708ad407 -->

1. **Outbound call**: A request your server sends to another service, as opposed to one it answers. Webhooks and payment providers live here.
2. **Provision pattern**: Registering a caller's configuration once (a webhook address, retry limits), then resolving it by lookup on each operation instead of carrying it on every request.
3. **Migration shim**: A small translation at the API boundary that absorbs a caller's stale vocabulary (an old enum name) and hands downstream code one canonical value.
4. **Business code**: A code in the response body (a `responseCode` field) carrying the outcome, instead of the HTTP (hypertext transfer protocol) status alone.

## RestTemplate — outbound HTTP calls
<!-- bite: 24980ee6-7c93-4d6d-8f56-b1ea09584c98 -->

Spring's built-in synchronous HTTP (hypertext transfer protocol) client, used for calling out to another service (e.g. firing a webhook after processing completes):

```java
HttpHeaders headers = new HttpHeaders();
headers.setContentType(MediaType.APPLICATION_JSON);
HttpEntity<Object> entity = new HttpEntity<>(payload, headers);
ResponseEntity<String> response = restTemplate.exchange(url, HttpMethod.POST, entity, String.class);
```

Defined once as a `@Bean` and injected wherever needed, same as any other Spring-managed dependency (see [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot]]).

One modernising note, stated rather than smuggled: `RestTemplate` remains the sandbox's outbound shape and works on this subject's line, but Spring's newer fluent `RestClient` is the successor spelling for new code. Mama Put's own outbound calls (Paystack, webhooks) arrive in the payments arc, where the choice is made aloud against that arc's needs; this section keeps the pattern — one injected bean, one exchange call — which survives either spelling.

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

Read this table beside the advice doors ([[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2]]): in this subject most rows already arrive as named problems (`malformed-json`, `invalid-request`) rather than raw exceptions. The catalogue's job is recognition — which row you are looking at — before the door's answer.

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

This is a **value migration shim** — absorbing a caller's stale vocabulary at the API boundary so every downstream code path only ever has to reason about one canonical value, instead of scattering `if (x == OLD || x == NEW)` checks throughout the codebase.

This subject already leans on the first half of this pattern — typed enums and records at the door ([[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1]] starts it, and the versioning presenters carry it) — and the who-can-do-what arc will lean on enum `Role` and `Action` the same way.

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

`springdoc-openapi` generates this spec **from your code** at startup — no YAML hand-written — by scanning `@RestController` classes, reading each mapped method's parameters and `@RequestBody` DTO, and serving the result at `/v3/api-docs`. This subject's spelling of that one line is Maven, in `pom.xml` beside the web starter — the version [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]] pinned (version managed here explicitly, because the Boot parent does not manage springdoc's version):

```xml
<dependency>
    <groupId>org.springdoc</groupId>
    <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
    <version>2.8.9</version>
</dependency>
```

Swagger UI ships at `/swagger-ui.html` with the starter, exactly as the sandbox line promised. (The sandbox original printed this dependency in Kotlin-flavoured Gradle; nothing about the library changed in the conversion.)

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
@SecurityScheme(name = "x-transflowId", type = SecuritySchemeType.APIKEY, in = SecuritySchemeIn.HEADER)
```

paired with `.addSecurityItem(new SecurityRequirement().addList("x-transflowId"))` on the spec's `@Bean` definition, and `@Parameter(hidden = true)` on the corresponding `@RequestHeader` parameters so they don't also appear as redundant per-endpoint fields.

This subject's own security scheme already lives in that shape: [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2]] registered the stand-in `staffKey` scheme (`X-Staff-Key`) and pinned the document at 30 operations. The who-can-do-what arc rewrites that scheme for bearer tokens in the same change that replaces the stand-in guard — the document never describes a guard the code no longer has.

## Consuming the spec — Swagger UI vs. a custom portal
<!-- bite: 6c85a123-bf9c-4bb3-8d3f-fb3c9182e0bb -->

Swagger UI is a JavaScript single-page application (SPA) bundled inside the springdoc jar — it fetches `/v3/api-docs` and renders a full docs UI from that JSON, knowing nothing about Java or Spring specifically (the same UI documents a Go or Node backend, given the same spec shape). "Try it out" fires a genuine HTTP request from the browser directly at the running server, not a simulation.

A hand-built portal can do exactly the same thing — fetch `/v3/api-docs`, walk the JSON (resolving `$ref` pointers into `components.schemas` manually), and render a custom UI — trading Swagger UI's zero-maintenance battle-testing for full control over branding and layout. Both read the same spec, so they never drift apart; this is the practical value of generating the spec from code rather than hand-maintaining a YAML file that two consumers could each go stale against independently.

![One generated document with three consumers: springdoc serves the OpenAPI document, Swagger UI draws it and fires real requests, and a custom portal or a code generator reads the same JSON.](../../../images/sb5-spec-consumers.svg)

## The Java in this lesson
<!-- bite: f09f708b-8d2b-43c5-a44e-86bb4e35027e -->

1. **`restTemplate.exchange(url, HttpMethod.POST, entity, String.class)`**: One call stating the address, the verb, the body-with-headers entity and the expected answer type. The bean is defined once and injected (seen in [Spring Boot & Scheduling]).
2. **`resolved.stream().map(...).collect(Collectors.toSet())`**: Building the present-key set before filling gaps — the line that makes "never overwrite" a property of the code rather than a promise.
3. **`Channel.VODAFONE == req.getChannel()`**: Enum comparison by identity. Constants are singletons, so `==` is the correct test (unlike strings, where it would be a bug).
4. **A `<dependency>` block with an explicit `<version>`**: Maven's spelling of "this library, this pinned line" — the conversion this lesson made from the sandbox's Gradle line, with the version itself decided in API Docs with OpenAPI 1.

## Common pitfalls
<!-- bite: b8a80ea9-3bc2-4099-8363-e62ceff9f6c7 -->

1. **Reading a sandbox snippet's build dialect as your own.** `implementation(...)` is Gradle, not Maven and not Java; converting the dependency spelling (as the OpenAPI section now does) is part of adopting any pattern from another project.
2. **Importing a partner's business-code dialect into your own API.** Translate at the edge. Mama Put's answers keep status plus problem `code` ([[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]]); a partner that speaks `responseCode` gets translated, not imitated.
3. **Scattering a value shim through the codebase.** Remap the stale enum value once at the boundary and log it; an `if (old || new)` in every service is the disease the shim exists to cure.
4. **Overwriting caller-supplied config while filling defaults.** Build the present-key set first. "Caller wins" only holds if the fill code checks it.
5. **Hand-maintaining a spec beside generated consumers.** Two copies drift independently. Generate from the code, snapshot for review, and let portals and generators read the one document.
6. **Treating the error catalogue as the design.** Recognition ("which row am I in?") is useful; the design is the doors ([[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2]]). Catalogue first, doors second, never the reverse.

## Check your understanding
<!-- bite: 7a335f53-a913-4e7a-b8f4-e28faecefc32 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a33d34e1" -->
   The sandbox line `implementation("org.springdoc:springdoc-openapi-starter-webmvc-ui:2.8.9")` appears in a Maven project. What is wrong with pasting it as-is?

   - [x] It is Gradle's dependency spelling, not Maven's `<dependency>` block (and not Java) — convert it, keeping the pinned version
   - [ ] Nothing; Maven reads `implementation(...)` as a plugin
   - [ ] Only the version format differs
   - [ ] It needs a Kotlin compiler setting in `pom.xml`

   <details><summary>Answer</summary>

   Build dialects do not transfer by pasting. This subject's spelling is the Maven block printed in the OpenAPI section; the library and its pinned `2.8.9` version are unchanged by the conversion.

   </details>

2. <!-- q: exact id="88094fcd" answer="30" -->
   API Docs with OpenAPI 2 pinned this API's document. How many operations does that pin count?

   <details><summary>Answer</summary>

   30: 8 menu operations under each of three mounts, plus 6 orders operations, derived in that lesson. This overview links the pin; it does not re-derive it.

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

5. <!-- q: gap id="498ebad6" answers="RestTemplate" -->
   The sandbox's outbound caller, defined once as a bean and injected, is Spring's ___.

   <details><summary>Answer</summary>

   `RestTemplate`. The pattern — one injected `@Bean`, one `exchange(...)` call — is what survives any later spelling change.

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

1. **Outbound calls here are synchronous and blocking.** `RestTemplate.exchange` holds the request thread for the whole call. Asynchronous successors and timeout discipline belong to the payments and webhooks arcs, where Mama Put's real outbound calls live.
2. **The catalogue is recognition, not coverage.** New failure shapes earn new advice doors in the errors vocabulary, not new rows pasted from memory.
3. **Business codes are a boundary dialect.** They describe how some existing APIs speak, never how this one answers.

## Before moving on
<!-- bite: bc6cf006-43d2-4934-8e86-898a96499922 -->

Mama Put API now has its pattern shelf in order: outbound calls, the error catalogue, config fallback, enum shims, the business-code convention recognised at boundaries, and one generated document its consumers all read. The sections kept their sandbox order and bite ids; the spellings now match this subject (Maven, Java, the pinned springdoc line from API Docs 1, the problem dialect from Errors 1).

What the shelf still cannot do is say who is calling. The staff key legitimises writes without identifying anyone, and orders belong to nobody. That is the who-can-do-what arc's first job, starting with the passwords themselves.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/026-authentication-1|Authentication 1: Passwords, Sessions and Tokens]]. Password hashing with a delegating encoder, sessions versus tokens chosen for a phone app, and the users and refresh-token tables.

## Related
<!-- bite: dfa155ca-2686-4b9f-91cc-aadb3a3d8c8f -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-2|Previous: API Docs with OpenAPI 2]]
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot & Scheduling]] — the controller layer this whole file annotates
- [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|Persistence & Data Modeling]] — the provision pattern as a normalization decision
- [[languages/01-java/01-language/02-fundamentals|Fundamentals]] — enums as a language feature, before their use here as a validation mechanism

## About this lesson
<!-- bite: 520ae722-cf28-47dc-a6f8-fb09dceba436 -->

- **Not run yet:** brought to the standard keeping its sections (batch-1 precedent: question line, Before/What/Terms front matter, pictures, a six-item pitfalls list, a tagged six-question quiz, Practice with Done when, Limits, Previous/Next hand-off; all eight original sections and their bite ids kept in order, bodies corrected where the sandbox spelling or this subject's settled choices required it — the Kotlin-flavoured Gradle line converted to this subject's Maven block at the pin [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1]] decided (`2.8.9`), the business-code section reconciled with the status-carrying problem dialect from [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]], and a `RestClient` successor note added without changing the pattern). The outbound `RestTemplate` snippet and the springdoc serving claim were not run against a real Boot app by the author (no Maven or Spring jars locally); springdoc's exact behaviour is already queued as live-check entry 152, and this batch adds no new framework claim beyond the conversion. The source paragraph that headed the stub-era note is folded into this About: merged originally from a payments sandbox's design and OpenAPI notes, with its custom docs-portal material summarised in the Consuming section above.
- **Level:** Intermediate. Lesson 25 of [[backend/frameworks/spring-boot/index|Spring Boot]], the overview note between API Docs 2 and Authentication 1. Covers outbound calls, the runtime error catalogue, config fallback and the provision pattern, enum validation shims, business codes at boundaries, and consuming one generated OpenAPI document.
