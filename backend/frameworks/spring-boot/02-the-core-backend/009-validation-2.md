---
id: f1bc02b6-db29-4d8c-876d-933cc209411f
---

# Input Validation 2: Checking Every Request

**Checking a request means running each piece of it through its description before the handler body does anything else, and refusing the request if any piece fails.**

## Before you start
<!-- bite: 19bcbb5e-5228-4130-b173-dcf901c22b6a -->

You should have the annotated records from [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1]]: constraints on `NewDish`, `DishChanges`, `PlaceOrder` and `StatusChange`, and `@Validated` with `maxPrice` on the menu controller.

After this lesson you will be able to:

1. Switch body validation on with `@Valid`, and name the exact exception each failure kind throws.
2. Answer every door failure as a 400 problem that lists what is wrong, from one advice class.
3. Tell apart a validation problem (400) from a broken business rule (422) with cases, not slogans.

## What checking a request means
<!-- bite: 4f07d97c-62e8-46cc-95d5-ad867d1f3b61 -->

In part 1 we described good input on the records, but no handler asks for the check yet. So how does every route enforce the description in one annotation, and what should the client hear when input fails — in every one of the three ways it can fail? In Spring the pieces fail at three different moments, and honest handling starts by naming all three:

1. **Binding fails.** The body is not JSON, or a field's JSON kind cannot become the declared Java type (`"free"` into an `int`). Spring throws `HttpMessageNotReadableException` while preparing arguments, before any handler code — and before the validation advice of Middleware even existed in named form.
2. **Validation fails.** The body binds, but breaks a constraint (`@NotBlank`, `@Positive`). `@Valid` makes Spring throw `MethodArgumentNotValidException`, carrying every broken rule at once.
3. **Conversion fails.** Query or path text cannot become its declared type (`cheap` into `Integer`). Spring throws `MethodArgumentTypeMismatchException` before the handler runs.

Part 1 pinned the door status at **400** for all three, following Express and Flask against FastAPI's native 422, and Boot's own defaults already speak 400 here — so this lesson costs no status change at all. What it buys is our shape: one problem dialect, three codes' worth of precision, listed problems.

## Where we stopped
<!-- bite: 9c974a8c-1134-4c25-a69d-f914a5248c1c -->

Part 1 ended with descriptions that protect the bodies not at all: the no-name, price-0 dish still stores, because nothing asks the validator. The query door is half-switched already (`@Validated` is live), but its refusal still comes out as a 500 — the named wart. By the end of this lesson the bad dish gets a 400 naming both problems, nothing reaches the service, and the remaining wart moves to Errors 1.

## Step 1: three handlers, one door each
<!-- bite: 56299cb8-5b93-4a59-ba0e-a66e5f236e47 -->

`shared/ApiErrors.java` gains three handler methods, inserted above the catch-all (file position is decoration — Spring picks the handler by exception type specificity, so a named handler always beats the `Exception` catch-all). Add the imports with them:

```java
import java.util.stream.Collectors;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
```

```java
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Problem> invalidRequest(MethodArgumentNotValidException ex) {
        String detail = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> error.getField() + ": " + error.getDefaultMessage())
                .collect(Collectors.joining("; "));
        return problem(400, "invalid-request", "Invalid request", detail);
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public ResponseEntity<Problem> typeMismatch(MethodArgumentTypeMismatchException ex) {
        return problem(400, "invalid-request", "Invalid request",
                "Parameter " + ex.getName() + " has the wrong type.");
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ResponseEntity<Problem> unreadable(HttpMessageNotReadableException ex) {
        return problem(400, "malformed-json", "Malformed JSON",
                "The request body is not valid JSON, or a value is missing or has the wrong type.");
    }
```

Read the three doors slowly:

- **Validation** joins *every* field error into one detail — the helper at the counter saying everything wrong in one go. (Errors 1 gives the list its own structured `errors` field; today it rides in the detail sentence.)
- **Type mismatch** names the parameter and nothing more. The text the client sent is theirs; echoing it back teaches nothing and can echo back a great deal.
- **Unreadable body** answers with a fixed sentence and *no* cause. Jackson's exception knows field names, offsets and snippets of your body; door three of Errors 2's lesson — unknown errors leak nothing — applies here too. The exception is consumed, never quoted.

Note what is deliberately absent: a handler that answers `400` by widening the catch-all. Middleware left the catch-all as the 500 door on purpose. Each binding failure gets its own named door, so a future exception type cannot silently fall into the wrong shape.

## Step 2: switch the bodies on
<!-- bite: 539aaac7-2ae6-403d-9b0b-acba340d266d -->

