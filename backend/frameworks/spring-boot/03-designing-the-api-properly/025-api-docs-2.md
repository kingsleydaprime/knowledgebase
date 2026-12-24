---
id: b010a9e7-2153-4d05-a031-cf44295a09e1
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

**An OpenAPI document is one JSON object that describes an API: some information about it, its paths and operations, and the shared components they refer to.**

## Before you start
<!-- bite: 944840e3-9d0d-425c-854d-abb6f6d3bcf1 -->

You should have springdoc serving the document from [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]], with `@Schema` on the view records and the version mounts of [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Versioning 2]].

After this lesson you will be able to:

1. Count this API's operations, and test that the document holds exactly that many.
2. Serve interactive docs for both versions in one document, with v1 marked deprecated.
3. Save the document as a file other tools can use, and lock it with a contract test.

## What an OpenAPI document holds
<!-- bite: 87e83a34-81f3-418b-9a12-23b08302e7a9 -->

In part 1 the records learnt to describe themselves and springdoc printed the document. So how do we serve it for both versions, and make sure it never drifts from the code? Each of the **paths** lists its operations, parameters, bodies and responses; the **components** are written once and referred to everywhere.

This is part 2 of 2. We count the operations, mark v1 deprecated inside the document, save the document to the repo, and add the test that keeps it true.

## Where we stopped
<!-- bite: 16ac30b4-51ff-4d52-9e85-b92f3d78d45a -->

Part 1 gave us a served document: springdoc reads the controllers and prints every path it finds. Nothing has counted those paths, v1 is not marked deprecated anywhere in the document, and the document exists only while the app runs.

## Terms used in this lesson
<!-- bite: 95d23e52-5842-4d52-936c-ea6b409a4890 -->

1. **Path**: In OpenAPI, this is one route pattern, like `/menu/{dishId}`. Under it go its **operations**: `get`, `post`, `patch`, `delete`.
2. **Operation**: This is one method on one path, with its summary, parameters, request body and responses.
3. **Component**: This is a reusable piece of the document, like the `Problem` schema, written once and referred to by `$ref` wherever it is needed.
4. **Security scheme**: This is how the document describes authentication, like "send a key in the `X-Staff-Key` header".
5. **Swagger UI**: This is a web page that reads an OpenAPI document and shows interactive docs, with a "Try it out" button for every operation.

## Step 1: count the operations
<!-- bite: 4cdf1193-434f-47c1-ab16-c6a489f0aca0 -->

How many operations should the document have? Count them in the code first, so that you can check the tool:

| Controller | Operations | Addresses | Total |
|---|---|---|---|
| Menu: list, specials, get one, add, restock many, restock one, change, remove | 8 | `/menu`, `/v1/menu`, `/v2/menu` | 24 |
| Orders: place, list, summary, get one, change status, change quantity | 6 | `/orders` | 6 |
| **All** | | | **30** |

springdoc's own addresses, `/v3/api-docs` and `/swagger-ui.html`, aren't in the document, because they aren't part of Mama Put's API. When you add a route later, this number changes, and the test in Step 4 will remind you.

## Step 2: serve it, with v1 marked deprecated
<!-- bite: 7888f599-9574-42dd-a3ae-f2d0868c9e37 -->

springdoc already serves both:

- the document: `GET /v3/api-docs`, one JSON object holding **both** versions' paths (`/v1/menu/...`, `/v2/menu/...`, plus the legacy `/menu/...` alias and `/orders/...`), because the version is in the path;
- the page: `GET /swagger-ui.html`, drawn from that document by the bundled UI.

Open `http://localhost:8080/swagger-ui.html` in a browser. Every menu route sits under "Menu", with all three addresses together. Click `GET /v2/menu`, then "Try it out": every query parameter has its own box, its default filled in, and its limits shown. Click "Execute" and the page sends a real request to your app.

To mark v1 deprecated in the document, put Java's own `@Deprecated` on the two old controllers. springdoc adds `"deprecated": true` to each of their operations, and Swagger UI crosses them out:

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

