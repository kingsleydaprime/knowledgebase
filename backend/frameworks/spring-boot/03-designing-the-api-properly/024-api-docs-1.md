---
id: adcfe5f2-4e0f-409e-8c23-c431e58715c6
---

# API Docs with OpenAPI 1: Schemas That Describe Themselves

**API documentation tells the people who use your API what it can do: every route, what to send, what comes back, and what each error means.**

## Before you start
<!-- bite: 23bee509-aeaf-46f6-ba9a-722eb0c67309 -->

You should have v1 and v2 running side by side from [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Versioning 2]].

After this lesson you will be able to:

1. Say what an OpenAPI document holds, and which parts of it springdoc-openapi generates from the code.
2. Attach descriptions and examples to records with `@Schema`, so the generated document carries them.
3. Serve the generated document at `/v3/api-docs` with Swagger UI at `/swagger-ui.html`.

## What API docs and OpenAPI are
<!-- bite: 2a3979d8-39f7-4a75-9b61-270a54e4d598 -->

The phone team keeps asking on WhatsApp what v2 looks like. Every answer already exists, in our controllers and records. So how do we turn those records into documentation that can never fall out of date? OpenAPI is the standard file format for that description, so tools can read it too: they can draw a docs website, let you try requests in the browser, and even write client code for you. If you have ever used a "Try it out" button on a developer website, or seen a page with every endpoint listed in green and blue boxes, that was almost certainly drawn from an OpenAPI file.

This is part 1 of 2. Here the records learn to describe themselves and springdoc prints the document from the controllers. Part 2 marks v1 as deprecated in it, saves it as a file, and tests that it stays true.

## Choosing the tool
<!-- bite: a8911300-8234-4245-812d-43923d86ac56 -->

Spring Boot doesn't write an OpenAPI document by itself. There are two ways to get one:

1. **Write it by hand**, as one long file. You control every word, but nothing connects it to the code. Forget a route, and the page is silently missing.
2. **Let a tool read the code.** **springdoc-openapi** looks at every `@RestController` when a document is asked for. It reads the paths, the parameters, the bodies, the answers and the limits, and writes the document. Add a method, and the document grows by itself.

We use springdoc. It's the usual choice with Spring Boot, and it's one dependency.

It can still be wrong in one way: it believes the types you *declare*. A method that returns `Envelope<DishV2View>` is described exactly. A method that returns `Envelope<List<?>>` is described as "a list of anything". That's why Versioning 1 used records and not maps, and why part 2 adds a test.

## Where we stopped
<!-- bite: b81c4397-166d-43d6-b427-720dcd4d0515 -->

Versioning 2 ended with the phone app team asking us on WhatsApp what v2 looks like. Count what they would have to know, just for the menu:

1. Thirty operations across the legacy, v1 and v2 mounts and orders (8 on each of three menu addresses, and 6 for orders).
2. Eight query parameters on `GET /menu`, each with its own type, default and maximum.
3. Two body shapes for creating a dish.
4. The `{ data, meta }` envelope and the problem shape for errors.
5. Which routes need `X-Staff-Key`.
6. Every error `code` they might want to check.

All of that exists already, just scattered across controllers, records and `ApiErrors`. The danger with docs written by hand is not writing them. It is that the code changes on Tuesday and the docs still say Monday's thing, and someone builds on Monday's thing.

## Think of it like this
<!-- bite: b8db14d9-7393-4ab3-bfda-0cbc2ccb9575 -->

Mama Put's new menu card is printed from her notebook. When she adds ofada rice to the notebook, the next card printed has ofada rice on it. She never writes the card by hand, so the card is never wrong.

OpenAPI is the card. Our controllers and records are the notebook. We print the card from the notebook — at startup, by scanning.

**Where the picture stops working.** A record says what the data *looks like*, but not what a route is *for*, or when to use it. So we still write a short sentence per operation by hand, with `@Operation`. Only the shapes are printed automatically.

## Terms used in API docs
<!-- bite: af5fb804-fecf-47b5-acad-852cb2e03ed9 -->

1. **OpenAPI**: This is a standard way to describe an HTTP API in one JSON or YAML document. It was once called **Swagger**, and you will still hear that name.
2. **JSON Schema**: This is a standard way to describe the shape of JSON data: "an object with a `name` that is a string of at most 80 characters". OpenAPI uses it for every body and parameter. Our `@Min` and `@Size` rules become part of it.

## Step 1: add springdoc, and let the records describe themselves
<!-- bite: 9e7f2cb6-2578-4100-92fe-b17217f86603 -->

Add one dependency in `pom.xml`. Spring Boot doesn't choose springdoc's version for us, so we write it. **The version matters:** springdoc 3 is for Spring Boot 4, and springdoc 2 is for Spring Boot 3. Many tutorials still show 2.x.

