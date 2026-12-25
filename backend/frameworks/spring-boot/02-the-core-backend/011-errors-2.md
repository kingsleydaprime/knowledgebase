---
id: a59b00ab-fc8d-42cb-970a-43726503ad6c
---

# Errors and Structured Responses 2: One Error Handler

**An error handler is the one place every failure is turned into an answer with a status and a shape, so no route has to do it.**

## Before you start
<!-- bite: 1e7870fa-5b15-4553-8db0-926d1afc8907 -->

You should have `shared/ErrorKind`, `shared/ApiException` and the extended `Problem` from [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]], with services throwing named exceptions and the parameter-constraint door covered.

After this lesson you will be able to:

1. Stamp a request ID in the filter and read it in the advice, so every problem and every log line can be matched.
2. Name every door in the handler table: domain, binding, no-route, wrong-method, status-exception and bug — and say which code each answers.
3. Wrap every success in the `{ data, meta }` envelope without touching the services.

## What an error handler is
<!-- bite: 7aead546-1d37-4f15-8113-36f16fe28d03 -->

In part 1 the services learnt to speak in kinds. So who stamps every request with an ID the client can quote, which door answers each remaining failure, and what wraps every success? Express writes that place as one middleware with three doors. Spring writes it as one `@RestControllerAdvice` class whose `@ExceptionHandler` methods Spring selects by exception-type specificity — one handler *set*, several doors, same idea. Middleware built the first three doors; Validation built the binding doors; Errors 1 built the kind door. This lesson finishes the set, adds the request ID that ties answers to logs, and wraps the successes.

## Where we stopped
<!-- bite: 6cd615ca-6d42-44aa-ba2a-42ffa49ef907 -->

Errors 1 left four named gaps:

1. `requestId` is reserved in `Problem` but always `null` — an omitted field, and support still cannot match a customer's "it failed" to a log line.
2. The no-route answer still uses the older code `not-found`, while its sibling doors speak `dish-not-found`, `order-not-found` — one of these is not like the others.
3. A wrong method on a known path (`POST /menu/2`) still answers Boot's default body. Middleware's Practice asked you to build this door yourself; it joins the table now, properly.
4. Successes are still bare records and lists — the envelope is chosen, not yet worn.

## Step 1: a request ID, stamped outermost
<!-- bite: be97e7d3-8c2c-4aa6-9cd4-7cc58825517a -->

The ID belongs to the outermost frame, which in this app is `LogRequestsFilter` — it already stamps a header and a timer on the way in, and it frames even the no-route dispatch. Its `doFilterInternal` gains three lines on the way in, and its log line gains the ID on the way out:

```java
    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        long started = System.nanoTime();
        String requestId = UUID.randomUUID().toString();
        request.setAttribute("requestId", requestId);
        response.setHeader("X-Request-Id", requestId);
        response.setHeader("X-Mama-Put", "open");
        try {
            chain.doFilter(request, response);
        } finally {
            long elapsedMs = (System.nanoTime() - started) / 1_000_000;
            System.out.println(request.getMethod() + " " + request.getRequestURI()
                    + " -> " + response.getStatus() + " (" + elapsedMs + " ms)"
                    + " [" + requestId + "]");
        }
    }
```

With `import java.util.UUID;` added. `UUID.randomUUID()` is the JDK's practically-unique label generator — in prose, a UUID (universally unique identifier). Two stamps, two audiences: the **header** is for the client, who can quote it; the **request attribute** is for the app's own machinery further inside, which is the next step. The log line prints the same ID in brackets, so terminal and client quote the same string.

## Step 2: the advice reads the ID
<!-- bite: 5f66ff88-f807-4190-9396-4da2e51e4e6f -->

Advice methods run inside the request, so Spring offers the current request through `RequestContextHolder`. `ApiErrors` gains one small reader, and its `problemWith` helper — the single constructor call every door shares — fills the field from it:

```java
    private ResponseEntity<Problem> problemWith(int status, String code, String title, String detail,
                                                List<InputIssue> errors) {
        Problem body = new Problem(
                "https://mamaput.example/problems/" + code, title, status, detail, code,
                currentRequestId(), errors);
        return ResponseEntity.status(status)
                .contentType(MediaType.APPLICATION_PROBLEM_JSON)
                .body(body);
    }

    private static String currentRequestId() {
        if (RequestContextHolder.getRequestAttributes() instanceof ServletRequestAttributes attrs) {
            Object id = attrs.getRequest().getAttribute("requestId");
            return id == null ? null : id.toString();
        }
        return null;
    }
```