The document should also say how to send the staff key. That's one small class, `shared/OpenApiConfig.java`:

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

There are two names here. `staffKey` is what we call this rule inside the document. `X-Staff-Key` is the header it fills, the same one `KitchenOnlyInterceptor` checks.

An operation that needs the key gets `@SecurityRequirement(name = "staffKey")`. You add those in the Practice. Then you type the key once, in Swagger UI's "Authorize" box, and it's sent with every such operation.

## Step 3: save it as a file
<!-- bite: 88146bda-cbb6-4838-a21e-5039038c8baa -->

A served document helps humans. A committed file helps **tools and reviewers**: every API change shows up as a diff in `openapi/openapi.json` ("this pull request renames `priceNaira` in v2") before it ships. springdoc writes the document while the app runs, so we fetch it from the running app with a small script, `scripts/write-openapi.sh`:

```bash
#!/usr/bin/env bash
# Start the app first (./mvnw spring-boot:run), then run this script.
set -euo pipefail
mkdir -p openapi
curl -sf http://localhost:8080/v3/api-docs | python3 -m json.tool --no-ensure-ascii > openapi/openapi.json
echo "wrote openapi/openapi.json"
```

```bash
chmod +x scripts/write-openapi.sh
./scripts/write-openapi.sh
npx @redocly/cli lint openapi/openapi.json
```

`python3 -m json.tool` puts each field on its own line, so a change is easy to see. The last command runs **Redocly**, a **linter**: a program that reads a file and lists what's wrong or missing. The first time, it finds 58 errors, and all of them are two kinds: 28 operations have no summary, and none of the 30 says whether it needs a key. Fixing those is Practice.

Run the script again whenever you change the API.

## Step 4: the contract test
<!-- bite: 269173f1-a3ef-40ca-9708-65dbad46ca46 -->

One test asks the app for its own document and checks it. `src/test/java/com/mamaput/mamaput/OpenApiContractTest.java`:

```java
package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@SpringBootTest
@AutoConfigureMockMvc
class OpenApiContractTest {

    private static final Set<String> METHODS = Set.of("get", "post", "put", "patch", "delete");

    @Autowired
    MockMvc mockMvc;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void documentMatchesTheRoutes() throws Exception {
        String json = mockMvc.perform(get("/v3/api-docs"))
                .andReturn().getResponse().getContentAsString();
        JsonNode document = objectMapper.readTree(json);

        int operations = 0;
        for (JsonNode path : document.path("paths")) {
            for (String name : path.propertyNames()) {
                if (METHODS.contains(name)) {
                    operations++;
                }
            }
        }
        assertEquals(30, operations);   // 8 menu x 3 mounts + 6 orders (Step 1)

        assertEquals(Set.of("id", "name", "priceNaira", "available", "portionsLeft"),
                fieldsOf(document, "DishV1View"));
        assertEquals(Set.of("id", "name", "price", "available", "portionsLeft"),
                fieldsOf(document, "DishV2View"));
        assertTrue(document.at("/paths/~1v1~1menu/get/deprecated").asBoolean());
        assertTrue(document.at("/paths/~1v2~1menu/get/deprecated").isMissingNode());
    }

    private static Set<String> fieldsOf(JsonNode document, String schema) {
        return new TreeSet<>(document.at("/components/schemas/" + schema + "/properties").propertyNames());
    }
}
```

Now a change to the API can't slip through. Add a route, and the count is wrong. Rename a field in a view record, and its list of fields is wrong. We renamed `price` to `cost`, and the test said:

```text
expected: <[available, id, portionsLeft, price, name]> but was: <[available, cost, id, name, portionsLeft]>
```

If you *meant* the change, update the test. If you didn't, you just saved the phone team from a broken app.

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

Now their code knows `price.amount` is a number and `priceNaira` does not exist in v2, without anyone sending a WhatsApp message. Other tools write whole clients, in Java and many other languages.