`@Valid` before each `@RequestBody` parameter is the whole switch. In `menu/MenuController.java`:

```java
    @PostMapping
    public ResponseEntity<Dish> addDish(@Valid @RequestBody NewDish input) {
        Dish dish = menuService.add(input);
        return ResponseEntity.status(201)
                .header("Location", "/menu/" + dish.id())
                .body(dish);
    }

    @PatchMapping("/{dishId}")
    public Dish changeDish(@PathVariable long dishId, @Valid @RequestBody DishChanges changes) {
        return menuService.change(dishId, changes);
    }
```

And in `orders/OrdersController.java`, the same one-word change on both bodies:

```java
    @PostMapping
    public ResponseEntity<Order> placeOrder(@Valid @RequestBody PlaceOrder input) {
        // unchanged below
    }

    @PatchMapping("/{orderId}/status")
    public Order changeStatus(@PathVariable long orderId, @Valid @RequestBody StatusChange input) {
        // unchanged below
    }
```

With the import `jakarta.validation.Valid` added to each controller. The handler bodies do not move a line: after the annotation, `input` is the bound *and* checked record — trimmed name, in-range price, positive quantity — or the method never started. That is the door working as advertised: services downstream trust the type completely.

## Trying the doors
<!-- bite: 7cf53655-ed09-4a25-b900-64978d3d8524 -->

```bash
curl -s -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"priceNaira": 0}'
# 400 invalid-request, detail:
# "name: must not be blank; priceNaira: must be greater than or equal to 1"

curl -s -X POST http://localhost:8080/menu \
  -H "Content-Type: application/json" -H "X-Staff-Key: jollof123" \
  -d '{"name": "Ofada", "priceNaira": "free"}'
# 400 malformed-json — the text "free" cannot bind to an int at all

curl -s "http://localhost:8080/menu?maxPrice=cheap"
# 400 invalid-request — "cheap" cannot convert to Integer:
# "Parameter maxPrice has the wrong type."
```

