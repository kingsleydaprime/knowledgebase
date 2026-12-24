---
id: adcfe5f2-4e0f-409e-8c23-c431e58715c6
---

# API Docs with OpenAPI 1: Schemas That Describe Themselves

**API documentation tells the people who use your API what it can do: every route, what to send, what comes back, and what each error means.**

## Before you start
<!-- bite: 23bee509-aeaf-46f6-ba9a-722eb0c67309 -->

You should have v1 and v2 running side by side from [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Versioning 2]]. The operation count pinned there — 30 — is this lesson's neighbour and the next lesson's contract.

After this lesson you will be able to:

1. Say what an OpenAPI document holds, and which parts of it springdoc-openapi generates from the code.
2. Attach descriptions and examples to records with `@Schema`, so the generated document carries them.
3. Serve the generated document at `/v3/api-docs` with Swagger UI at `/swagger-ui.html`.

## What API docs and OpenAPI are
<!-- bite: 2a3979d8-39f7-4a75-9b61-270a54e4d598 -->

The phone team keeps asking on WhatsApp what v2 looks like. Every answer already exists, in our controllers and records. So how do we turn those records into documentation that can never fall out of date? OpenAPI is the standard file format for that description, so tools can read it too: they can draw a docs website, let you try requests in the browser, and even write client code for you. If you have ever used a "Try it out" button on a developer website, or seen a page with every endpoint listed in green and blue boxes, that was almost certainly drawn from an OpenAPI file.

This is part 1 of 2. Here the records learn to describe themselves and springdoc prints the document from the controllers. Part 2 serves it properly for both versions, counts its operations against a pin of 30, and keeps it honest in the repo.

## Choosing the generator, out loud
<!-- bite: a8911300-8234-4245-812d-43923d86ac56 -->

Boot generates **no** OpenAPI document by itself — `spring-boot-starter-webmvc` serves routes, not descriptions of them. The three honest options, as this subject sees them:

1. **springdoc-openapi (this subject's choice).** Boot's ecosystem incumbent: one dependency, and at startup it scans the `@RestController` mappings, reads handler parameters and `@RequestBody` records, turns Bean Validation constraints into JSON Schema limits, and serves the assembled document at `/v3/api-docs` with Swagger UI at `/swagger-ui.html`. It is generation *from the route table* — add a handler method and the document grows it — which is the property that matters. Its costs are real and named below: the document exists only while the app runs (part 2 snapshots it to a file for review), schemas for `Map`-typed corners stay vague, and the exact emitted keys are a live check on this batch's list.
2. **A hand-maintained spec builder** (a function returning the whole document as data, as the Express subject does). Total control, no dependency — and every shape is a second copy maintained by memory. It has one virtue springdoc lacks: the document is one readable file with hand-written error meanings per operation. It loses on the property above: nothing connects it to the handler mappings, so a forgotten route is a silently missing page.
3. **Generating from the records alone, without a scanner.** Tempting, because our records already carry the shapes — and incomplete as the whole answer: records do not know their routes, status codes or which endpoints need the staff key. We use record-derived schemas *inside* option 1, where the scanner supplies the routes around them.

**The coupling failure mode, named now because part 2 exists to catch it:** springdoc reads the *declared* return and parameter types. Rename `priceNaira` in `DishV1View` and the document follows (the record changed) — but present a dish through a `Map` (field-picked list items) and the document describes the declared view while the wire carries a subset. Worse, a handler declared to return `Envelope<List<?>>` would be documented as a list of unknown objects. Our versioned controllers declare their view types, which is why part 1 chose typed presenters; the contract test in part 2 pins the property sets so a drift becomes a red test instead of a wrong WhatsApp answer. Generated-from-code narrows the gap; it does not close it. Anyone who tells you their docs "cannot drift" is selling something.

## Where we stopped
<!-- bite: b81c4397-166d-43d6-b427-720dcd4d0515 -->

Versioning 2 ended with the phone app team asking us on WhatsApp what v2 looks like. Count what they would have to know, just for the menu:

1. Thirty operations across the legacy, v1 and v2 mounts and orders (the pin from Versioning 1).
2. Eight query parameters on `GET /menu`, each with its own type, default and maximum.
3. Two body shapes for creating a dish.
4. The `{ data, meta }` envelope and the problem shape for errors.
5. Which routes need `X-Staff-Key`.
6. Every error `code` they might want to check.

All of that exists already, just scattered across controllers, records and the advice. The danger with docs written by hand is not writing them. It is that the code changes on Tuesday and the docs still say Monday's thing, and someone builds on Monday's thing.

## Think of it like this
<!-- bite: b8db14d9-7393-4ab3-bfda-0cbc2ccb9575 -->

Mama Put's new menu card is printed from her notebook. When she adds ofada rice to the notebook, the next card printed has ofada rice on it. She never writes the card by hand, so the card is never wrong.

OpenAPI is the card. Our controllers and records are the notebook. We print the card from the notebook — at startup, by scanning.

**Where the picture stops working.** A record says what the data *looks like*, but not what a route is *for*, or when to use it. So we still write a short sentence per operation by hand, with `@Operation`. Only the shapes are printed automatically.

## Terms used in API docs
<!-- bite: af5fb804-fecf-47b5-acad-852cb2e03ed9 -->

1. **OpenAPI**: This is a standard way to describe an HTTP API in one JSON or YAML document. It was once called **Swagger**, and you will still hear that name.
2. **JSON Schema**: This is a standard way to describe the shape of JSON data: "an object with a `name` that is a string of at most 80 characters". OpenAPI uses it for every body and parameter. Bean Validation constraints on our records are its raw material here.

## Step 1: add springdoc, and let the records describe themselves
<!-- bite: 9e7f2cb6-2578-4100-92fe-b17217f86603 -->

One dependency in `pom.xml`, beside the web starter (version pinned explicitly — Boot's parent does not manage springdoc's version for us; `2.8.9` is the version this vault's overview note already printed, and whether it resolves cleanly under the pinned Boot line is a live check):

```xml
        <dependency>
            <groupId>org.springdoc</groupId>
            <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
            <version>2.8.9</version>
        </dependency>
```

The starter brings both halves: the document served at `/v3/api-docs`, and Swagger UI (the interactive page) at `/swagger-ui.html`. No configuration class, no registration call — Boot auto-configures it beside the web starter, the way it auto-configured Flyway in Data with PostgreSQL 1.

Now the descriptions. Records can carry `@Schema` on the type and on each component, and springdoc copies them into the document verbatim. `menu/DishV1View.java` and `menu/DishV2View.java` gain descriptions and examples on their components (the factories and component lists are unchanged — annotations only):

```java
package com.mamaput.mamaput.menu;

import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "A dish as the v1 API shows it.")
public record DishV1View(
        @Schema(description = "Dish id. Always present, even under field selection.",
                example = "1")
        long id,
        @Schema(description = "What the customer sees on the menu.", example = "Jollof rice")
        String name,
        @Schema(description = "Price of one plate, in whole naira.", example = "1500")
        int priceNaira,
        @Schema(description = "Whether Mama is selling this dish now.", example = "true")
        boolean available,
        @Schema(description = "How many plates the kitchen has cooked and not yet sold.",
                example = "40")
        int portionsLeft) {

    public static DishV1View of(Dish dish) { /* as in Versioning 1 */ }
}
```

`DishV2View` follows the same pattern, its `price` component described as kobo money with `Money` carrying its own type description (`amount` "In kobo. 150000 is ₦1,500." — the example does the teaching). The input records gain the same treatment where a human sentence helps: `NewDish` (the guard record from Input Validation 1) and `NewDishV2`/`Money` from Versioning 1. Annotations change nothing about validation or serialisation. They are only extra information for anything that reads the types — which is now springdoc.

Operations get their one human sentence each with `@Operation`, and controllers get a documentation group with `@Tag`. Two representative handlers (the pattern repeats; annotating all thirty is Practice):

```java
    @Tag(name = "Menu")                       // on the controller class: groups its operations in the UI
    @GetMapping("/{dishId}")
    @Operation(summary = "Get one dish")
    public Envelope<DishV2View> getDish(@PathVariable long dishId) { /* ... */ }
```

and on the kitchen list, where the parameter needs its sentence:

```java
    @Operation(summary = "List orders oldest first, by cursor")
    @Parameter(description = "Opaque bookmark from meta.nextCursor. Omit for the first page.")
    @RequestParam(required = false) @Size(max = 200) String cursor) { /* ... */ }
```

## Step 2: what the scanner prints
<!-- bite: 7eb59eb9-32cf-40ba-a180-0e40d729f8ae -->

Start the app (`./mvnw spring-boot:run`) and fetch the document:

```bash
curl -s http://localhost:8080/v3/api-docs | head -60
```

No code of ours assembled that JSON. springdoc scanned the three menu controllers and the orders controller, read each handler's declared types, and wrote the paths, parameters, request bodies and response schemas. The v2 dish component it prints should look like this (expected shape — the exact key spellings springdoc emits on the pinned line are a live check, and part 2's contract test pins the property names, not this formatting):

```json
{
  "components": {
    "schemas": {
      "DishV2View": {
        "type": "object",
        "description": "A dish as the v2 API shows it.",
        "properties": {
          "id": { "type": "integer", "format": "int64", "example": 1 },
          "name": { "type": "string", "example": "Jollof rice" },
          "price": { "$ref": "#/components/schemas/Money" },
          "available": { "type": "boolean" },
          "portionsLeft": { "type": "integer" }
        }
      },
      "Money": {
        "type": "object",
        "properties": {
          "amount": { "type": "integer", "minimum": 1, "maximum": 10000000,
                      "description": "In kobo. 150000 is ₦1,500." },
          "currency": { "type": "string", "pattern": "NGN" }
        }
      }
    }
  }
}
```

Read what was generated and what was not. **Generated:** every path and operation (all thirty, mounts included), every parameter with its type and default, every body and response shape from the record components, and the validation limits (`@Min`, `@Max`, `@Pattern`, `@Size`) as JSON Schema rules. **Hand-written:** the `@Operation` summaries, the `@Schema` descriptions and examples, and — next lesson — the security scheme and the deprecated marking. The `Problem` shape appears as the error component the advice produces; documenting *which* errors each operation returns, in words a phone developer can act on, stays a human annotation job (`@ApiResponse`), done for the operations that matter and listed in the Practice.

One Spring honesty note: the declared return types do the work. `Envelope<DishV2View>` documents cleanly; Listing 1's legacy list returns `Envelope<List<?>>`, so its items document as generic objects until the legacy controller's list is typed per version — field-picked items are subsets of the views either way, and subsets conform. The count in part 2 does not care; the property pins target the typed views.

## Seeing where the docs come from
<!-- bite: a55d2cf0-a879-4143-8c93-eaecb222f344 -->

The path from code to document. This lesson built the first boxes; part 2 builds the rest.

![Docs printed from the controllers: the view and input records carry @Schema descriptions beside their Bean Validation limits, springdoc-openapi scans the controller mappings at startup and assembles one OpenAPI document served at /v3/api-docs, and Swagger UI at /swagger-ui.html draws the page and fires real requests.](../../../images/sb4-schema-to-docs.svg)

## The Java in this lesson
<!-- bite: 31bae7b9-133c-4be2-84b5-0b4f050d8aac -->

1. **`@Schema(description = ..., example = ...)`**: springdoc's annotation for documentation text on types and record components. It is inert at runtime — validation, serialisation and routing ignore it completely.
2. **`@Operation(summary = ...)`**: The one human sentence per operation. The scanner cannot invent what a route is *for*; it can only carry the sentence you wrote.
3. **`@Tag` on the controller class**: Groups that controller's operations under one heading in Swagger UI. All three menu controllers carry `@Tag(name = "Menu")`, so the mounts sit side by side instead of in three groups.
4. **A pinned dependency version in `pom.xml`**: springdoc is not version-managed by the Boot parent, so the artefact declares its own `2.8.9` — inside the same `<dependency>` block shape as the web starter from set-up.

## Your project so far
<!-- bite: d4e069c0-1b36-46a3-87a3-dec0805554cb -->

```text
mama-put/
├── pom.xml                                  ← + springdoc-openapi-starter-webmvc-ui 2.8.9
└── src/main/java/com/mamaput/mamaput/
    └── menu/
        ├── DishV1View.java                  ← @Schema descriptions and examples
        ├── DishV2View.java                  ← @Schema descriptions and examples
        ├── Money.java                       ← @Schema: amount in kobo
        └── NewDish.java, NewDishV2.java     ← @Schema where a sentence helps
```

Only the changed files are shown. The document is served now; part 2 pins its count, marks v1 deprecated in it, and writes it to the repo.

## Common mistakes
<!-- bite: 0d772899-9049-474c-b3f3-ccf240cd3208 -->

1. **Docs written by hand, separate from the code.** Right on the day you write them, wrong a month later. Generate the shapes; hand-write only the sentences.
2. **Magic-name types in declarations.** `Envelope<List<?>>` documents as "a list of anything". Declare the view type so the document can describe it.
3. **Annotating examples that lie.** An `@Schema(example = ...)` is printed to clients. Keep examples inside the real limits (a `priceNaira` example must pass `@Min(1) @Max(100_000)`).

## Check your understanding
<!-- bite: 4d3d090d-6445-4733-809f-5c1f6a168036 -->

Try each one before you open the answer.

1. <!-- q: open id="9440d95a5de4" -->
   You add a `spiceLevel` component to `DishV2View` and its `of` factory. What happens to the served document, with no other change?

   <details><summary>Answer</summary>

   The next startup's scan includes `spiceLevel` in the `DishV2View` schema automatically, because springdoc reads the record components. No documentation file needs editing — which is the point of generating from the code. (Part 2's contract test then pins the new property set deliberately.)

   </details>