The `instanceof` pattern match says: if there is a servlet request in context (there is, during a dispatch), read its attribute; otherwise answer `null`, and `@JsonInclude(NON_NULL)` omits the field rather than printing `"requestId": null`. Outside a request — a plain unit test calling a handler method directly — problems simply have no ID. Honest absence over a fabricated label.

Two consequences now reachable. First, **delete the delegating five-field constructor** from `Problem` (Errors 1 kept it only so untouched handlers compiled): every caller passes all seven fields explicitly from here. Second, the catch-all logs under the same ID the client received:

```java
    @ExceptionHandler(Exception.class)
    public ResponseEntity<Problem> unexpected(Exception ex) {
        System.err.println("Unhandled error [" + currentRequestId() + "]: " + ex);
        return problem(500, "internal-error", "Something went wrong", "Something went wrong");
    }
```

The full exception — type, message, stack trace — goes to your terminal under that ID; the client still gets one fixed sentence. (Real logging replaces `System.err` in Observability 1; the ID plumbing is what matters here.)

## Step 3: the last two doors
<!-- bite: 4278fe36-40e8-4955-8b7f-c07288bff613 -->

The no-route door renames its code to sit beside the entity doors, one line:

```java
    @ExceptionHandler(NoResourceFoundException.class)
    public ResponseEntity<Problem> noRoute(NoResourceFoundException ex) {
        return problem(404, "route-not-found", "Not found",
                "No route matches " + ex.getResourcePath());
    }
```

And wrong-method — Middleware Practice's exercise, promoted to a lesson step — gets its named door:

```java
    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    public ResponseEntity<Problem> methodNotAllowed(HttpRequestMethodNotSupportedException ex) {
        return problem(405, "method-not-allowed", "Method not allowed",
                "Method " + ex.getMethod() + " is not supported for this path.");
    }
```

(Import `org.springframework.web.HttpRequestMethodNotSupportedException`.) The table is now complete. Read it as the whole failure contract of this API, in the order Spring's specificity selection prefers (most specific type first; file order never matters):

| Door | Status | Code |
|---|---|---|
| `ApiException` (our services) | by kind: 400/401/403/404/409/422 | the exception's code |
| body validation | 400 | `invalid-request` (+ `errors`) |
| parameter validation | 400 | `invalid-request` (+ `errors`) |
| type mismatch (query/path text) | 400 | `invalid-request` |
| unreadable body | 400 | `malformed-json` |
| no route | 404 | `route-not-found` |
| wrong method on a known path | 405 | `method-not-allowed` |
| `ResponseStatusException` (legacy door) | its status | `error-{status}` |
| anything else (a bug) | 500 | `internal-error` (logged in full) |

## Seeing the doors
<!-- bite: 0bda034e-1c21-4637-9b5f-8602f93f2430 -->

The handler set as a picture: every thrown exception leaves through exactly one door.

![The advice handlers in the order Spring picks them, most specific first: our ApiException subclasses become problems by kind, then the binding failures answer 400, an unknown path answers 404 route-not-found, a known path with the wrong method answers 405, and anything unrecognised is logged in full and answered 500 with only the request ID.](../../../images/sb2-error-doors.svg)

## Step 4: the guard aligns its shape
<!-- bite: e21d9d2f-1c50-469f-bd76-470495581fb9 -->