(The two problems in the first answer can come in either order. A dish sent with no price at all also gets the second answer: an `int` can't be empty, so reading the JSON fails before any rule is checked.)

What about `?available=maybe`? Spring can't turn that text into true or false, so it gets the same kind of answer as the third request: 400, "Parameter available has the wrong type." The `?maxPrice=0` problem is still open: it converts to a number, breaks `@Min`, and falls to the catch-all as a 500. Errors 1 gives that exception, `ConstraintViolationException`, its own door.

## Validation is not business rules
<!-- bite: cadd7039-641b-4a78-846d-bf08f438d8e1 -->

Now the orders, where the line from part 1 pays out. `PlaceOrder` asks only: is `quantity` a positive whole number, is `dishId` there as a long? Everything about *this moment* — plates available, the kitchen's 20-plate limit, whether the dish exists — belongs to `OrdersService`, where Structuring put it. That is also why the answers differ:

| Problem | Example | Status |
|---|---|---|
| Malformed input | `quantity: "two"`, `quantity: -3`, price `0`, blank name | 400 Bad Request |
| Thing doesn't exist | dish 999 | 404 Not Found |
| Breaks a business rule | 25 plates, or a finished dish | 422 Unprocessable Content |

Try the middle column against the code:

```bash
curl -s -X POST http://localhost:8080/orders \
  -H "Content-Type: application/json" \
  -d '{"dishId": 1, "quantity": -3}'
# 400 invalid-request — "quantity: must be greater than 0"

curl -s -X POST http://localhost:8080/orders \
  -H "Content-Type: application/json" \
  -d '{"dishId": 1, "quantity": 21}'
# 422 bad-quantity — "Quantity must be between 1 and 20" (the service, as before)

curl -s -X POST http://localhost:8080/orders \
  -H "Content-Type: application/json" \
  -d '{"dishId": 99, "quantity": 1}'
# 404 dish-not-found — shape fine, the dish is not there
```

A client reading 400 knows "my code sent garbage, fix the code". A client reading 422 knows "the request was fine, but the answer is no — show the user why". Same body shape, different meaning, and the meaning lives in the status plus the `code`.

## Seeing which status
<!-- bite: c391c02d-5cb1-4dfb-89c2-d3d07572d6d7 -->

The order Mama Put's code checks things for `POST /orders`, and the status each failure gets. The door checks the shape; everything after it is the service.

![Choosing the status for POST /orders in the order the code checks them: malformed input is 400 at the binding and validation door, more than 20 plates is a business refusal answered 422 by the service, a missing dish is 404 and a finished dish is 422, otherwise the order is placed with 201.](../../../images/sb2-status-choice.svg)

## The Java in this lesson
<!-- bite: d6de0987-689e-43dc-9f58-c2f009ad90ec -->

1. **`@Valid`**: One annotation, one switch. It asks Spring to run Bean Validation on the bound argument before the method body, and to throw `MethodArgumentNotValidException` carrying the `BindingResult` when rules break. Forget it on one parameter and that endpoint silently reopens — the grep in Practice is the net.
2. **`ex.getBindingResult().getFieldErrors()`**: The exception carries the full result object, and `getFieldErrors()` lists one `FieldError` per broken constraint — field name plus the validator's message. Joining them is our sentence; the data was complete before we touched it.
3. **`Collectors.joining("; ")`**: `stream().map(...).collect(...)` reduces the error list to one string with a separator between items. It is the whole "say everything at once" mechanism in one call.
4. **Most-specific-handler selection**: Spring matches the thrown type against every `@ExceptionHandler` and picks the most specific. That is why these three methods can sit anywhere in the file and still beat the catch-all — and why a future handler for a supertype would never shadow them.
5. **Consuming the unreadable-body cause**: `HttpMessageNotReadableException` wraps the parser's exception. Our handler answers a fixed sentence and drops the cause — deliberate information hiding, the same rule as the 500 door's generic sentence.

## Common pitfalls
<!-- bite: ab0b487a-c223-4f3b-8d1f-080f50e8a345 -->

1. **One `@Valid` forgotten.** Four body parameters, four switches. A single missing one reopens that endpoint with no error anywhere — annotations describe, only the switch enforces. Grep for `@RequestBody` without `@Valid` after every new route.
2. **Validating again in the service.** Pick the door. Inside, trust the record; a second check in the service either duplicates the rule (and drifts) or admits the rule was never really at the door.
3. **Stopping at the first problem.** The exception carries all of them; a handler that reports only `getFieldErrors().get(0)` sends the client on three more round trips.
4. **Putting the business rule in the record.** `@Max(20)` on `quantity` looks tidy and is wrong twice over: it answers 400 for a well-formed request, and it abandons every caller that does not pass this door.
5. **Quoting the parser.** Building the malformed-JSON detail from the exception message leaks Jackson internals and pieces of the client's own body back at them. Fixed sentence, always.
6. **Assuming the query door is covered by the body door.** `?maxPrice=0` throws a different exception (`ConstraintViolationException`) than any body failure. Errors 1 covers it; until then it is the named wart, and a handler table is only as good as its longest row.

## Check your understanding
<!-- bite: 199d6781-1323-4f61-aaa8-04998664fcc1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="18b5649f" -->
   A customer orders 30 plates of jollof. Which layer refuses it, and with which status?

   - [x] `OrdersService` refuses it, 422 `bad-quantity`
   - [ ] The record's validation refuses it, 400
   - [ ] Jackson refuses it at binding, 400
   - [ ] `OrdersController` refuses it, 409

   <details><summary>Answer</summary>

   30 passes `@Positive` — it is a sensible whole number — so the door lets it through. The 20-plate limit is a business rule in the service, answered 422. The same order with `"quantity": -3` is the 400 case: negative is not a sensible request at all.

   </details>

2. <!-- q: exact id="1ad64c85" answer="400" -->
   The same order arrives with `"quantity": -3`. What status does the client get?

   <details><summary>Answer</summary>

   `400`, code `invalid-request`: `@Positive` on `PlaceOrder.quantity` breaks at the door, in the joined detail.

   </details>

3. <!-- q: mcq id="03835122" -->
   A client posts `{"priceNaira": "free"}` (no name) to `/menu`. Which door answers, and what does the detail contain?

   - [x] The unreadable-body door: 400 `malformed-json`, a fixed sentence with nothing from the parser
   - [ ] The validation door: both `name` and `priceNaira` issues listed
   - [ ] The 500 catch-all, because binding failed before the handler
   - [ ] The dish is stored, price unconverted

   <details><summary>Answer</summary>

   `"free"` cannot bind to `int`, so binding fails before validation ever runs — the name complaint is never reached. The handler consumes the cause and answers the fixed malformed sentence, leaking nothing.

   </details>

4. <!-- q: open id="435b7fc9" -->
   After `@Valid` validation, a handler passes the raw request body to the service instead of the bound record (say, by re-reading it). What goes wrong?

   <details><summary>Answer</summary>

   The checked values are the record's: trimmed name, in-range price, unknown fields already dropped. Re-reading the raw body resurrects the untrimmed name and the sneaky extra fields the door existed to remove — validation performed, then thrown away.

   </details>

5. <!-- q: mcq id="d65ad897" -->
   `GET /menu?maxPrice=cheap` answers 400 `invalid-request` naming `maxPrice`. Which mechanism produced that refusal?

   - [x] Conversion: the text could not become an `Integer`, throwing the type-mismatch exception
   - [ ] Validation: `@Min(1)` rejected the converted value
   - [ ] The service, which checks the string itself
   - [ ] The kitchen interceptor

   <details><summary>Answer</summary>

   `MethodArgumentTypeMismatchException` is thrown while Spring prepares arguments, before `@Min` ever sees a number. Validation's own query failures (`0` under `@Min(1)`) throw `ConstraintViolationException` instead — Errors 1's door.

   </details>

6. <!-- q: open id="293059f1" -->
   Why does `ApiErrors` need three new handlers instead of teaching the catch-all to answer 400 for binding failures?

   <details><summary>Answer</summary>

   The catch-all is the bug door: unknown exceptions are logged in full and answered 500 so they stay visible as ours. Folding expected client errors into it would mislabel them as server faults, lose the per-kind `code` and listing behaviour, and hide the next binding failure kind that arrives. Named doors, one per failure kind, keep the 500 meaning "our bug".

   </details>

7. <!-- q: gap id="551fa90e" answers="Valid" -->
   The switch that runs Bean Validation on a `@RequestBody` parameter before the handler body is the annotation `@___` placed beside it.

   <details><summary>Answer</summary>

   `@Valid`. One per body parameter — and the grep in Practice exists because forgetting one reopens that endpoint silently.

   </details>

8. <!-- q: mcq id="097d6468" -->
   Today, `GET /menu?maxPrice=0` converts cleanly and breaks `@Min(1)`. Who answers it, and what closes the wart?

   - [x] The catch-all answers it today, with a 500; Errors 1 adds a `ConstraintViolationException` handler in our problem shape
   - [ ] The new validation handler, because all validation failures share one exception type
   - [ ] The menu service, which re-checks the range
   - [ ] Nobody — the request is refused by Tomcat

   <details><summary>Answer</summary>

   Parameter constraints throw `ConstraintViolationException`, a different type from the body door's, and no handler names it yet, so the catch-all answers 500. Errors 1 names that type and routes it to the same 400 `invalid-request` problem, with the issue listed in `in`, `path` and `message` form.

   </details>

## Practice
<!-- bite: ccfadc02-9d1d-47cb-862e-21154b7f2ec2 -->

1. Run the six curls from this lesson (`priceNaira: 0`, `priceNaira: "free"`, `maxPrice=cheap`, `quantity: -3`, `quantity: 21`, dish 99) and predict each status and code before looking. Include `?available=maybe` in your run and check that it answers 400.
2. Audit the switch: `grep -rn "@RequestBody" src/main/java` and confirm every occurrence carries `@Valid` on the same parameter. Fix any miss and re-run the matching curl.

**Done when** all six curls give the predicted status and code, the audit grep shows no unvalidated body parameter, and your `available=maybe` answer is written down somewhere you will find it at live-check time.

## Your project so far
<!-- bite: 0a4e161b-709b-4482-ae47-3dfa2bab9051 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── menu/
    │   └── MenuController.java      ← @Valid on both bodies (list unchanged)
    ├── orders/
    │   └── OrdersController.java    ← @Valid on both bodies
    └── shared/
        └── ApiErrors.java           ← gains the three binding-door handlers (400s)
```

Every body now passes the door before a handler starts, and every refusal speaks problem-plus-code. What the refusals don't carry yet: a structured issue list, a request ID, and the parameter-constraint door. Those are the error lessons, next.

## Before moving on
<!-- bite: 23428944-5a51-4fae-804e-93312c07474a -->

Nothing gets past the door now without matching its record, and what gets through is trusted all the way down. But look at the answers our app gives when things fail. Validation speaks one joined sentence in `detail`; dish and order refusals speak their exception messages; the no-route answer still says `not-found`; the successes are still bare records and lists. It works, and a client must still guess at edges.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1: One Shape, in Business Words]]. One problem vocabulary with kinds instead of statuses in the services, one shape for every answer, and the parameter door covered.

## Related
<!-- bite: f4037700-26f3-4f7f-85fc-10f35543b2ec -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework
- [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Previous: Input Validation 1]]

## About this lesson
<!-- bite: 7798793a-8ad5-4515-a28f-a6994e031563 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 and Java 21.0.13. All six requests answered with the statuses shown, and so did `?available=maybe` (400) and `?maxPrice=0` (500).
- **Level:** Intermediate. Lesson 09, part 2 of 2 on input validation, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers `@Valid` switching, the `MethodArgumentNotValidException` / type-mismatch / unreadable-body handler table at 400, listing every problem, and the validation-versus-business-rule status line with worked cases.
