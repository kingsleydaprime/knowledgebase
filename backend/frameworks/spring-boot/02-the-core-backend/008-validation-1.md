---
id: ccef21c7-18a5-4679-862a-f008e750cecc
---

# Input Validation 1: Describing Good Input

**Input validation means checking everything a client sends — the body, the path parameters and the query string — before your code uses it, and refusing the request if it is wrong.**

## Before you start
<!-- bite: 48931f97-3c41-4f50-89e4-4376278bf439 -->

You should have the wired app from [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|Wiring Dependencies]]: stereotype beans, constructor injection, and the first hand-built tests.

After this lesson you will be able to:

1. Describe the shape of good input with Bean Validation constraint annotations on records.
2. Say what happens to unknown JSON fields, and pin that behaviour on the record itself.
3. Tell apart conversion (text becoming a typed value) from validation (a typed value breaking a rule), and name the hole that stays open until the next lesson.

## What input validation is
<!-- bite: e4cc11aa-cf14-4cfa-916e-7e80a106608f -->

Our app is wired cleanly inside, but it still believes every word a client sends. So how do we describe what good input looks like, so a program can check it before any service trusts it? Every form that ever told you "please enter a valid email" did a small piece of this. The backend must do it more strictly, because anyone can send a request straight to your API with curl, skipping every form.

This is part 1 of 2. Here we write the **descriptions** of good input, as annotations on the records Structuring already created, and try the pieces that run today. In part 2 we switch the checks on in every handler and answer every refusal in our problem shape.

## Where we stopped
<!-- bite: 5692701e-2489-479f-b36f-1e3646627bc7 -->

Back in [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Routing]] we left a hole on purpose, and it is still open. Send this today, with the staff key Routing's guard requires:

```bash
curl -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"priceNaira": 0, "available": "maybe", "id": 99}'
```

Predict what lands on the menu, then look. A dish with no name (`null`) and a price of 0 naira is stored happily, because Boot only checks that the values fit their types. A missing name becomes `null`, `0` is a fine `int`, and nothing yet asks whether they make sense. The extra fields are Boot's default handling for today; this lesson pins their fate on the record explicitly, so the answer stops depending on a default nobody chose. Now imagine that dish reaching a receipt, or a payment for "free" naira. Wiring cleaned the inside of the app. Validation guards the door.

## Think of it like this
<!-- bite: fa8c42e2-f585-471a-95a5-6a70e513ecd8 -->

Mama Put has a rule at the counter: before an order goes to the kitchen, the helper reads it back. "One plate of jollof, two meat, no pepper. Is that right?" If the customer says "one plate of... something nice", the helper does not send that to the kitchen. She says "please, which food?" and waits for a proper order.

Validation is that helper. The kitchen — your services — only ever sees orders that make sense.

**Where the picture stops working.** The helper can ask follow-up questions. An API cannot; it answers once. So when it refuses, it must say *everything* that is wrong in one go, not just the first problem, or the client tries again and again. Part 2 builds exactly that answer.

## Terms used in validation
<!-- bite: f7b595ea-56fe-4eb8-b137-7cc8c5350391 -->

1. **Schema**: Here, the description of good input lives on the input record itself, as constraint annotations: which fields exist, and the rules each must satisfy. There is no separate schema file in this subject's shape (next section says why).
2. **Constraint annotation**: An annotation that states one rule, such as `@NotBlank`, `@Size(max = 80)` or `@Positive`. Bean Validation defines the vocabulary; a library called Hibernate Validator checks it.
3. **Binding**: Spring turning request data into your declared Java types before the handler runs: JSON text into a record, query text into a `Boolean` or `Integer`. Binding that cannot convert is already refused today; binding that converts to a nonsensical value is today's hole.
4. **Validation**: Checking a bound value against the constraint annotations. Validation runs after binding, which is why the two failures get different exception types in part 2.
5. **Stripping**: Dropping fields the input record does not declare, so a client cannot set fields you never meant to offer. In this subject stripping is pinned explicitly on each input record (Step 3), not left to a framework default.
6. **Issue**: One thing wrong with the input, such as "name must not be blank". A single refusal can carry many issues; part 2 lists them all.
7. **400 Bad Request**: The status for "your request is malformed; fix it and send it again". The next section pins this subject's door status at 400, out loud.