One caller still builds `Problem` by hand: `KitchenOnlyInterceptor`, which writes its own 401 body because a refusal is a normal stop, not an exception (Middleware's lesson, unchanged). Its construction now passes the same seven fields, reading the ID the filter stamped onto the very request it holds:

```java
        Object id = request.getAttribute("requestId");
        Problem body = new Problem(
                "https://mamaput.example/problems/kitchen-only",
                "Kitchen staff only",
                HttpStatus.UNAUTHORIZED.value(),
                "Only kitchen staff can change the menu.",
                "kitchen-only",
                id == null ? null : id.toString(),
                null);
```

Say the difference from Express out loud, because it is the one door whose mechanism genuinely differs: Express's kitchen middleware can *throw* an unauthenticated error into the handler chain, one door among equals. A Spring interceptor returning `false` ends the dispatch with whatever it wrote; no exception exists for the advice to catch. So the guard owns a complete answer — status, content type, body — and this lesson's job is only to keep that answer in the shared shape, request ID included. The `UNAUTHENTICATED` kind stays declared for the day authentication grows a proper mechanism.

## Step 5: success in the envelope
<!-- bite: a5f7425a-3a87-461e-aad4-ec850e39a105 -->

`shared/Envelope.java`, a generic record (Boot's Jackson writes records as JSON objects, `data` first):

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.util.Map;

@JsonInclude(JsonInclude.Include.NON_NULL)
public record Envelope<T>(T data, Map<String, Object> meta) {
}
```

Controllers wrap; services never hear about it. `menu/MenuController.java` changes its return types and wraps each result — three shapes cover all six methods:

```java
    @GetMapping
    public Envelope<List<Dish>> listMenu(@RequestParam(required = false) Boolean available,
                                         @RequestParam(required = false) @Min(1) Integer maxPrice) {
        List<Dish> dishes = menuService.list(available, maxPrice);
        return new Envelope<>(dishes, Map.of("count", dishes.size()));
    }

    @GetMapping("/{dishId}")
    public Envelope<Dish> getDish(@PathVariable long dishId) {
        return new Envelope<>(menuService.getOrThrow(dishId), null);
    }

    @PostMapping
    public ResponseEntity<Envelope<Dish>> addDish(@Valid @RequestBody NewDish input) {
        Dish dish = menuService.add(input);
        return ResponseEntity.status(201)
                .header("Location", "/menu/" + dish.id())
                .body(new Envelope<>(dish, null));
    }
```

`specials()` wraps exactly like `listMenu`, `changeDish` like `getDish`, and `orders/OrdersController.java` follows the same two patterns (`placeOrder` keeps its 201 and `Location`, body now `Envelope<Order>`). `meta` is `null` for single items — omitted by the annotation — and a one-entry `count` map for lists, the seed of the pagination metadata Listing 1 will grow. `204 No Content` answers stay empty, because no content means exactly that.

## Trying every door
<!-- bite: c8edaf6e-efcd-4308-ac62-31a988ea8953 -->

First bring the test along. The list now sits inside `data`, so in `MenuControllerTest` change `$[0].name` to `$.data[0].name`. Then send these:

```bash
curl -s http://localhost:8080/menu/2
# {"data":{"id":2,"name":"Beans and plantain","priceNaira":1200,"available":true}}

curl -s http://localhost:8080/menu/99
# {"type":"https://mamaput.example/problems/dish-not-found","title":"Dish not found","status":404,
#  "detail":"Dish 99 was not found.","code":"dish-not-found","requestId":"..."}

curl -s -X POST http://localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":3,"quantity":1}'
# 422 dish-unavailable

curl -s -X POST http://localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":1,"quantity":1'
# 400 malformed-json (the body above is missing its closing brace)

curl -s http://localhost:8080/suya
# 404 route-not-found

curl -s -X POST http://localhost:8080/menu/2
# 405 method-not-allowed
```

Every answer — including all four error shapes — should also carry the `X-Request-Id` header; `curl -i http://localhost:8080/nope` shows header and problem together, the filter's reach and the advice's shape in one response. Now break something on purpose: make `MenuService.list` throw `new RuntimeException("oops")` for one run. Predict what the client sees and what your terminal shows, then check — a 500 problem whose `requestId` matches the `Unhandled error [...]` line, stack trace and all, in your terminal only. Put the code back afterwards.

## The Java in this lesson
<!-- bite: 91d0bdf1-f442-4cfe-8283-0f314612d73d -->

1. **`UUID.randomUUID().toString()`**: The JDK's random label. `toString()` renders the canonical hyphenated form clients can quote back.
2. **`RequestContextHolder.getRequestAttributes()`**: Thread-local access to the current request's attributes, which is how advice code — invoked by framework machinery, not by your handler — reaches the request the filter stamped.
3. **`instanceof ServletRequestAttributes attrs`**: A pattern-matching instanceof: the cast and the variable in one move. Outside a servlet request the check fails cleanly and the ID is honestly absent.
4. **A generic record `Envelope<T>`**: One envelope type serves dishes, orders and lists; Jackson infers the component types from the values passed, so `data` always renders the real shape.
5. **`Map.of("count", dishes.size())`**: An immutable one-entry map for `meta`. Listing lessons will widen what lives beside `data`; the type does not change when they do.

## Common pitfalls
<!-- bite: 5898b578-9eef-4b64-95ff-4e98b22ca24a -->

1. **Deleting the delegating constructor and missing a caller.** The interceptor is the caller everyone forgets — it bypasses the advice, so no test of a handler catches it. Compile after deleting; the compiler names every remaining five-field call.
2. **Reading the request ID in non-request code.** Services and background threads have no `RequestContextHolder` servlet attributes; `currentRequestId()` answers `null` there by design. IDs for jobs come from the job's own context when that arc arrives, not from pretending this one exists.
3. **Enveloping the 204.** A `DELETE` answer with a body contradicts its own status. Single-item and list successes wrap; no-content stays empty.
4. **Printing `"requestId": null` instead of omitting.** The null-omission annotation is the shape contract; dropping it reintroduces a field clients must guess about on every problem.
5. **Quoting the unknown exception to the client.** The catch-all's fixed sentence is deliberate: unknown messages carry table names, paths and data. Full detail in your log under the ID, generic sentence on the wire — always.
6. **Renaming a code without saying so.** `not-found` became `route-not-found` in this lesson, in print, with the table beside it. Codes are a client contract; renaming silently is how phone apps break.

## Check your understanding
<!-- bite: e500adef-86cc-47b5-809a-706ffda33312 -->

Try each one before you open the answer.

1. <!-- q: mcq id="275660da" -->
   A customer quotes request ID `9f2c…` from a 500 problem. How did that same ID reach your terminal's `Unhandled error` line?

   - [x] The filter stamped it as a request attribute and response header; the advice read the attribute via `RequestContextHolder` and logged under it
   - [ ] The client sent it in a request header the server echoed
   - [ ] The catch-all generated a fresh ID and the filter fetched it back
   - [ ] Tomcat assigns IDs that both sides share automatically

   <details><summary>Answer</summary>

   One stamp, two readers: the header carries it to the client, the attribute carries it inward. The filter's own log line and the catch-all's log line both print it, so any of the three records can be matched to the others.

   </details>

2. <!-- q: exact id="d5c40d61" answer="405" -->
   `POST /menu/2` — a known path, a method no handler accepts for it. Which status and code does the client now get?

   <details><summary>Answer</summary>

   `405 method-not-allowed`, from the `HttpRequestMethodNotSupportedException` door — the door Middleware's Practice had readers build by hand.

   </details>

3. <!-- q: mcq id="e8b07748" -->
   Express's kitchen guard throws an unauthenticated error into the handler chain. Why does Spring's interceptor write its own problem body instead?

   - [x] Returning `false` ends the dispatch with whatever the interceptor wrote; no exception exists for the advice to catch
   - [ ] Interceptors are forbidden from throwing exceptions by the JVM
   - [ ] The advice only runs inside filters
   - [ ] A thrown exception would be caught by the 500 door

   <details><summary>Answer</summary>

   An interceptor refusal is a normal stop, so it owns a complete answer. The lesson keeps the mechanism and aligns the shape: same `Problem`, same request ID, written by the guard itself.

   </details>

4. <!-- q: open id="b6b9b56f" -->
   A unit test calls an `ApiErrors` handler method directly, outside any request. What does the problem body contain for `requestId`, and why is that the honest answer?

   <details><summary>Answer</summary>

   The field is omitted: there is no servlet request in context, so `currentRequestId()` answers `null` and null-omission drops the member. The test was not made by a request, so it gets no request's label — absence over fabrication.

   </details>

5. <!-- q: gap id="a046f4d7" answers="count" -->
   A list success carries `meta` beside `data`. In this lesson, the one entry installed is `"___"`, holding the list's size.

   <details><summary>Answer</summary>

   `count`: `Map.of("count", dishes.size())`. Pagination lessons widen `meta` later; the envelope type does not change.

   </details>

6. <!-- q: mcq id="0f45ed8d" -->
   The database is down and `menuRepository.list()` throws a connection exception. What does the client see, and what do you see?

   - [x] The client: a 500 `internal-error` problem with a request ID and one fixed sentence. You: the full exception and stack trace in the terminal under that ID
   - [ ] The client: the connection error's message, so they can report it precisely
   - [ ] The client: a 503 with the exception as `detail`
   - [ ] Nobody sees anything; the request hangs until timeout

   <details><summary>Answer</summary>

   Door: anything unrecognised is a bug. Unknown messages can contain internals, so the wire gets the generic sentence and the quoteable ID; the log gets everything.

   </details>

7. <!-- q: open id="0ced2a7b" -->
   `DELETE /menu/1` succeeds with the staff key. Its answer is *not* enveloped. Why is that consistent rather than an oversight?

   <details><summary>Answer</summary>

   `204 No Content` means exactly that — no body at all. The envelope standardises answers that carry content (`data`, plus `meta` for lists); wrapping an empty answer would contradict the status the client just read.

   </details>

8. <!-- q: mcq id="e5661cec" -->
   Which change of code renames the no-route door, and why was it worth doing in this lesson?

   - [x] `not-found` becomes `route-not-found`, beside `dish-not-found` and `order-not-found`, in the same lesson that completes the table
   - [ ] The exception type changes, so the code must follow
   - [ ] Clients were complaining about the old name
   - [ ] `titleFor` cannot derive a title from `not-found`

   <details><summary>Answer</summary>

   The vocabulary is a client contract; aligning the code family while the table is being printed — and saying so in the lesson — is the cheap moment. After clients ship against it, renames cost releases.

   </details>

## Practice
<!-- bite: 48fbd693-c646-4b15-90fc-4e3460874b90 -->

1. The deliberate break: make `MenuService.list` throw `new RuntimeException("oops")`, run the menu curls, and match the client's `requestId` to your terminal's `Unhandled error [...]` line and the filter's bracketed log line. Restore the method afterwards.
2. Header check: `curl -i http://localhost:8080/nope` — confirm `X-Request-Id` and `x-mama-put: open` ride together on the route-not-found problem, and that the printed ID equals the problem's `requestId` field.

**Done when** every curl in Trying every door gives the predicted status, code and envelope, the deliberate 500's three records (header, problem, terminal) share one ID, and no success outside the 204 answers without `data`.

## Your project so far
<!-- bite: 30eb2f03-440f-4cbc-b619-34b383d6b04e -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── menu/
    │   ├── MenuController.java     ← every success enveloped; 201 + Location kept
    │   └── DishNotFoundException.java
    ├── orders/
    │   └── OrdersController.java   ← enveloped the same way
    └── shared/
        ├── Problem.java            ← 7 fields, no delegating constructor
        ├── Envelope.java           ← NEW: data + optional meta
        ├── LogRequestsFilter.java  ← stamps X-Request-Id + attribute, logs it
        ├── KitchenOnlyInterceptor.java ← same Problem shape, ID included
        └── ApiErrors.java          ← full table: kind, binding ×4, route, method, status, bug
```

Mama Put API now speaks one language in both directions: every success carries `data`, every failure is a problem with a status, a code and a request ID, and bugs stay in your logs.

## Before moving on
<!-- bite: 10d72778-cb7c-4746-8228-baf4147f847f -->

But all our data still lives in lists that vanish on every restart. Mama added ofada rice yesterday; the app restarted; it is gone. Customers' orders, gone. And two customers can both "buy" the last plate at the same moment, because nothing stops them. A real backend needs a real database.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1: Tables and Migrations]]. Postgres in a container, tables with constraints the database itself enforces, and Flyway migrations that build them the same way on every machine.

## Related
<!-- bite: 99bbbbdf-5182-428a-b299-33bce2a56ef2 -->

- [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Previous: Errors and Structured Responses 1]]
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea in any framework

## About this lesson
<!-- bite: 9366d6ae-c7de-4319-9417-bec86f8203ef -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 and Java 21.0.13. All six requests answered with the statuses and codes shown, each error with its own `requestId`, and the tests passed.
- **Level:** Intermediate. Lesson 11, part 2 of 2 on errors, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers request-ID stamping and reading, completing the advice door table (route-not-found rename, method-not-allowed), aligning the write-it-yourself guard, and the `{ data, meta }` envelope on every success.
