---
id: b010a9e7-2153-4d05-a031-cf44295a09e1
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

**An OpenAPI document is one JSON object that describes an API: some information about it, its paths and operations, and the shared components they refer to.**

## Before you start
<!-- bite: 944840e3-9d0d-425c-854d-abb6f6d3bcf1 -->

You should have springdoc serving the document from [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]], with `@Schema` on the view records and the version mounts of [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Versioning 2]].

After this lesson you will be able to:

1. Count this API's operations from its own route table, and pin the number with a derivation you can re-run.
2. Serve interactive docs for both versions in one document, with v1 marked deprecated.
3. Save the document as a file other tools can use, and lock it with a contract test.

## What an OpenAPI document holds
<!-- bite: 87e83a34-81f3-418b-9a12-23b08302e7a9 -->

In part 1 the records learnt to describe themselves and springdoc printed the document. So how do we serve it for both versions, and make sure it never drifts from the code? Each of the **paths** lists its operations, parameters, bodies and responses; the **components** are written once and referred to everywhere.

This is part 2 of 2. We count the operations before anyone pins them, mark v1 deprecated inside the document, save the document to the repo, and add the test that keeps it true.

## Where we stopped
<!-- bite: 16ac30b4-51ff-4d52-9e85-b92f3d78d45a -->

Part 1 gave us a served document: springdoc scans the controllers at startup and prints every path it finds. Nothing has counted those paths, v1 is not marked deprecated anywhere in the document, and the document exists only while the app runs.

## Terms used in this lesson
<!-- bite: 95d23e52-5842-4d52-936c-ea6b409a4890 -->

1. **Path**: In OpenAPI, this is one route pattern, like `/menu/{dishId}`. Under it go its **operations**: `get`, `post`, `patch`, `delete`.
2. **Operation**: This is one method on one path, with its summary, parameters, request body and responses.
3. **Component**: This is a reusable piece of the document, like the `Problem` schema, written once and referred to by `$ref` wherever it is needed.
4. **Security scheme**: This is how the document describes authentication, like "send a key in the `X-Staff-Key` header".
5. **Swagger UI**: This is a web page that reads an OpenAPI document and shows interactive docs, with a "Try it out" button for every operation.

## Step 1: count the operations before anyone pins them
<!-- bite: 4cdf1193-434f-47c1-ab16-c6a489f0aca0 -->

A pin you cannot derive is a number you cannot defend. Count this subject's route table as it stands after Versioning 2 — **the API this app serves today**, enumerated from the controller mappings themselves:

| Resource | Operations per mount | Mounts | Subtotal |
|---|---|---|---|
| Menu: list, specials, get one, add, restock batch, restock one, change, remove | 8 | legacy `/menu`, `/v1/menu`, `/v2/menu` | 24 |
| Orders: place, list (cursor), summary, get one, change status, change quantity | 6 | `/orders` only (unversioned shape) | 6 |
| **Total pinned** | | | **30** |