2. <!-- q: mcq id="1ebe1d2a8d43" -->
   What does adding `@Schema(description = ..., example = ...)` change about validation or serialisation?

   - [x] Nothing; it only adds information for tools that read the types
   - [ ] It makes the field required
   - [ ] It checks values against the examples
   - [ ] It turns off unknown-field stripping

   <details><summary>Answer</summary>

   It only attaches documentation information for readers such as springdoc. The door, Jackson and validation behave exactly as before.

   </details>

3. <!-- q: mcq id="237378663d41" -->
   Why was springdoc chosen over a hand-maintained document builder for this subject?

   - [x] It scans the actual handler mappings, so adding a route grows the document — a hand-built document can silently miss a route
   - [ ] It writes prettier JSON
   - [ ] It needs no dependency at all
   - [ ] Hand-written documents cannot describe errors

   <details><summary>Answer</summary>

   Generation from the route table is the property that matters: the document and the mappings cannot disagree about which operations exist. Hand-written error meanings remain valuable — as annotations inside the generated document.

   </details>

4. <!-- q: gap id="13a0cd9adf9e" answers="scan|scans|scanned" -->
   At startup springdoc ___ the controller mappings and assembles the document from the declared types.

   <details><summary>Answer</summary>

   It scans them.

   </details>