```xml
        <dependency>
            <groupId>org.springdoc</groupId>
            <artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
            <version>3.3.1</version>
        </dependency>
```

The starter brings both halves: the document served at `/v3/api-docs`, and Swagger UI (the interactive page) at `/swagger-ui.html`. There's nothing else to set up.

Now the descriptions. `@Schema` on a record, or on one of its fields, adds a sentence and an example, and springdoc copies them into the document. Only the annotations are new here:

```java
package com.mamaput.mamaput.menu;

import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "A dish as the v1 API shows it.")
public record DishV1View(
        @Schema(description = "Dish id. Always present, even under field selection.", example = "1")
        long id,
        @Schema(description = "What the customer sees on the menu.", example = "Jollof rice")
        String name,
        @Schema(description = "Price of one plate, in whole naira.", example = "1500")
        int priceNaira,
        @Schema(description = "Whether Mama is selling this dish now.", example = "true")
        boolean available,
        @Schema(description = "How many plates are cooked and not yet sold.", example = "40")
        int portionsLeft) {

    public static DishV1View of(Dish dish) {
        return new DishV1View(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft());
    }
}
```

```java
package com.mamaput.mamaput.menu;

import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "A dish as the v2 API shows it.")
public record DishV2View(
        @Schema(description = "Dish id. Always present, even under field selection.", example = "1")
        long id,
        @Schema(description = "What the customer sees on the menu.", example = "Jollof rice")
        String name,
        Money price,
        @Schema(description = "Whether Mama is selling this dish now.", example = "true")
        boolean available,
        @Schema(description = "How many plates are cooked and not yet sold.", example = "40")
        int portionsLeft) {

    public static DishV2View of(Dish dish) {
        return new DishV2View(dish.id(), dish.name(),
                new Money(dish.priceNaira() * 100, "NGN"),
                dish.available(), dish.portionsLeft());
    }
}
```

```java
package com.mamaput.mamaput.menu;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

@Schema(description = "An amount of money.")
public record Money(
        @Schema(description = "In kobo. 150000 is ₦1,500.", example = "150000")
        @Min(1) @Max(10_000_000) int amount,
        @Schema(description = "Always NGN for now.", example = "NGN")
        @NotNull @Pattern(regexp = "NGN") String currency) {
}
```

They change nothing about how the app works. They're only for tools that read the types.

Two more annotations go on the controllers. `@Tag` puts a controller's operations in a group, and `@Operation` says in one sentence what an operation is for. Put `@Tag(name = "Menu")` on all three menu controllers and `@Tag(name = "Orders")` on `OrdersController`. Then, for example, in `MenuV2Controller`:

```java
    @Operation(summary = "Get one dish")
    @GetMapping("/{dishId}")
    public Envelope<DishV2View> getDish(@PathVariable long dishId) {
```

and on the kitchen list in `OrdersController`, where the bookmark needs a sentence too:

```java
    @Operation(summary = "List orders, oldest first")
    @GetMapping
```

```java
            @Parameter(description = "The bookmark from meta.nextCursor. Leave it out for the first page.")
            @RequestParam(required = false) @Size(max = 200) String cursor) {
```

`Tag` comes from `io.swagger.v3.oas.annotations.tags`, and the other two from `io.swagger.v3.oas.annotations`.

## Step 2: what the scanner prints
<!-- bite: 7eb59eb9-32cf-40ba-a180-0e40d729f8ae -->

Start the app (`./mvnw spring-boot:run`) and fetch the document:

```bash
curl -s http://localhost:8080/v3/api-docs | python3 -m json.tool --no-ensure-ascii | less
```

