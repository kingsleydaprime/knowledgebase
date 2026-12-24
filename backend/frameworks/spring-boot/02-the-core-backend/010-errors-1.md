---
id: 0fbe1e88-2f7a-4f9b-8adf-a3cacefea40a
---

# Errors and Structured Responses 1: One Shape, in Business Words

**A structured response means every answer your API gives, good or bad, has the same predictable shape, so a client can handle all of them with one piece of code.**

## Before you start
<!-- bite: afb41f0d-624c-4fce-86bd-524778429305 -->

You should have validation from [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|Input Validation 2]]: `@Valid` on every body, the three binding doors mapped to 400 in `ApiErrors`, and the services throwing named exceptions for business refusals.

After this lesson you will be able to:

1. Design one response shape for success and one for errors, and say why you'd choose each field.
2. Replace per-exception handler methods with one kind vocabulary the advice translates to statuses.
3. Keep HTTP status codes out of services and exception types entirely.

## What structured responses are
<!-- bite: 4db11ddb-45f2-4895-b0ee-20f452a9d9f0 -->

Every route now checks its input, but our app says "something went wrong" in several dialects at once. So how should every answer look, good or bad, and how does a service say what went wrong without knowing about HTTP? Error handling is the part of that for bad answers: deciding what each problem is called, which status it gets, what the client is told, and what only you get to see in the logs.

This is part 1 of 2. Here we formalise the two shapes Problem already half-wears, and give the services' exceptions a shared kind. In part 2 one request ID rides on every answer, the remaining doors are named, and every success moves into its envelope.

## Where we stopped
<!-- bite: 3e5f426b-5327-4d91-963a-07eee638400a -->

Input Validation 2 ended with a working door and a patchwork dialect:

| Situation | What the client gets now |
|---|---|
| bad body | `400 invalid-request`, problems joined into one `detail` sentence |
| dish missing | `404 dish-not-found`, detail "Dish not found" (the exception's fixed message) |
| dish finished | `422 dish-unavailable`, detail "Dish is finished" |
| no route | `404 not-found`, detail "No route matches ..." |
| our bug | `500 internal-error`, one fixed sentence |
| successes | a bare record here, a bare list there |

Better than Boot's defaults, and already one content type. But put yourself in the shoes of the person building Mama Put's phone app. The validation list is prose inside a sentence. The dish problem cannot say *which* dish. A handler method exists per exception type, so adding a refusal means remembering to add a method in the right shape. And nothing carries a request ID yet (part 2). This lesson tightens the vocabulary; successes keep their bare shape until part 2 wraps them — a named, temporary inconsistency, removed next lesson, exactly as the sibling subjects sequence it.

## Think of it like this
<!-- bite: 5276da5d-8557-47d7-988e-5c9c28e55be1 -->

When a customer's order can't be served, Mama's helpers used to each say it their own way. One says "e don finish". Another just shakes her head. Another writes "NO" on a paper. Customers got confused.

So Mama made a rule: every problem is told the same way. "Sorry, [what happened]. [What you can do]." And she keeps a notebook behind the counter where she writes the full story, which the customer never needs to hear.

The same rule for the API: one polite shape for the client, the full details in your logs.

**Where the picture stops working.** Mama can see the customer's face and explain more if they look lost. An API cannot, so the shape must carry enough for a program to decide what to do — a code it can check, not just words for a human.

## Terms used in error handling
<!-- bite: 280981f8-713a-440c-9d50-098ed28beca1 -->

1. **Response envelope**: This is a fixed outer shape that wraps every successful answer, like a record with a `data` field. The real content always sits in the same place, with room beside it for extras such as paging information (`meta`), which the listing lessons will need.
2. **Problem details**: This is a standard shape for error answers, written down in an internet standard numbered 9457. It has fields like `type`, `title`, `status` and `detail`, and its own content type, `application/problem+json`. Using a standard means clients and tools already know how to read it. Our `Problem` record from Middleware is this shape, minus two fields this lesson adds.
3. **Operational error**: This is a failure you expected could happen: bad input, a missing dish, a finished pot. It is part of normal life, and the client should be told clearly.
4. **Programmer error**: This is also called a **bug**. It is a failure you did not expect: a typo, a null you forgot about, a database that is down. The client gets a plain 500; you get the full details in the log.
5. **Stack trace**: This is the list of method calls that were running when an error happened. It is gold for you when debugging, and it must never reach a client, because it shows the inside of your code to anyone who asks.
6. **Request ID**: This is a unique label given to each request. Put it in the error answer and in your log, and when a customer says "it failed", you can find exactly what happened. Part 2 adds it; this lesson reserves its field.

## Step 1: choose the shapes, formally
<!-- bite: e6e1e51f-0735-4bac-afaf-16e5deb5e2b1 -->

**Success** will always look like a record with `data` (and `meta` beside it for lists):

```json
{ "data": { "id": 1, "name": "Jollof rice", "priceNaira": 1500, "available": true } }
```

Note the numbers: our ids are JSON numbers, because Java `long` is the id type (Express's subject hands ids over as text, since its numbers cannot hold every `bigint` — a difference that costs us nothing and buys the client arithmetic). The envelope itself arrives in part 2; the shape is chosen now so nothing later negotiates it.

**Errors** are problem details, and `Problem` grows the two extension fields the standard allows: `requestId` (part 2 fills it) and `errors` (the structured issue list, replacing the joined sentence). New `shared/Problem.java` and `shared/InputIssue.java`:

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.util.List;

@JsonInclude(JsonInclude.Include.NON_NULL)
public record Problem(String type, String title, int status, String detail, String code,
                      String requestId, List<InputIssue> errors) {

    public Problem(String type, String title, int status, String detail, String code) {
        this(type, title, status, detail, code, null, null);
    }
}
```

```java
package com.mamaput.mamaput.shared;

public record InputIssue(String in, String path, String message) {
}
```

Read the fields as the contract:

1. `type` is a link naming the kind of problem. It need not resolve today, but it can carry docs later.
2. `title` is short and the same for every problem of that kind.
3. `status` repeats the HTTP status, so the body makes sense alone (in a log, say).
4. `detail` is the human explanation for *this* case.
5. `code` is our own extra field, a short word a program checks with an `if`. The standard explicitly allows extension members like this.
6. `requestId` is the second extra, filled in part 2.
7. `errors` is the third, present only on validation refusals: one `InputIssue` per problem, saying where it was (`body` or `query`), which field, and why — the structured form of part 2's joined sentence.

`@JsonInclude(NON_NULL)` keeps the two new fields out of problems that do not carry them, so a dish 404 stays five fields as clients already read it. The delegating five-field constructor keeps every existing handler compiling untouched while the advice converges below; part 2 deletes it when the request ID lands.

Is an envelope the only right choice for success? No — many good APIs send bare bodies and standardise only errors. We choose the envelope because it gives `meta` a fixed home when pagination arrives, and because "it is always in `data`" is one less thing for the app developer to remember. Whichever you choose, the rule is the same: **choose once, and never mix** (part 2 finishes the mixing-out).

## Seeing the two shapes
<!-- bite: d80aef20-fd9e-40e5-9014-2758c5f3bace -->

Both shapes side by side, before part 2 wires the second field of each.

![The two shapes every answer takes in this subject: success is an envelope with data and optional meta beside it, and every error is a problem details object sent as application/problem+json with type, title, status, detail, code and requestId, plus an errors list on a validation refusal.](../../../images/sb2-shapes.svg)

## Step 2: one kind vocabulary, in business words
<!-- bite: d1e8db96-f64c-4259-8214-0e3582a9ee9f -->

Middleware and Structuring gave each refusal its own exception class — good Java, and the handlers multiplied with them. What they lack is the shared vocabulary: the advice currently re-derives "dish missing and order missing are both 404s" in prose, one method at a time. Give the vocabulary a home in `shared/`, as an enum of kinds and a base class carrying kind plus code. No status anywhere near the services:

```java
package com.mamaput.mamaput.shared;

public enum ErrorKind {
    INVALID(400),
    UNAUTHENTICATED(401),
    FORBIDDEN(403),
    NOT_FOUND(404),
    CONFLICT(409),
    RULE_BROKEN(422);

    private final int status;

    ErrorKind(int status) {
        this.status = status;
    }

    public int status() {
        return status;
    }
}
```

```java
package com.mamaput.mamaput.shared;

public abstract class ApiException extends RuntimeException {

    private final ErrorKind kind;
    private final String code;

    protected ApiException(ErrorKind kind, String code, String message) {
        super(message);
        this.kind = kind;
        this.code = code;
    }

    public ErrorKind kind() {
        return kind;
    }

    public String code() {
        return code;
    }
}
```

The status lives on the enum, in `shared/` beside the advice that uses it — the handler-side knowledge, kept handler-side. Two kinds are declared ahead of their first use, said out loud so nobody thinks them dead code by accident: `UNAUTHENTICATED` is already spent by the kitchen guard's 401 (which the interceptor still writes itself, for reasons Middleware taught), and `FORBIDDEN` plus `CONFLICT` get their exercises in the who-can-do-what arc and in Data with PostgreSQL 2's dish-with-orders refusal, respectively.

Now the exception classes shrink to declarations of kind, code and a case-specific message. `menu/DishNotFoundException.java`:

```java
package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DishNotFoundException extends ApiException {

    public DishNotFoundException(long dishId) {
        super(ErrorKind.NOT_FOUND, "dish-not-found", "Dish " + dishId + " was not found.");
    }
}
```

The message now names the dish — the constructor always received the id and threw it away. The other four follow the same pattern; here is the table, with `orders/BadQuantityException.java` shown as the second flavour:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadQuantityException extends ApiException {

    public BadQuantityException() {
        super(ErrorKind.RULE_BROKEN, "bad-quantity", "Quantity must be between 1 and 20");
    }
}
```

| Exception | Kind | Code | Message |
|---|---|---|---|
| `menu/DishNotFoundException` | `NOT_FOUND` | `dish-not-found` | "Dish {id} was not found." |
| `orders/OrderNotFoundException` | `NOT_FOUND` | `order-not-found` | "Order {id} was not found." |
| `orders/DishUnavailableException` | `RULE_BROKEN` | `dish-unavailable` | "Dish is finished" |
| `orders/BadQuantityException` | `RULE_BROKEN` | `bad-quantity` | "Quantity must be between 1 and 20" |

The codes are unchanged from Middleware and Structuring — clients reading them today keep reading them tomorrow. Only the carrier changed: what was four handler methods is now the `kind` and `code` fields on the exceptions themselves. Service code does not move a line; `throw new DishUnavailableException()` means exactly what it meant, now with its kind attached. (This is the Java spelling of Express's `AppError` with kinds: there, one class with a kind field; here, a small class hierarchy where the subclass *is* the refusal and the base carries the vocabulary. Same rule both ways — services speak business words, the advice speaks HTTP.)

## Seeing kinds become statuses
<!-- bite: 486a422c-afdf-4974-944e-5493ec7d4d75 -->

Services throw a kind; only the advice turns it into a status. Here is the whole table.

![Services throw named exceptions carrying a kind and a code in business words, and the one advice handler looks the status up by kind: invalid 400, unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422.](../../../images/sb2-error-kinds.svg)

## Step 3: the advice converges, and the parameter door closes
<!-- bite: 8ea7999e-1517-407b-954e-65c85b980f5f -->

`shared/ApiErrors.java` replaces its four per-exception methods with one, and its validation method grows the structured list. The title is derived from the code by one small helper, so `dish-not-found` reads "Dish not found" everywhere without a title table to keep in step:

```java
    @ExceptionHandler(ApiException.class)
    public ResponseEntity<Problem> apiError(ApiException ex) {
        return problem(ex.kind().status(), ex.code(), titleFor(ex.code()), ex.getMessage());
    }

    static String titleFor(String code) {
        String words = code.replace('-', ' ');
        return Character.toUpperCase(words.charAt(0)) + words.substring(1);
    }
```

The validation handler now builds issues instead of a sentence, through a `problemWith` helper that takes the list (the old `problem` delegates with `null`):

```java
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Problem> invalidRequest(MethodArgumentNotValidException ex) {
        List<InputIssue> issues = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> new InputIssue("body", error.getField(), error.getDefaultMessage()))
                .toList();
        return problemWith(400, "invalid-request", "Invalid request",
                "The request is not valid.", issues);
    }
```

And the wart from Input Validation 2 closes: parameter constraints throw `ConstraintViolationException`, whose violations carry a property path like `listMenu.maxPrice`. The handler keeps the last segment as the field name:

```java
    @ExceptionHandler(ConstraintViolationException.class)
    public ResponseEntity<Problem> invalidParameter(ConstraintViolationException ex) {
        List<InputIssue> issues = ex.getConstraintViolations().stream()
                .map(violation -> new InputIssue("query", lastSegment(violation), violation.getMessage()))
                .toList();
        return problemWith(400, "invalid-request", "Invalid request",
                "The request is not valid.", issues);
    }

    private static String lastSegment(ConstraintViolation<?> violation) {
        String path = violation.getPropertyPath().toString();
        int dot = path.lastIndexOf('.');
        return dot < 0 ? path : path.substring(dot + 1);
    }
```

Imports to add: `jakarta.validation.ConstraintViolation`, `jakarta.validation.ConstraintViolationException`, `java.util.List`. Delete the four old domain handler methods (the exceptions they named now arrive through `ApiException`) and the now-unused `Collectors` import; the type-mismatch, unreadable-body, no-route, status-exception and catch-all handlers stay as they are until part 2 finishes the table. `?maxPrice=0` now answers the same `400 invalid-request` problem as a bad body, with `errors` carrying `{in: "query", path: "maxPrice", ...}` — one door, two exception types behind it, named separately because Boot throws them separately.

## The Java in this lesson
<!-- bite: 851c7fc6-1a7e-4e79-b9b8-ca8a9478aa15 -->

1. **An enum with a field and constructor**: `ErrorKind` constants each carry their status through the enum constructor. The mapping table is data on the type, checked by the compiler: a kind without a status cannot be written.
2. **`abstract class ApiException extends RuntimeException`**: Subclasses must supply kind, code and message through `super(...)`; nobody can throw the base directly. Services throw the named subclass and the business vocabulary rides along free.
3. **A delegating secondary constructor on a record**: `Problem(type, title, status, detail, code)` calls the canonical one with `null, null`, so existing call sites compile while the shape grows. Part 2 deletes it once every caller passes all seven.
4. **`@JsonInclude(NON_NULL)`**: Jackson omits null-valued components, which is what stops every dish problem from sprouting empty `requestId` and `errors` fields before they have values.
5. **`violation.getPropertyPath().toString()`**: The path stringifies as `methodName.parameterName`. Taking the segment after the last dot isolates the parameter — honestly a small string convention of the validation provider, and the one place this handler depends on it.

## Common pitfalls
<!-- bite: d3dbdf5c-3b9a-452f-a88f-9364ffa84d52 -->

1. **Status codes creeping back into services.** If a new refusal needs a new status, the fix is a kind in `shared/`, never a number in the service that threw. The grep in Practice (`ResponseEntity` and status literals outside `shared/ApiErrors` and the guard) is the audit.
2. **Per-exception handler methods regrowing.** The kind system exists so a new refusal is a new exception class plus one enum constant at most — no advice edit. A handler method per refusal means the table has two homes again.
3. **Titles in two places.** `titleFor` derives from the code so the human title and the machine code cannot drift. Hand-typed titles per handler is how "Dish Not Found" and "dish-not-found" end up describing different problems.
4. **Dropping the messages' case detail.** The old fixed "Dish not found" threw away the id the constructor received. A `detail` that names the missing thing is the difference between a useful problem and a shrug.
5. **Treating the empty kinds as dead code.** `FORBIDDEN` and `CONFLICT` are declared for named future refusals (permissions, dish-with-orders). Deleting them "until needed" just reopens the vocabulary negotiation later.

## Check your understanding
<!-- bite: 061d359f-42a7-44f2-af66-96f3d6de75b9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fdebbda9" -->
   Why doesn't `ApiException` store an HTTP status code?

   - [x] Services throw it and services don't know about HTTP; the kind carries the meaning and the advice maps kind to status
   - [ ] Java exceptions cannot hold numbers
   - [ ] Every `ApiException` is answered with 500
   - [ ] The client chooses the status from the code

   <details><summary>Answer</summary>

   The kind says *what* went wrong in business words. The same exception can be thrown from a background job later, where there is no status at all — only the kind still means something.

   </details>

2. <!-- q: exact id="131afd6e" answer="409" -->
   The kind table maps invalid 400, unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422. A service throws an `ApiException` of kind `CONFLICT` with code `dish-has-orders`. What status does the client get?

   <details><summary>Answer</summary>

   `409`: the request clashes with current state — the dish still has orders pointing at it. Data with PostgreSQL 2 is where this kind first fires in this subject.

   </details>

3. <!-- q: mcq id="4dcfae3d" -->
   A problem body has `type`, `title`, `status`, `detail`, `code`, `requestId` and `errors`. Which field is meant for a *program* to check with an `if`?

   - [x] `code`, such as `"dish-unavailable"`
   - [ ] `detail`
   - [ ] `title`
   - [ ] `errors`

   <details><summary>Answer</summary>

   `detail` is words for a human and may be reworded; `code` is a short, fixed word a client can branch on. `errors` carries per-field detail for validation refusals specifically.

   </details>

4. <!-- q: open id="e4ce492e" -->
   Before this lesson, adding a refusal meant adding an exception class *and* a handler method. What does the kind system reduce that to, and why does it matter?

   <details><summary>Answer</summary>

   A new exception class extending `ApiException` with its kind and code — usually no advice edit at all, since one handler serves every subclass. The mapping table then has exactly one home (the enum), so kinds, codes and titles cannot drift between the throwing site and the answering site.

   </details>

5. <!-- q: gap id="f799003f" answers="data" -->
   In the chosen success shape, every answer puts its content in the same field of the envelope: an object holding `{ "___": ... }`, with `meta` beside it for lists.

   <details><summary>Answer</summary>

   `data`. Part 2 wraps every success in it; this lesson chooses the shape and builds the error side first, as the siblings sequence it.

   </details>

6. <!-- q: mcq id="1906664a" -->
   `?maxPrice=0` breaks `@Min(1)` on a query parameter. Which exception reaches the advice, and what code does the client get?

   - [x] `ConstraintViolationException`, answered 400 `invalid-request` with an `errors` entry `{in: "query", path: "maxPrice"}`
   - [ ] `MethodArgumentNotValidException`, answered 400 `invalid-request`
   - [ ] Nothing — Boot's default body, as before this lesson
   - [ ] `MethodArgumentTypeMismatchException`, answered 400

   <details><summary>Answer</summary>

   Parameter constraints and body constraints throw different types in Spring MVC; the handler added in Step 3 names the parameter one and routes it to the same invalid-request problem, closing Input Validation 2's wart.

   </details>

7. <!-- q: open id="3af0fa01" -->
   `DishNotFoundException`'s constructor always received the dish id. What did the old fixed message waste, and what does the new detail buy the phone app?

   <details><summary>Answer</summary>

   The old "Dish not found" discarded which dish was missing, forcing the client to guess from context. "Dish 99 was not found." carries the case detail in the problem's human field while `code` stays branchable — the app can name the exact dish in its own error message.

   </details>

8. <!-- q: mcq id="1edac31f" -->
   Between this lesson and the next, successes are still bare records while errors wear the full new shape. How should a reader take that?

   - [x] As a named, temporary step: the envelope shape is chosen here and applied to controllers in Errors 2, the siblings' sequence
   - [ ] As the final design: envelopes are only for errors in this subject
   - [ ] As a mistake to fix by reverting the Problem change
   - [ ] As proof the envelope was a bad choice

   <details><summary>Answer</summary>

   The lesson chooses both shapes, builds the error side, and says plainly that successes move next lesson. API-wide consistency is the end state; the one-lesson gap is sequencing, not design.

   </details>

## Practice
<!-- bite: e3d42497-156a-4d45-8437-075b7ef6ab63 -->

1. Add a plain unit test (no Spring context, the Wiring Dependencies shape) asserting the vocabulary directly:

```java
    @Test
    void dishNotFoundCarriesItsKind() {
        DishNotFoundException ex = new DishNotFoundException(99);
        assertEquals(ErrorKind.NOT_FOUND, ex.kind());
        assertEquals("dish-not-found", ex.code());
        assertEquals("Dish 99 was not found.", ex.getMessage());
    }
```

2. Run the refusal matrix and read the new shapes: `GET /menu/99` (404, detail names the dish), `POST /orders` dish 3 quantity 1 (422 `dish-unavailable`), quantity 21 (422 `bad-quantity`), `GET /menu?maxPrice=0` (400 with the query issue listed), and the price-0 dish POST from Input Validation 2 (400 with two body issues).

**Done when** the unit test passes under `./mvnw test`, `grep -rn "ResponseEntity" src/main/java/com/mamaput/mamaput/menu src/main/java/com/mamaput/mamaput/orders` shows no status-bearing code outside controllers' success answers, and every curl above answers the predicted status, code and `errors` listing.

## Your project so far
<!-- bite: 905255fa-c82d-456f-879a-3ebd890e5ebe -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── menu/
    │   └── DishNotFoundException.java  ← now an ApiException (kind + code + named detail)
    ├── orders/
    │   ├── OrderNotFoundException.java ← ApiException NOT_FOUND
    │   ├── DishUnavailableException.java ← ApiException RULE_BROKEN
    │   └── BadQuantityException.java   ← ApiException RULE_BROKEN
    └── shared/
        ├── Problem.java                ← 7 fields; requestId + errors reserved, NON_NULL omitted
        ├── InputIssue.java             ← NEW: in / path / message
        ├── ErrorKind.java              ← NEW: the kind-to-status table
        ├── ApiException.java           ← NEW: abstract base carrying kind + code
        └── ApiErrors.java              ← one ApiException handler; parameter door closed
```

Services did not change a line of logic. What changed is that their refusals now arrive at the advice pre-labelled in business words, and the advice answers from one table.

## Before moving on
<!-- bite: e45f1106-0ab3-428d-9574-929074edd0e7 -->

Services speak in business words: they return what they promised, or throw a named exception with a kind and a code. The error shape is formal, the parameter door is covered, and successes are chosen but not yet wrapped.

What remains from Middleware's promises: a request ID on every answer so a customer's "it failed" can be matched to a log line, the method-not-allowed door named properly, the no-route code renamed to match its siblings, and `{ data }` on every success. One lesson finishes the table.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2: One Error Handler]]. A request ID stamped by the filter and carried into every problem, the full door table, and the envelope on every success.

## Related
<!-- bite: 86e06f02-afcd-4831-94d0-87339856b68d -->

- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea in any framework
- [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|Previous: Input Validation 2]]

## About this lesson
<!-- bite: d0836eaf-8231-4502-b724-4e4d1e953b25 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 and Java 21.0.13. `?maxPrice=0` now answers 400 with `errors` naming `maxPrice`, a bad dish lists both of its problems, and dish 99 answers 404 by name. **Not run:** the Practice.
- **Level:** Intermediate. Lesson 10, part 1 of 2 on errors, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the envelope and problem-details shapes with extension fields, `ErrorKind` and `ApiException` replacing per-exception handlers, derived titles, and closing the parameter-constraint door.