5. <!-- q: open id="50bd84188dcc" -->
   Why keep the typed view records from Versioning 1 now that springdoc exists — would map presenters not do?

   <details><summary>Answer</summary>

   springdoc documents declared types. A map presenter declares `Map`, which documents as a generic object with no properties — the phone team would see no `price` shape at all. Typed records are what the scanner can describe, and the compiler keeps them filled.

   </details>

## Practice
<!-- bite: fb308b4b-2b89-41c0-8601-2b53d64b648a -->

1. Add `@Schema` descriptions and examples to `PlaceOrder` (`dishId`, `quantity`) and `@Operation` summaries to the six orders operations.
2. Fetch `/v3/api-docs` and find the `PlaceOrder` schema and the `quantity` limits in it. Then change `@Positive` to `@Min(1) @Max(20)` in a scratch copy, restart, and confirm the document followed.

**Done when** the served document shows your descriptions, the `quantity` rule you set, and a `DishV2View` whose `price` component references the `Money` schema.

## Before moving on
<!-- bite: 1b3535bc-1786-483a-9bc1-a7783ebd4eb0 -->

The controllers now describe themselves: springdoc scans them at startup, the records carry their descriptions, and one document at `/v3/api-docs` holds every mount.

But a document nobody counted is a document that can quietly lose a route, and a document that exists only inside a running app cannot be reviewed in a pull request. The phone team also needs v1 marked deprecated *in the document*, the way the headers mark it on the wire.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2: Building, Serving and Checking the Document]]. The 30-operation pin derived and tested, Swagger UI for both versions, committed spec files, linting, and client types.

## Related
<!-- bite: 1d9bdc32-d5b4-442b-9089-9899144c5b86 -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Previous: Versioning 2]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: what makes an API easy to document in the first place
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|API Design & Documentation]]: the overview note this pair specialises, including springdoc from the sandbox years

## About this lesson
<!-- bite: b421feaa-41c2-4f7a-b715-0e2e943bdebf -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/03-designing-the-api-properly/023-api-docs-1|API Docs with OpenAPI 1: Schemas That Describe Themselves]]. Written from that lesson in Spring idiom (springdoc-openapi scanning controllers where Express converts zod schemas and Flask annotates views with spec dicts — the choice argued aloud with its failure mode named), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 as the full tree of this lesson's end state (including stub springdoc annotations), and the pinned `2.8.9` version matches this vault's overview note — but no Maven resolution, scanner behaviour, emitted JSON key spelling or HTTP answer was observed, there being no Spring jars locally and no network installs; all of it is on this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 24, part 1 of 2 on API docs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers what OpenAPI and JSON Schema are, choosing springdoc-openapi aloud against a hand-built document and record-only generation, `@Schema` descriptions on the view and input records, `@Operation` and `@Tag`, and the document springdoc serves at `/v3/api-docs`.