We wrote none of that JSON. Here are two parts of it, copied from a real run (three of the dish's fields are left out):

```json
{
  "DishV2View": {
    "type": "object",
    "description": "A dish as the v2 API shows it.",
    "properties": {
      "id": {
        "type": "integer",
        "format": "int64",
        "description": "Dish id. Always present, even under field selection.",
        "example": 1
      },
      "price": {
        "$ref": "#/components/schemas/Money"
      }
    }
  },
  "Money": {
    "type": "object",
    "description": "An amount of money.",
    "properties": {
      "amount": {
        "type": "integer",
        "format": "int32",
        "description": "In kobo. 150000 is ₦1,500.",
        "example": 150000,
        "maximum": 10000000,
        "minimum": 1
      },
      "currency": {
        "type": "string",
        "description": "Always NGN for now.",
        "example": "NGN",
        "pattern": "NGN"
      }
    },
    "required": [
      "currency"
    ]
  }
}
```

`$ref` means "see over there": `price` has the shape called `Money`.

**What the tool wrote:** all thirty operations, every parameter with its type and default, every body and answer, and our limits (`@Max(10_000_000)` became `"maximum": 10000000`). **What we wrote:** the sentences and the examples.

**What's still missing:** the errors. springdoc doesn't know that a dish can be not found, so every operation lists only a `200`, even the ones that answer 201. You add errors yourself with `@ApiResponse`, and part 2's Practice does that. And the old `/menu` returns `Object`, because the version is chosen while the app runs, so its dishes are described only as "an object". New clients should read v1 or v2.

## Seeing where the docs come from
<!-- bite: a55d2cf0-a879-4143-8c93-eaecb222f344 -->

The path from code to document. This lesson built the first boxes; part 2 builds the rest.

![Docs printed from the controllers: the view and input records carry @Schema descriptions beside their Bean Validation limits, springdoc-openapi scans the controller mappings at startup and assembles one OpenAPI document served at /v3/api-docs, and Swagger UI at /swagger-ui.html draws the page and fires real requests.](../../../images/sb4-schema-to-docs.svg)

## The Java in this lesson
<!-- bite: 31bae7b9-133c-4be2-84b5-0b4f050d8aac -->

1. **`@Schema(description = ..., example = ...)`**: springdoc's annotation for documentation text on types and record components. It is inert at runtime — validation, serialisation and routing ignore it completely.
2. **`@Operation(summary = ...)`**: The one human sentence per operation. The scanner cannot invent what a route is *for*; it can only carry the sentence you wrote.
3. **`@Tag` on the controller class**: Groups that controller's operations under one heading in Swagger UI. All three menu controllers carry `@Tag(name = "Menu")`, so they share one group.
4. **A `<version>` in `pom.xml`**: Spring Boot chooses the versions of its own starters. springdoc isn't one of them, so we choose.

## Your project so far
<!-- bite: d4e069c0-1b36-46a3-87a3-dec0805554cb -->

```text
mama-put/
├── pom.xml                                  ← + springdoc-openapi-starter-webmvc-ui 3.3.1
└── src/main/java/com/mamaput/mamaput/
    └── menu/
        ├── DishV1View.java                  ← @Schema descriptions and examples
        ├── DishV2View.java                  ← @Schema descriptions and examples
        ├── Money.java                       ← @Schema: amount in kobo
        ├── MenuController.java, v1/, v2/    ← @Tag, and one @Operation
        └── orders/OrdersController.java     ← @Tag, @Operation, @Parameter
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

   It only attaches documentation information for readers such as springdoc. Everything else works exactly as before.

   </details>

3. <!-- q: mcq id="237378663d41" -->
   Why was springdoc chosen over a hand-maintained document builder for this subject?

   - [x] It scans the actual handler mappings, so adding a route grows the document — a hand-built document can silently miss a route
   - [ ] It writes prettier JSON
   - [ ] It needs no dependency at all
   - [ ] Hand-written documents cannot describe errors

   <details><summary>Answer</summary>

   Generation from the route table is the property that matters: the document and the mappings cannot disagree about which operations exist. You can still write the meanings of errors by hand, as annotations.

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
2. Fetch `/v3/api-docs` and find the `PlaceOrder` schema and the `quantity` limits in it. Then change `@Positive` to `@Min(1) @Max(20)`, restart, and confirm the document followed.

**Done when** the served document shows your descriptions, the `quantity` rule you set, and a `DishV2View` whose `price` component references the `Money` schema.

## Before moving on
<!-- bite: 1b3535bc-1786-483a-9bc1-a7783ebd4eb0 -->

The API now describes itself: springdoc reads the controllers, the records carry their descriptions, and one document at `/v3/api-docs` holds every address.

But a document nobody counted is a document that can quietly lose a route, and a document that exists only inside a running app cannot be reviewed in a pull request. The phone team also needs v1 marked deprecated *in the document*, the way the headers mark it on the wire.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2: Building, Serving and Checking the Document]]. Counting the operations, Swagger UI for both versions, saving and checking the file, and types for the phone team.

## Related
<!-- bite: 1d9bdc32-d5b4-442b-9089-9899144c5b86 -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|Previous: Versioning 2]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: what makes an API easy to document in the first place
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|API Design & Documentation]]: the overview note this pair specialises, including springdoc from the sandbox years

## About this lesson
<!-- bite: b421feaa-41c2-4f7a-b715-0e2e943bdebf -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6, with springdoc 3.3.1, which is built on Spring Boot 4.2.0. The document held 30 operations, the `Money` limits and the descriptions as shown, and Swagger UI opened at `/swagger-ui.html`. Not run: the practice tasks.
- **Level:** Intermediate. Lesson 24, part 1 of 2 on API docs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers what OpenAPI and JSON Schema are, springdoc-openapi or a document written by hand, `@Schema` descriptions on the view and input records, `@Operation` and `@Tag`, and the document springdoc serves at `/v3/api-docs`.