The enumeration, so you can check it against the code rather than trust the table: `MenuController`, `MenuV1Controller` and `MenuV2Controller` each declare the same eight handler mappings (`GET` list, `GET /specials`, `GET /{dishId}`, `POST`, `POST /restock`, `POST /{dishId}/restock`, `PATCH /{dishId}`, `DELETE /{dishId}`) under their three different class-level prefixes — eight operations, three mounts, twenty-four paths. `OrdersController` declares six (`POST`, cursor `GET`, `GET /summary`, `GET /{orderId}`, `PATCH /{orderId}/status`, `PATCH /{orderId}`). 24 + 6 = **30 operations**. (That the Flask subject pins the same 30 is a coincidence of identical route tables, each derived in its own subject — FastAPI's `122`, derived from its own much larger table at that stage of its course, is the contrast case: a pin is a count of *your* mappings, never a borrowed constant.)

Explicitly **excluded** from the pin, stated so the number means something:

- springdoc's own machinery: `/v3/api-docs` itself and `/swagger-ui.html` with its bundled assets. They belong to the documentation machinery, not to Mama Put's API, and counting them would break the pin every time the UI library changed.
- Routes that do not exist yet. The authentication routes arrive in the who-can-do-what arc, and later mounts (a payments webhook, GraphQL, gRPC, MCP, a gateway) follow this subject's mount-once honesty pattern: each is documented (or deliberately not) in its own arc, with its own surface counted then. A webhook-style route that must stay out of the public document gets excluded by springdoc's path configuration or `@Operation(hidden = true)` at that point — named now so nobody "fixes" the pin by counting machinery or future routes early.
- There is no actuator dependency in `pom.xml`, so there are no management endpoints to exclude. When one arrives (production arc), its paths join this exclusion list in the same breath.

## Step 2: serve it, with v1 marked deprecated
<!-- bite: 7888f599-9574-42dd-a3ae-f2d0868c9e37 -->

The starter already serves both halves — no wiring code at all:

- the document: `GET /v3/api-docs`, one JSON object holding **both** versions' paths (`/v1/menu/...`, `/v2/menu/...`, plus the legacy `/menu/...` alias and `/orders/...`), because path versioning puts the version in the path the scanner reads;
- the page: `GET /swagger-ui.html`, drawn from that document by the bundled UI.

Open `http://localhost:8080/swagger-ui.html` in a browser. Every menu route sits under the "Menu" tag from part 1, in all three mounts; click `GET /v2/menu`, then "Try it out": every query parameter has its own box, its default filled in, and its limits shown. Click "Execute" and the page sends a real request to your app.

Marking v1 deprecated *in the document* takes one annotation on the two v1-shaped controller classes — springdoc reads `@Deprecated` and renders those operations struck through and flagged `deprecated: true`, the same signal the `Deprecation` header of Versioning 2 sends on the wire, so the two can never disagree about which version is dying:

```java
@RestController
@RequestMapping("/v1/menu")
@Deprecated
public class MenuV1Controller { /* ... */ }
```

```java
@RestController
@RequestMapping("/menu")
@Deprecated
public class MenuController { /* ... */ }
```

(One document, two mounts flagged — the Spring-shaped alternative to the siblings' one-document-per-version is grouping configurations that split `/v3/api-docs` per version. Named, not adopted: the phone team reads one document with both prefixes visible, and the pin counts what the one document holds. If a later arc splits it, the pin splits with a derivation, not a guess.)

The security scheme is one config class: springdoc reads `@SecurityScheme` and lists the requirement the stand-in guard actually enforces, so "Try it out" can send the staff key from one Authorize box instead of per-operation fields:

```java
package com.mamaput.mamaput.shared;

import io.swagger.v3.oas.annotations.enums.SecuritySchemeIn;
import io.swagger.v3.oas.annotations.enums.SecuritySchemeType;
import io.swagger.v3.oas.annotations.security.SecurityScheme;
import org.springframework.context.annotation.Configuration;

@Configuration
@SecurityScheme(name = "staffKey", type = SecuritySchemeType.APIKEY,
        in = SecuritySchemeIn.HEADER, paramName = "X-Staff-Key",
        description = "Kitchen staff only (the stand-in guard, until authentication replaces it).")
public class OpenApiConfig {
}
```

Read it as two names: the scheme's own name, `staffKey` (what `@SecurityRequirement` refers to), and `paramName`, the header it fills — `X-Staff-Key`, matching `KitchenOnlyInterceptor`'s check exactly. When real authentication replaces the stand-in in the who-can-do-what arc, this scheme is rewritten in the same change — the document never describes a guard the code no longer has. One honesty note: tutorials circulate several attribute spellings for this annotation, and only the pinned springdoc line's own is true; the exact attributes it honours are a first-order item on this batch's live-check list, verified before this config is trusted further than the lesson's shape.

Operations that need the key carry `@SecurityRequirement(name = "staffKey")` — the menu writes, added in the Practice — and Swagger UI's Authorize button fills the header once for all of them.

## Step 3: save it as a file
<!-- bite: 88146bda-cbb6-4838-a21e-5039038c8baa -->

A served document helps humans. A committed file helps **tools and reviewers**: every API change shows up as a diff in `openapi/openapi.json` ("this pull request renames `priceNaira` in v2") before it ships. springdoc generates at runtime, so the snapshot is a fetch from a running app — `scripts/write-openapi.sh` at the project root:

```bash
#!/usr/bin/env bash
# Start the app first (./mvnw spring-boot:run), then run this script.
set -euo pipefail
mkdir -p openapi
curl -s http://localhost:8080/v3/api-docs > openapi/openapi.json
echo "wrote openapi/openapi.json"
```

```bash
chmod +x scripts/write-openapi.sh
./scripts/write-openapi.sh
npx @redocly/cli lint openapi/openapi.json
```

Two honest notes. First, regeneration needs the app running (unlike the sibling Flask subject, whose factory builds its document from fake services in-process) — springdoc's scan is startup work, and the snapshot script says so in its first comment. Second, the committed file is a *snapshot for review*, regenerated whenever routes or annotations change; the contract test below is what proves the served document still agrees with the pin when nobody remembered to snapshot.

## Step 4: the contract test
<!-- bite: 269173f1-a3ef-40ca-9708-65dbad46ca46 -->

`src/test/java/com/mamaput/mamaput/OpenApiContractTest.java` — a full-context test that asks the running app (through MockMvc, Spring's no-port HTTP harness from Testing 1's slice honesty) for its own document and pins what part 1 promised:

```java
package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

@SpringBootTest
@AutoConfigureMockMvc
class OpenApiContractTest {

    private static final Set<String> METHODS =
            Set.of("get", "post", "patch", "delete", "put");

    @Autowired
    MockMvc mockMvc;

    @Autowired
    ObjectMapper objectMapper;

    static int countOperations(JsonNode document) {
        int count = 0;
        for (JsonNode path : document.path("paths")) {
            Iterator<Map.Entry<String, JsonNode>> fields = path.fields();
            while (fields.hasNext()) {
                if (METHODS.contains(fields.next().getKey())) {
                    count++;
                }
            }
        }
        return count;
    }

    private static Set<String> properties(JsonNode document, String schemaName) {
        Set<String> names = new HashSet<>();
        document.path("components").path("schemas").path(schemaName)
                .path("properties").fieldNames()
                .forEachRemaining(names::add);
        return names;
    }

    @Test
    void documentMatchesTheRouteTable() throws Exception {
        MvcResult result = mockMvc.perform(get("/v3/api-docs"))
                .andExpect(status().isOk())
                .andReturn();
        JsonNode document = objectMapper.readTree(result.getResponse().getContentAsString());

        assertEquals(30, countOperations(document));   // 8 menu x 3 mounts + 6 orders (Step 1)

        Set<String> v1 = properties(document, "DishV1View");
        Set<String> v2 = properties(document, "DishV2View");
        assertTrue(v1.contains("priceNaira") && !v1.contains("price"), v1);
        assertTrue(v2.contains("price") && !v2.contains("priceNaira"), v2);
        assertFalse(document.path("paths").path("/v2/menu/{dishId}").path("get").isMissingNode());
        assertTrue(document.path("paths").path("/v1/menu").path("get").path("deprecated").asBoolean());
    }
}
```

This is the lock parts 1 and 2 promised: add a route without updating the derivation, or rename `priceNaira` in a presenter (or a view record), and exactly one of these assertions reddens — the count, a property set, or the deprecated flag. In CI and Deployment 1 (a production-arc lesson), CI runs this test plus a regeneration diff (`git diff --exit-code openapi/openapi.json` after `scripts/write-openapi.sh`, with the app up) on every push — the Boot-shaped version of the siblings' generated-file check. (Validating document *syntax* — is this legal OpenAPI at all? — is a linter's job, Redocly in Step 3; the contract test's job is narrower and more valuable: does it still describe *this* API, at the pinned count?)

The `30` in the test is not a magic number copied from anywhere: it is Step 1's table — 8 menu operations under each of three mounts, 6 orders operations, the docs machinery and future routes excluded by name. Change the route table and you re-derive the pin in the same change, in print, or the test refuses to compile your story.

## Seeing the document kept honest
<!-- bite: d675e924-bc57-4d83-9be3-057102170c2f -->

The document goes three places: served to people, written to files, and checked.

![Keeping the document honest: springdoc serves the document at /v3/api-docs with Swagger UI drawing it, a curl snapshot writes the committed openapi/openapi.json that a linter checks and reviewers read in diffs, and OpenApiContractTest pins the 30-operation count and the v1 and v2 dish property sets against the served document.](../../../images/sb4-docs-honest.svg)

## What the phone team gets for free
<!-- bite: 447079db-d4ba-482a-a45b-5d2b9afe9e10 -->

Because the document is a standard, other tools can use it. The phone team can generate TypeScript types for every request and response:

```bash
npx openapi-typescript http://localhost:8080/v3/api-docs -o mama-put-api.d.ts
```

Now their code knows `price.amount` is a number and `priceNaira` does not exist in v2, without anyone sending a WhatsApp message. Java clients can be generated from the same document (OpenAPI Generator's spring/java output, in the production arc's tooling) — your API's shape has become something other people's compilers can check.

## The Java in this lesson
<!-- bite: c0eec50f-e2c1-4029-a500-f185dedcba9d -->

1. **`@Deprecated` on the class**: springdoc renders every operation of a deprecated class with `deprecated: true`. One annotation carries the whole mount's retirement signal into the document — and it must be the same mounts the `DeprecationInterceptor` stamps, or the document and the wire disagree.
2. **`@SecurityScheme` on a `@Configuration` class**: An annotation-only configuration — no bean body at all. springdoc reads it at scan time and registers the scheme; Swagger UI's Authorize box fills the header from it.
3. **`path.fields()` iteration in the test**: Jackson's tree model iterates a JSON object's members in document order. Counting keys that are HTTP methods counts operations without caring which paths they sit under — then the property assertions pin the paths that matter.
4. **`@SpringBootTest` + `@AutoConfigureMockMvc`**: A full application context with MockMvc replacing the servlet container — the test exercises the real controllers, advice and springdoc scanner, on no port. Testing 1 teaches the slice choices properly; this test needs the whole context because the document *is* whole-context output.

## Your project so far
<!-- bite: 7d1e3184-89de-4e3c-b933-0eac8c19d3a0 -->

```text
mama-put/
├── openapi/
│   └── openapi.json                    ← NEW: springdoc snapshot, committed, linted, diffed
├── scripts/
│   └── write-openapi.sh                ← NEW: curl snapshot from a running app
└── src/
    ├── test/java/com/mamaput/mamaput/
    │   └── OpenApiContractTest.java     ← NEW: pins 30 operations and the v1/v2 property sets
    └── main/java/com/mamaput/mamaput/
        ├── shared/
        │   └── OpenApiConfig.java         ← NEW: @SecurityScheme staffKey (X-Staff-Key)
        └── menu/
            ├── MenuController.java        ← @Deprecated (in the document, as on the wire)
            └── v1/MenuV1Controller.java   ← @Deprecated
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 0ea2f96f-444c-46e3-8caa-b36f002ec897 -->

1. **Documenting only the happy path.** The errors are what client developers struggle with most. The `Problem` component is generated; *which* errors each operation returns, in words, is `@ApiResponse` work — start with the writes.
2. **Pinning a count nobody derived.** A bare `assertEquals(30, ...)` with no table above it rots into superstition. Derive, enumerate, exclude by name — then pin.
3. **Counting the documentation machinery.** `/v3/api-docs` and `/swagger-ui.html` are not operations. Exclude them by name, or the pin breaks when the UI library changes.
4. **Snapshotting without checking.** A committed `openapi.json` that nothing regenerates or tests is just a souvenir. The contract test (and CI's diff) is the habit; the file is its evidence.
5. **Marking deprecation in one place only.** Headers say v1 is dying; the document must say it too (`@Deprecated` on the same mounts), or the phone team reads a document that promises forever.

## Check your understanding
<!-- bite: 8e6ac8c2-1e97-4fbc-90b4-9bb47d6de462 -->

Try each one before you open the answer.

1. <!-- q: open id="f4e8542d2393" -->
   Which parts of Mama Put's OpenAPI document are written by hand, and which are generated? Why the split?

   <details><summary>Answer</summary>

   Summaries, descriptions, examples, the security scheme and the deprecated marking are written by hand (annotations), because they are decisions only a person knows. Every path, operation, parameter and data shape is generated by springdoc from the controller mappings and records, because those already exist and must stay in step with the code.

   </details>

2. <!-- q: exact id="c425ddb4bdd2" answer="30" -->
   The menu has 8 operations under each of three mounts, and orders has 6 under one mount. How many operations does the contract test pin?

   <details><summary>Answer</summary>

   30: 8 × 3 + 6. The derivation (and the named exclusions), not the number, is the contract.

   </details>

3. <!-- q: mcq id="fe6e814799c8" -->
   A teammate adds a health-check controller and the count test fails (`31 != 30`). What is the right response?

   - [x] Re-derive the pin in print: either the new route is part of the API (update the table and the pin to 31, deliberately) or it is excluded by name in the derivation
   - [ ] Delete the test — counts are brittle
   - [ ] Change the assertion to `assertTrue(count >= 30)`
   - [ ] Hide the new controller from springdoc so the number stays 30

   <details><summary>Answer</summary>

   The test failing is it working. A pin with a derivation forces the conversation — is this route API surface or machinery? — and records the answer where the next reader can audit it.

   </details>

4. <!-- q: mcq id="5a6f316e26c7" -->
   Why is `GET /v3/api-docs` itself not one of the 30 counted operations?

   - [x] It is documentation machinery served by springdoc, not a Mama Put API operation — counting it would break the pin whenever the UI library changed
   - [ ] springdoc hides it from browsers
   - [ ] It returns JSON, not an operation
   - [ ] The test cannot fetch it

   <details><summary>Answer</summary>

   The pin counts this API's surface. The document's own endpoints (and Swagger UI's assets) are excluded by name in Step 1, for exactly this reason.

   </details>

5. <!-- q: gap id="a30b636d9341" answers="operations|operation" -->
   In OpenAPI, each path holds its ___, one method on one path with its parameters, body and responses.

   <details><summary>Answer</summary>

   Operations.

   </details>

6. <!-- q: open id="60db1bd8fd55" -->
   How does committing `openapi/openapi.json` help catch a breaking change?

   <details><summary>Answer</summary>

   Regenerating the snapshot changes the file whenever the API changes, so the pull request's diff shows "this removes `portionsLeft` from v2" before it ships. A reviewer can stop it, or insist on a new version, before customers meet it.

   </details>

## Practice
<!-- bite: 04ff23f9-3628-4ae8-a000-4d8f2adbd95a -->

1. Add `@Operation(summary = ...)` to the remaining menu and orders operations, and `@ApiResponse` error documentation to the writes (`401` wrong staff key, `404` dish not found, `409 dish-has-orders`, the `422` order refusals).
2. Add `@SecurityRequirement` naming the staff-key scheme to the write operations, and confirm Swagger UI's Authorize box fills `X-Staff-Key` once for all of them.
3. Run `scripts/write-openapi.sh` and `npx @redocly/cli lint openapi/openapi.json`, fix every error it reports, then rename a field in `DishV2View` in a scratch copy and watch the contract test and the git diff both redden — then put it back.

**Done when** the UI shows menu and orders for both versions with v1 struck through as deprecated, "Try it out" places an order with the Authorize box filled, the linter reports no errors, and the diff after the field rename shows exactly that field.

## Before moving on
<!-- bite: ca449b83-f606-4a4f-8071-4b59273cefed -->

Mama Put API now describes itself: the document is generated from the controllers it documents, served for both versions with v1 marked deprecated, snapshotted into the repo, and pinned by a test at 30 derived operations.

Look at the `security` lines you just wrote, though: `X-Staff-Key`. One shared secret, the same for every cook, that never expires, written into the docs for anyone to see is in the header. And customers have no accounts at all: anyone can see any order by guessing its id. Real backends know *who* is calling. That is authentication — and before it, a short overview note gathers the API-design patterns this arc produced.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|API Design & Documentation]]. The overview note: patterns from the sandbox years, read beside what this arc built in Spring idiom.

## Related
<!-- bite: e09fd67c-1032-489c-be7c-1896c754ddbc -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|Previous: API Docs with OpenAPI 1]]
- [[backend/frameworks/fastapi/index|FastAPI]] — generates OpenAPI from type hints automatically, for comparison

## About this lesson
<!-- bite: 8856d3f2-c985-4c7a-8014-6717ab253d6b -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/03-designing-the-api-properly/024-api-docs-2|API Docs with OpenAPI 2: Building, Serving and Checking the Document]]. Written from that lesson in Spring idiom (one springdoc document for both versions where Express builds one per version, a curl snapshot script where Flask builds its document in-process from fake services, a JUnit contract test over MockMvc where the siblings use script-style checks), and not run as a whole. The operation count was derived by enumerating this subject's own handler mappings and verified against a scratch stub tree built to this lesson's end state (30 mappings: 24 menu across three mounts, 6 orders), and every class printed here was compiled against hand-written stubs (including stub springdoc annotations, MockMvc and JUnit) with the local Java 21, with the contract test's counting logic executed over a modelled document in a scratch harness — but no Maven resolution, no springdoc scan, no emitted JSON and no HTTP answer was observed, there being no Spring jars locally and no network installs; the `@SecurityScheme` attribute spellings and `@Deprecated` handling are first-order items on this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 25, part 2 of 2 on API docs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers deriving and pinning the 30-operation count with named exclusions, serving one document and Swagger UI for both versions with v1 deprecated in it, the staff-key security scheme, committed spec snapshots, linting with Redocly, a MockMvc contract test, and client type generation.