## The Java in this lesson
<!-- bite: c0eec50f-e2c1-4029-a500-f185dedcba9d -->

1. **`@Deprecated` on the class**: It marks every operation of the class. Put it on the same controllers that `DeprecationInterceptor` watches, so the document and the headers agree. Java now also warns you when other code uses the class.
2. **`@SecurityScheme` on a `@Configuration` class**: An annotation-only configuration — no bean body at all. springdoc reads the annotation, and that's all this class is for.
3. **`JsonNode`, `propertyNames()` and `at("/...")`**: `JsonNode` is JSON you can walk through. `propertyNames()` lists an object's keys. `at` jumps to one place; inside it, a `/` in a name is written `~1`, so `/v1/menu` becomes `~1v1~1menu`.
4. **`@SpringBootTest` + `@AutoConfigureMockMvc`**: Starts the whole app, but sends it pretend requests instead of opening a port.

## Your project so far
<!-- bite: 7d1e3184-89de-4e3c-b933-0eac8c19d3a0 -->

```text
mama-put/
├── openapi/
│   └── openapi.json                    ← NEW: the document, saved from the running app
├── scripts/
│   └── write-openapi.sh                ← NEW: saves the document
└── src/
    ├── test/java/com/mamaput/mamaput/
    │   └── OpenApiContractTest.java     ← NEW: 30 operations, and the exact fields of v1 and v2
    └── main/java/com/mamaput/mamaput/
        ├── shared/
        │   └── OpenApiConfig.java         ← NEW: @SecurityScheme staffKey (X-Staff-Key)
        └── menu/
            ├── MenuController.java        ← @Deprecated 
            └── v1/MenuV1Controller.java   ← @Deprecated
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 0ea2f96f-444c-46e3-8caa-b36f002ec897 -->

1. **Documenting only the happy path.** The errors are what client developers struggle with most. springdoc doesn't know them, so add them with `@ApiResponse`. Start with the writes.
2. **Changing the 30 without thinking.** When the test fails, first find out which operation is new or gone. Then change the number.
3. **Counting the documentation machinery.** `/v3/api-docs` and `/swagger-ui.html` are not operations. They're the tool's own addresses, not Mama Put's.
4. **Saving the file once and forgetting it.** Run the script again whenever the API changes.
5. **Marking deprecation in one place only.** Headers say v1 is dying; the document must say it too (`@Deprecated` on the same controllers).

## Check your understanding
<!-- bite: 8e6ac8c2-1e97-4fbc-90b4-9bb47d6de462 -->

Try each one before you open the answer.

1. <!-- q: open id="f4e8542d2393" -->
   Which parts of Mama Put's OpenAPI document are written by hand, and which are generated? Why the split?

   <details><summary>Answer</summary>

   Summaries, descriptions, examples, the security scheme and the deprecated marking are written by hand (annotations), because only a person knows them. So are the errors. Every path, operation, parameter and data shape is written by springdoc from the controllers and records, because those are already in the code.

   </details>

2. <!-- q: exact id="c425ddb4bdd2" answer="30" -->
   The menu has 8 operations under each of three mounts, and orders has 6 under one mount. How many operations does the contract test expect?

   <details><summary>Answer</summary>

   30: 8 × 3 + 6.

   </details>

3. <!-- q: mcq id="fe6e814799c8" -->
   A teammate adds a health-check controller and the count test fails (`31 != 30`). What is the right response?

   - [x] Decide whether the new route belongs in the public document. If it does, change the number to 31. If not, hide it from the document
   - [ ] Delete the test, because counting is a bad idea
   - [ ] Change the assertion to `assertTrue(count >= 30)`
   - [ ] Remove the health check

   <details><summary>Answer</summary>

   The test did its job: it made you stop and decide. `@Operation(hidden = true)` keeps a route out of the document.

   </details>

4. <!-- q: mcq id="5a6f316e26c7" -->
   Why isn't `GET /v3/api-docs` itself one of the 30 operations?

   - [x] It belongs to springdoc, not to Mama Put's API, and springdoc leaves it out of the document
   - [ ] springdoc hides it from browsers
   - [ ] It returns JSON, not an operation
   - [ ] The test cannot fetch it

   <details><summary>Answer</summary>

   The document describes our API, not the tool that wrote it.

   </details>

5. <!-- q: gap id="a30b636d9341" answers="operations|operation" -->
   In OpenAPI, each path holds its ___, one method on one path with its parameters, body and responses.

   <details><summary>Answer</summary>

   Operations.

   </details>

6. <!-- q: open id="60db1bd8fd55" -->
   How does committing `openapi/openapi.json` help catch a breaking change?

   <details><summary>Answer</summary>

   Running the script again changes the file whenever the API changes, so the list of changes shows "this removes `portionsLeft` from v2" before it ships. A reviewer can stop it, or insist on a new version, before customers meet it.

   </details>

## Practice
<!-- bite: 04ff23f9-3628-4ae8-a000-4d8f2adbd95a -->

1. Add `@Operation(summary = ...)` to the other menu and orders operations.
2. Add `@SecurityRequirement(name = "staffKey")` to every menu write. On the operations that need no key, put `@SecurityRequirements` with nothing in it, which says "open to everyone". Check that Swagger UI's Authorize box fills `X-Staff-Key`.
3. Run `scripts/write-openapi.sh` and `npx @redocly/cli lint openapi/openapi.json`, fix every error it reports, then rename a field in `DishV2View` and watch the contract test fail. Put it back.
4. Document one error: a dish that doesn't exist. As soon as you list one answer yourself, springdoc stops adding the `200`, so list both:

   ```java
   @ApiResponse(responseCode = "200", useReturnTypeSchema = true)
   @ApiResponse(responseCode = "404", description = "No dish has this id",
           content = @Content(mediaType = "application/problem+json",
                   schema = @Schema(implementation = Problem.class)))
   ```

**Done when** the UI shows menu and orders for both versions with v1 struck through as deprecated, "Try it out" places an order with the Authorize box filled, the linter reports no errors, and renaming a field makes the contract test fail.

## Before moving on
<!-- bite: ca449b83-f606-4a4f-8071-4b59273cefed -->

Mama Put API now describes itself: the document is generated from the controllers it documents, served for both versions with v1 marked deprecated, saved as a file, and checked by a test.

Look at the `security` lines you just wrote, though: `X-Staff-Key`. One shared secret, the same for every cook, that never expires, written into the docs for anyone to see is in the header. And customers have no accounts at all: anyone can see any order by guessing its id. Real backends know *who* is calling. That's authentication. Before it comes one short lesson on patterns you'll meet in other people's APIs.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|API Design & Documentation]]. Calling another service, common errors, and how other APIs speak.

## Related
<!-- bite: e09fd67c-1032-489c-be7c-1896c754ddbc -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|Previous: API Docs with OpenAPI 1]]
- [[backend/frameworks/fastapi/index|FastAPI]] — generates OpenAPI from type hints automatically, for comparison

## About this lesson
<!-- bite: 8856d3f2-c985-4c7a-8014-6717ab253d6b -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6, with springdoc 3.3.1. The contract test passes, and fails when `price` is renamed. Exactly the operations under `/menu` and `/v1/menu` are marked deprecated. The script saved the file, `openapi-typescript` 7.13.0 wrote its types from the document, and Redocly found the 58 errors. With practice tasks 1, 2 and 4 done, Redocly said the file was valid, with warnings only. Not checked: the Swagger UI page in a browser (only that it opens), and its Authorize box.
- **Level:** Intermediate. Lesson 25, part 2 of 2 on API docs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers counting the 30 operations, serving one document and Swagger UI for both versions with v1 deprecated in it, the staff-key security scheme, committed spec snapshots, linting with Redocly, a MockMvc contract test, and client type generation.