## Choosing the guard, out loud
<!-- bite: fdeee028-e684-4bfd-bd3d-b7867ef72bc7 -->

Slow down here, because in a real Boot codebase this choice is yours to make and defend. Boot offers three honest homes for the check, and this subject picks the first:

1. **Bean Validation on the input records (this subject's choice).** Add `spring-boot-starter-validation`, annotate the record components, and put `@Valid` on the handler parameter (part 2). Boot's own binding then refuses unreadable bodies with a 400 before your code runs, constraint failures arrive as one named exception carrying every broken rule, and query and path parameters get the same vocabulary through `@Validated`. The cost: the annotations are a second language on the record, and their messages are the validator's dialect until the advice translates them.
2. **Manual checks in the service.** `if (name == null || name.isBlank()) throw ...` beside each rule. Zero dependencies beyond what you have — and every rule re-implemented per entry point, with the silent holes Routing taught (`?available=maybe` misread, price `0` stored). Fine for one check; at the door of a whole API it is how holes are born.
3. **Jackson-only binding.** Rely on types alone: declare `int` and let conversion refuse text. This already refuses `{"priceNaira": "free"}` today, and it is not nothing. But types cannot say "at most 80 characters" or "must not be blank" — a missing name binds to `null` quite happily. Binding checks *kind*; validation checks *sense*. This subject needs both.

**And the door status: 400, pinned.** When the door refuses input, Mama Put answers **400 Bad Request** in this subject — in part 2 here, and in the error lessons after it. Compare the siblings honestly. Express also doors at 400, because its handler chooses the status. FastAPI answers 422 natively, because its schemas are the published OpenAPI (open API specification) contract and a mismatch contradicts that document; Boot's own defaults for binding and validation failures are likewise 400, and this subject publishes no API document yet (the API Docs arc comes later, and may revisit the choice then, in the open). One client should not need two dictionaries for the same Mama Put API: malformed input is 400, a well-formed request refused by a business rule is 422. Part 2 draws that line with cases.

## Why validate at the door, and only there
<!-- bite: 55e22b64-c0f7-4703-b302-a27dd2a08b0e -->

Check **once, at the edge**, as the request comes in, and trust the data everywhere inside. If the kitchen double-checked every order too, nobody would cook. And because the bound input is a typed record, Java carries the trust inward for you: once a `NewDish` passed validation, every receiver knows the name is non-blank text and the price is in range.

## Seeing the door
<!-- bite: 24c1652e-5407-4576-91be-ed8393cd03f4 -->

The path a request takes, and the two exits at the door.

![Validation at the door in Spring: Jackson binds the JSON body to the input record, Bean Validation checks the constraint annotations on that record, and only clean typed values reach the service, while a binding or constraint failure is refused at the door before the handler body runs.](../../../images/sb2-validation-door.svg)

This lesson writes what is inside the yellow middle of that picture — the annotations. Part 2 switches them on in the handlers and writes the refusal answers.

## Step 1: add the validation starter
<!-- bite: 179d47b6-76b8-493d-aaea-b1a631cb79a2 -->

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-validation</artifactId>
</dependency>
```

No version, no scope: the parent manages it, and unlike the test starter it belongs in the running app. What arrives is the Bean Validation API plus Hibernate Validator, the library that reads the annotations. Nothing changes behaviour yet — a starter on the classpath is a library on a shelf until code asks for it.

## Step 2: annotate the first record
<!-- bite: a40feeac-7239-4ea0-ab83-adf2702202a3 -->

`menu/NewDish.java` gains its rules, component by component. Read each line as a sentence: "a new dish has a name that is not blank and at most 80 characters, a price between 1 and 100,000 naira":

```java
package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record NewDish(
        @NotBlank @Size(max = 80) String name,
        @Min(1) @Max(100_000) int priceNaira) {

    public NewDish {
        if (name != null) {
            name = name.trim();
        }
    }
}
```

Three decisions are packed in here, each worth slowing down for:

1. **The record is the schema and the type, in one declaration.** Express derives a type from a schema object; here the record components carry both. Add a component and both the shape and the type change together — they cannot drift, because there is only one place to change. That is the Java-shaped version of "one schema, one type".
2. **`@Min(1)` closes Routing's hole mechanically.** A price of `0` is a real `int`, so reading the JSON lets it through, and `@Min(1)` is the rule that says no. (A price that is missing altogether is refused earlier, while the JSON is being read.) A rule only works when something checks it, and the next lesson switches the checking on.
3. **Trimming is the compact constructor's job.** Bean Validation has no "trim" constraint — `@Size` measures the string as sent, spaces included. Express's schema trimmed during parsing; the Java-native place for the same normalisation is the record's compact constructor, which runs on every construction, from Jackson or from your own `new`. The null guard is load-bearing: a missing name must survive binding as `null` so `@NotBlank` can refuse it by name, not crash on the way in.

And `@JsonIgnoreProperties(ignoreUnknown = true)` pins **stripping** on the record: fields the record does not declare are dropped by Jackson instead of reaching your code, whatever the Boot default would have done. That shuts down **mass assignment** — a client sneaking in `"id": 99` or, later, `"role": "admin"` — by declaration, in the one place a reader looks for what this input accepts. Say the difference aloud against the siblings: zod strips by default and refuses nothing; Spring's binder must be told, per record. We tell it, per record, every input record from here on.

Every limit earns its place. `@Size(max = 80)` stops a megabyte-long "name" reaching the database. `@Max(100_000)` catches a typo like `1500000` before a customer sees it. `@NotBlank` refuses `"   "` as well as `null`, because a name of spaces is not a name.

## Step 3: the rest of the input records
<!-- bite: cb9f2ba8-b05b-446e-86c9-4a293cd753e2 -->

`menu/DishChanges.java` is a PATCH input, so every field is boxed and optional — but optional is not unchecked. Whatever *is* sent must still make sense:

```java
package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record DishChanges(
        @Size(max = 80) String name,
        @Positive Integer priceNaira,
        Boolean available) {
}
```

Read the differences from `NewDish` carefully, because each is a rule:

- A `null` component passes every constraint here (`@Size` and `@Positive` both accept `null`): "not sent" is the PATCH-normal case, and the service's merge already means it. Only a *sent* bad value is refused — a sent blank-but-long name, a sent price of `0` or less.
- One honest difference from Express, pinned: an empty PATCH body `{}` passes these constraints (all fields absent is valid) and the service's merge returns the dish unchanged with a `200`. Express carries a refine rule that refuses the empty change. Catching "nothing was sent" needs a check beyond per-field constraints — an explicit one in the service, if Mama ever wants it. Today it is a no-op, and this lesson says so instead of hiding it.

`orders/PlaceOrder.java` is where the door and the business rule part company, so its annotations are written with restraint:

```java
package com.mamaput.mamaput.orders;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Positive;

@JsonIgnoreProperties(ignoreUnknown = true)
public record PlaceOrder(long dishId, @Positive int quantity) {
}
```

`quantity` gets `@Positive` — a whole, positive number is what a sensible request looks like — and **no maximum**. The 20-plate limit stays in `OrdersService`, because it is a business rule ("can we do this, right now?"), not a shape rule. When Mama says "for owambe season, 50 plates", that is one line in the service, not a hunt through records; and the rule holds for callers that never pass this door, such as a background job.

`dishId` gets nothing, on purpose. Zero is a well-formed `long` that finds no dish, so it flows to the service and answers `404 dish-not-found` like any other missing dish. Existence is the service's question; the door checks shape. (Express needed a digits-only pattern for ids because its router hands over raw text. Spring's typed path parameter already refused non-numeric text back in Routing — conversion did that job at binding time.)

`orders/StatusChange.java` carries the one vocabulary rule a status field has:

```java
package com.mamaput.mamaput.orders;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Pattern;

@JsonIgnoreProperties(ignoreUnknown = true)
public record StatusChange(
        @Pattern(regexp = "pending|ready|collected",
                message = "status must be pending, ready or collected") String status) {
}
```

The allowed *words* are shape; whether the move `pending` to `collected` is allowed *now* is a rule for the service, later. Keep the two apart and each stays changeable in its own layer.

## Step 4: query parameters — conversion first, validation second
<!-- bite: 40c5ef1c-1857-4a6f-b0a4-18312b06b37f -->

URL text arrives as text, and two different mechanisms take it from there. **Conversion** turns the text into your declared type (`"2000"` into an `Integer`; failure here is a binding refusal, part 2's type-mismatch door). **Validation** then checks the converted value against constraints — which needs one class-level switch, `@Validated` on the controller.

Use it on a new optional filter for the menu list, `maxPrice`, threaded through controller and service exactly like `available` was:

```java
// in menu/MenuController.java — class annotations and the list method
@RestController
@RequestMapping("/menu")
@Validated
public class MenuController {

    // ...

    @GetMapping
    public List<Dish> listMenu(@RequestParam(required = false) Boolean available,
                               @RequestParam(required = false) @Min(1) Integer maxPrice) {
        return menuService.list(available, maxPrice);
    }
```

```java
// in menu/MenuService.java — the list method only
public List<Dish> list(Boolean onlyAvailable, Integer maxPrice) {
    List<Dish> dishes = menuRepository.list();
    if (onlyAvailable != null) {
        dishes = dishes.stream()
                .filter(dish -> dish.available() == onlyAvailable)
                .toList();
    }
    if (maxPrice != null) {
        dishes = dishes.stream()
                .filter(dish -> dish.priceNaira() <= maxPrice)
                .toList();
    }
    return dishes;
}
```

The method now takes two values, so the test from Wiring Dependencies must match. In `MenuControllerTest`, change `menuService.list(null)` to `menuService.list(null, null)`, or `./mvnw test` stops compiling.

`?maxPrice=cheap` never reaches validation: the text cannot convert to `Integer`, and binding refuses it (part 2 gives that refusal our shape). `?maxPrice=0` converts fine and breaks `@Min(1)` — validation's job, answered through a *different* exception than a body's, which part 2 maps to the same door. That split is worth knowing now: body constraints fail as one exception type, parameter constraints as another, and a handler that knows only one of them leaves a door half-covered.

**One case this lesson deliberately does not settle in print.** Routing claimed `?available=maybe` answers 400, because no boolean converts from that text. Spring's `Boolean` converter is the one converter whose answer for unrecognised text is not obvious from the type alone — it may refuse, or it may produce `null` and mean "no filter". This subject does not guess: the question is first on this batch's live-check list, and part 2's handler covers the refusal case if that is what the pinned Boot line does. Run the curl when you do the live checks, and let the answer correct Routing's sentence if needed. (For `Integer` text like `cheap`, conversion failure is certain — numbers have no second reading.)

And a named wart, Flask-style: `?maxPrice=0` today breaks `@Min(1)` and, with no handler for that exception type yet, falls into Middleware's catch-all and answers **500**, as if the mistake were ours. Part 2 covers the body door; Errors and Structured Responses 1 gives parameter refusals their problem shape. Named here, fixed there, not hidden.

## One record, one type
<!-- bite: 311e7dcc-50fd-49be-b9b1-e867ea3f211a -->

Step back and look at what the four records now are. Each is simultaneously the schema (the annotations say what good input is), the type (the component list), and the stripping policy (the ignore-unknown declaration). Structuring created them as bare shapes; this lesson taught them to describe themselves. The service signatures did not change at all — `add(NewDish input)` means exactly what it meant, except the value arriving now carries promises part 2 will enforce.

## The Java in this lesson
<!-- bite: bdd8132f-27d5-412d-aa1a-a257b4c11fc3 -->

1. **Annotations on record components**: Writing `@NotBlank` before a component name places the constraint where every reader looks — with the field it governs. Hibernate Validator reads record components directly, so no separate field or getter declarations are needed.
2. **The compact constructor**: A record's compact constructor (`public NewDish { ... }`) runs before the fields are assigned, and may adjust the parameters. Trimming here means *every* construction path normalises — Jackson included — with no way to forget.
3. **`@JsonIgnoreProperties(ignoreUnknown = true)` on a record**: Jackson reads the annotation from the record type and drops undeclared properties during binding. It is a binding policy stated on the type, which is why it survives whatever Boot's mapper defaults are.
4. **`@Validated` on the controller class**: This switches on constraint checking for handler parameters (`@Min` on `maxPrice`). Body validation is separate — it switches on with `@Valid` at the parameter, next lesson. Two switches, two doors, both needed.
5. **`100_000`**: Underscores in a numeric literal are ignored by the compiler; they exist so a reader can count the zeros. The value is 100000.

## Common pitfalls
<!-- bite: 3295abd0-ba54-4c9d-b7cc-d2d714cf566b -->

1. **Annotations without the switch.** Constraints on a record do nothing until `@Valid` (bodies) or `@Validated` (parameters) asks for them. Part 2 throws those switches; until then the bad dish from Where we stopped still gets stored — predict it, don't be surprised by it.
2. **A maximum in the wrong layer.** `@Max(20)` on `quantity` would move a business rule into the record, where a second caller (a job, a later GraphQL shape) bypasses it, and a repricing of the rule becomes a schema change. Shape at the door, rules in the service.
3. **Forgetting the null case in normalisation.** Trimming without the `name != null` guard turns "missing name" from a validation issue into a `NullPointerException` at binding time — a 500 where a clean refusal belongs.
4. **Leaving stripping to a default.** If unknown-field handling is whatever the framework happens to do this version, a Boot upgrade can silently start refusing — or accepting — fields. Declaring it per record makes the policy reviewable in the file a reader opens.
5. **Constraint messages as user interface.** The texts part 2 sends to clients are ours to choose in the advice, not the validator's defaults copied through. Treat default messages as debug output.

## Check your understanding
<!-- bite: 3201f6ba-5e98-41cc-98dc-d3dfe2d1ef01 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4ff27ce0" -->
   A client posts `{"name": "Suya", "priceNaira": 800, "available": false}` to `POST /menu`. `NewDish` declares only `name` and `priceNaira`, with `@JsonIgnoreProperties(ignoreUnknown = true)`. What does the bound record hold?

   - [x] `name` "Suya" and `priceNaira` 800, with `available` dropped
   - [ ] The same, with `available` false kept for the service
   - [ ] A binding failure, because `available` is unknown
   - [ ] A dish whose `available` the service sets from the body anyway

   <details><summary>Answer</summary>

   Stripping is pinned on the record: undeclared fields are dropped at binding, so mass assignment through extra fields has nowhere to land.

   </details>

2. <!-- q: mcq id="17d56a7a" -->
   `PlaceOrder` carries `@Positive` on `quantity` and no maximum. A client orders 30 plates. What happens, and at which layer?

   - [x] It passes the door and the service refuses it (`bad-quantity`, part 2's 422)
   - [ ] The record's validation refuses it with 400
   - [ ] Jackson refuses it at binding
   - [ ] It is accepted; there is no limit anywhere

   <details><summary>Answer</summary>

   30 is a sensible positive whole number, so the shape check passes. The 20-plate limit is a business rule and stays in `OrdersService`, where part 2 answers it 422.

   </details>

3. <!-- q: exact id="59da3f30" answer="0" -->
   A client omits `priceNaira` entirely. Jackson binds the primitive `int` as `__`, which `@Min(1)` then refuses in part 2.

   <details><summary>Answer</summary>

   `0`. The binding default for an absent primitive is zero — which is exactly why Routing's hole stored free dishes, and why the constraint closes it.

   </details>

4. <!-- q: open id="e34e5a63" -->
   Why does the trim live in the compact constructor rather than relying on a constraint annotation?

   <details><summary>Answer</summary>

   Bean Validation has no trim constraint; `@Size` measures the string as sent. The compact constructor normalises on every construction path — Jackson binding and your own `new` alike — and the null guard lets a missing name reach `@NotBlank` as an issue instead of crashing.

   </details>

5. <!-- q: mcq id="02e90aaf" -->
   `GET /menu?maxPrice=0` and `GET /menu?maxPrice=cheap` fail at different stages. Which pairing is right?

   - [x] `0` converts, then breaks `@Min(1)` at validation; `cheap` cannot convert to `Integer`, so binding refuses it
   - [ ] Both break `@Min(1)` at validation
   - [ ] Both fail conversion
   - [ ] `cheap` becomes `null` and the list is unfiltered

   <details><summary>Answer</summary>

   Conversion is text-to-type; validation is value-against-rule. Numbers have no second reading, so unconvertible text is a binding refusal — part 2's type-mismatch door — while a converted `0` is validation's.

   </details>

6. <!-- q: gap id="60e1c727" answers="Validated" -->
   Parameter constraints such as `@Min(1)` on `maxPrice` are switched on by putting `@___` on the controller class.

   <details><summary>Answer</summary>

   `@Validated`. It enables constraint checking for handler parameters; `@Valid` on a `@RequestBody` parameter is the separate switch for bodies, next lesson.

   </details>

7. <!-- q: open id="971f3d50" -->
   Routing printed that `?available=maybe` answers 400. Why does this lesson refuse to repeat that claim as fact?

   <details><summary>Answer</summary>

   The claim rests on Spring's `Boolean` converter, whose answer for unrecognised text is not derivable from the declared type alone — refusal and `null` are both conceivable behaviours. Rather than guess in print, the lesson queues the curl as the first live check of this batch and covers the refusal case in part 2's handler table.

   </details>

8. <!-- q: mcq id="212d4480" -->
   An empty PATCH `{"priceNaira": 1400}` is sent to a dish. What passes, what changes?

   - [x] `priceNaira` validates (`@Positive`), the absent fields pass as `null`, and only the price changes
   - [ ] Every field is refused, because PATCH needs all fields
   - [ ] The request is refused for changing only one field
   - [ ] `name` becomes `null` in the stored dish

   <details><summary>Answer</summary>

   PATCH semantics ride on boxed nulls: absent means unchanged, sent means checked. `@Positive` on a sent `1400` passes, `null` components pass every constraint, and the service merge keeps the rest.

   </details>

## Practice
<!-- bite: 5dd5a96c-3f6c-44c5-8db8-15328d9bb9d2 -->

1. Prove the compact constructor with the test starter from Wiring Dependencies. Add a plain unit test (no Spring context) constructing `new NewDish("  Ofada rice ", 2000)` and asserting the trimmed name. Run `./mvnw test`.
2. Predict, then run, today's behaviour before Part 2: the no-name price-0 dish from Where we stopped (still stored — annotations describe, nothing enforces yet); `GET /menu?maxPrice=0` (a 500 from the catch-all — the named wart above); `GET /menu?maxPrice=1500` (a working filter of dishes at or below 1500).

**Done when** your trim test passes under `./mvnw test`, the price-0 dish prediction matches what the menu shows afterwards, and `?maxPrice=0` shows the 500 you predicted — the wart Part 2 and Errors 1 remove.

## Your project so far
<!-- bite: 0c45f6dd-2a36-45bd-9266-ed7143953b06 -->

```text
mama-put/
├── pom.xml                              ← now also spring-boot-starter-validation
└── src/main/java/com/mamaput/mamaput/
    ├── menu/
    │   ├── NewDish.java                   ← constraints + trim + stripping pinned
    │   ├── DishChanges.java               ← sent-value constraints, boxed fields
    │   ├── MenuController.java            ← @Validated; maxPrice filter added
    │   └── MenuService.java               ← list(available, maxPrice)
    ├── orders/
    │   ├── PlaceOrder.java                ← @Positive quantity; no maximum (business rule)
    │   └── StatusChange.java              ← @Pattern word list
    └── shared/                            ← unchanged
```

The descriptions are written and, for query parameters, already live. The bodies are described but not yet enforced — that switch, and the refusal shape, are part 2.

## Before moving on
<!-- bite: fda91aee-aa35-4e97-961d-33b53e355696 -->

Good input now has a written description on every record: blank names, zero prices, negative quantities and creative statuses are all ruled out *in principle*. But a description in a file protects nothing, exactly as Express's unused schemas did: the hole from Where we stopped is still open until a handler asks for validation.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|Input Validation 2: Checking Every Request]]. `@Valid` on every body, one advice door that lists every problem at 400, and the line between bad input and a broken business rule.

## Related
<!-- bite: f861ccac-9e17-4ff0-8f86-27f941f7c628 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework
- [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|Previous: Wiring Dependencies]]

## About this lesson
<!-- bite: 35fa29b7-58ba-4552-9aff-01a958cc4da4 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 and Java 21.0.13. The no-name dish with a price of 0 was stored (201), `?maxPrice=0` answered 500, and `?maxPrice=1500` filtered the list. **Not run:** the trim test in the Practice.
- **Level:** Intermediate. Lesson 08, part 1 of 2 on input validation, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers Bean Validation choosing aloud over manual checks and Jackson-only binding, the 400 door pinned against FastAPI's 422, constraints on records closing the missing-price hole, per-record stripping, conversion versus validation for query parameters, and the honestly open `available=maybe` question.
