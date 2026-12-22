---
id: 8d04a11a-c38a-498f-be63-63228474d347
---

# Middleware

**Middleware is code that wraps your app: some of it runs before your handlers, some after, and the response passes back through on its way out.**

## Before you start
<!-- bite: c8c5d65c-66d2-4459-abd7-c2e3e6b3df73 -->

You should have the menu controller from [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Routing]], and your orders controller from its practice.

After this lesson you will be able to:

1. Explain what a servlet filter, a handler interceptor and a `@ControllerAdvice` each wrap, and which home a given job belongs in.
2. Write a logging filter that sees every request — including the ones no route claims — and stamps a header on the way in.
3. Write an interceptor that guards the write routes, register it in a `WebMvcConfigurer`, and say what returning `false` from `preHandle` skips.
4. Shape the app's own 404 answers (missing dish and missing route alike) as problem details from one advice class.

## What middleware is
<!-- bite: 249f3b4f-ab25-46b9-ad3c-545c029b06ad -->

Our routes work, but some jobs don't belong to any one route: logging every request, "find this dish or 404", soon "is this person kitchen staff?". So where does work that runs around many routes go? Spring deliberately has Express's one `next()` chain split into typed layers. A **filter** is a servlet-level wrapper: it sees the request before Spring MVC (model-view-controller) even looks for a handler, and it decides with one line — `chain.doFilter(...)` — whether the request continues inward. An **interceptor** lives inside MVC: it wraps one handler method, with a before (`preHandle`), an after-success (`postHandle`) and an always-on-the-way-out (`afterCompletion`) moment. A **`@ControllerAdvice`** wraps the failures: when a handler throws, the advice turns the exception into your response shape in one place. Knowing which home a job belongs in is most of this lesson.

In this lesson we write the logging filter, see why order is behaviour at each layer, turn the repeated find-or-404 into one exception, guard the write routes with an interceptor, and shape both kinds of 404 as problem details.

## Where we stopped
<!-- bite: 52c48e93-71ff-4d81-abba-3b7066b5e0a4 -->

At the end of Routing we noticed three things that didn't fit inside any single route:

1. "Find the dish or answer 404", the same `findDish` call in GET, PATCH and DELETE — answered in Routing by throwing, but the shape is still Boot's default error JSON (JavaScript object notation).
2. Soon, "is this person kitchen staff?", which only the write routes need.
3. And nobody is logging anything: the terminal shows Boot's startup lines, not "PATCH /menu/2 took 1 ms".

These are all the same kind of thing: work that should happen **around** your routes, not inside one of them. Spring's answers are a filter, an interceptor and an advice class.

## Think of it like this
<!-- bite: 109bc011-f97f-4de3-952e-a70eff039306 -->

Back to Mama Put's stand, but now she has helpers at three depths. An order goes down the line and the answer comes back up it:

1. The first helper, at the door of the whole shop, writes the order in the book and stamps the receipt pad (a filter noting the time on the way in).
2. The second, beside Mama's pot, checks the customer has the staff key before Mama is disturbed (an interceptor's `preHandle`).
3. Mama dishes the food (your handler method).
4. On the way back, the pot-side helper hands the plate over (`postHandle`, then `afterCompletion`), and the door helper writes how long it took (the filter's way out).
5. If anything goes wrong at the pot, a third person — the one who handles complaints — answers the customer in Mama's standard words, whatever went wrong (the advice).

Each helper either passes the order down the line, or stops it and answers the customer straight away ("you haven't paid", "jollof is finished"). Mama only sees orders that got past everybody at her depth.

**Where the picture stops working.** In Express the helpers are one chain you walk down with `next()`. In Spring there are three nested wraps with three different reaches: the filter wraps *everything*, including requests no handler claims; the interceptor wraps only matched handlers, and only on the paths you register; the advice wraps only failures, and only exceptions thrown inside the dispatch. A guard placed in the wrong home runs too widely, too narrowly, or — for a 404 with no route — not at all. The rest of this lesson is placing each job in its home.

## Terms used in middleware
<!-- bite: 836b17b9-023c-4e93-87df-76f2a4ef1fea -->

1. **Filter**: This is also called a **servlet filter**. It is a component the servlet container calls around the dispatch: it receives the request and response, may do work, must call `chain.doFilter(request, response)` for the request to continue inward, and gets the response back on the way out. This subject's filters extend `OncePerRequestFilter`, Spring's base class that guarantees one pass per request instead of one per dispatch.
2. **Interceptor**: This is a component Spring MVC calls around a handler method, implementing `HandlerInterceptor`. It has three moments: `preHandle` before the method (return `false` to stop everything), `postHandle` after a successful method, and `afterCompletion` on the way out always — for the interceptors whose `preHandle` returned `true`.
3. **Controller advice**: This is a class marked `@RestControllerAdvice`, holding `@ExceptionHandler` methods. When a handler throws, Spring finds the handler method whose exception type matches and calls it to build the response. One advice class can shape every failure in the app.
4. **Problem details**: This is a standard shape for error answers, written down in an internet standard called RFC (request for comments, the document series that specifies internet protocols) 9457. It has fields like `type`, `title`, `status` and `detail`, and its own content type, `application/problem+json`. Using a standard means clients and tools already know how to read it. This subject adds one field of its own, `code`, for programs to branch on.
5. **Request attribute**: A named value stuck on the request object (`request.setAttribute(...)`) for later layers of the same request to read. Layers that run at different moments — an interceptor's before and after — pass values this way, because unlike a filter's single method they do not share local variables.

## Writing your first filter: a logger
<!-- bite: 03337e98-dc3e-4aae-8d89-071affd8240f -->

Mama wants to know what people are asking for. A logger needs both sides of the trip — the time on the way in, the status and duration on the way out — so it is a filter, the outermost home, in a new `shared` package under `com.mamaput.mamaput`:

```java
package com.mamaput.mamaput.shared;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
public class LogRequestsFilter extends OncePerRequestFilter {

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        long started = System.nanoTime();
        response.setHeader("X-Mama-Put", "open");
        try {
            chain.doFilter(request, response);
        } finally {
            long elapsedMs = (System.nanoTime() - started) / 1_000_000;
            System.out.println(request.getMethod() + " " + request.getRequestURI()
                    + " -> " + response.getStatus() + " (" + elapsedMs + " ms)");
        }
    }
}
```

No registration code: a `@Component` filter is picked up by Boot and ordered around the dispatch automatically. Make a few requests and watch the server's terminal:

```text
GET /menu -> 200 (2 ms)
GET /menu/99 -> 404 (0 ms)
PATCH /menu/2 -> 405 (0 ms)
```

(The numbers are illustrative — a duration is whatever your machine measures.) Read the shape slowly, because it shows the in-and-out idea from the everyday picture:

1. On the way **in**, the filter stamps a header any response will carry and starts a timer — a local variable, because the same method call frames the whole dispatch.
2. `chain.doFilter(...)` is the one inward step: everything inside MVC, interceptors and handler included, runs inside this call.
3. On the way **out**, the `finally` block runs whether the dispatch answered, was refused, or threw: it can read the final status and print the duration. A `finally` is the promise that the way-out work happens exactly once.

Forget the `chain.doFilter(...)` line and the request never reaches MVC at all — the client waits on a response nobody writes. That is the filter's one catastrophic omission, and it fails loudly enough to spot once.

## Order is behaviour
<!-- bite: e598327f-5b1d-4bc7-a6c0-56ffd8e5ad9d -->

Predict before you run it: `curl -i http://localhost:8080/nope` — a path no route claims. Does the response carry `x-mama-put: open`, and does the logger print a line?

Yes to both, and that is the filter/interceptor lesson in one experiment. The filter wraps the DispatcherServlet itself, so it runs before MVC discovers there is no handler — the 404 that follows is produced *inside* the filter's `chain.doFilter` call, header already stamped, status readable on the way out. An interceptor, by contrast, is only called when a handler method was matched, so the same request would sail past any interceptor untouched. **Reach is the difference between the homes.**

Inside MVC, order still decides behaviour, with its own rules:

1. **Interceptors' `preHandle` runs in registration order** — the order `addInterceptors` calls them. The first to return `false` stops the rest: no later `preHandle`, no handler, and no `afterCompletion` for the interceptor that refused (its own, and any after it). Interceptors whose `preHandle` already returned `true` do get `afterCompletion`, in reverse order, with the exception passed if one was thrown.
2. **`postHandle` runs in reverse order, and only on success.** If the handler throws, `postHandle` is skipped entirely and the advice builds the response instead. Code that must run on the way out either way belongs in `afterCompletion` — or, if it must also cover no-route 404s, in the filter.
3. **Filters wrap interceptors wrap the handler**: the outermost layer is the one that sees the most, including other layers' failures, and Boot orders multiple filters by `@Order` where relative order matters. This subject's one filter needs no number today; Security 1's real work will.

The guard shape — an interceptor that answers early — is the next section's whole subject, because auth and rate limits later use exactly it. One scope note before it: a filter can be limited too (by URL (uniform resource locator) patterns on its registration), and an interceptor by the path patterns you register — the homes are defaults of reach, tuned by config.

## Seeing the chain
<!-- bite: 2f58561d-47dc-4ad5-a888-df7a08dfb491 -->

Here is the whole trip for one request, `PATCH /menu/2`, once this lesson is done. Each wrapper either passes (the handler runs) or answers (the handler never runs). The logger acts twice: on the way in, and again on the way out.

![One PATCH /menu/2 through Spring MVC: the LogRequestsFilter is outermost and logs on the way out either way; inside it, the kitchen-only interceptor guards the write routes (401 stops the controller, accepted requests run postHandle and afterCompletion on the way out).](../../../images/sb1-middleware-chain.svg)

## Removing the repetition: one exception for a missing dish
<!-- bite: dbeb53e0-cb6c-4dc2-b475-fa8120bb8afc -->

Routing's `findDish` already does the find-or-throw. What it throws today is Spring's generic `ResponseStatusException`, whose default rendering is Boot's error JSON. Make the failure say what it is, with one small exception class in the root package, beside `MenuController`:

```java
package com.mamaput.mamaput;

public class DishNotFoundException extends RuntimeException {

    public DishNotFoundException(long dishId) {
        super("Dish not found");
    }
}
```

And the one changed line in `findDish`:

```java
    private Dish findDish(long dishId) {
        return dishes.stream()
                .filter(dish -> dish.id() == dishId)
                .findFirst()
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }
```

Read the trade as Spring reads it: `findDish` now throws a type that carries business meaning ("the dish is not there") and nothing in HTTP (hypertext transfer protocol) terms — no status code in it. Turning that meaning into a 404 problem body is the advice's job, in one place, below. The controller's methods shrink to "find it, then do the thing", and every future caller of the lookup — Structuring's service included — throws the same exception and inherits the same answer.

## Middleware you guard with: `KitchenOnlyInterceptor`
<!-- bite: a1d297b2-bf82-49ab-b89b-a6845683bd96 -->

Not everything should run for every request, and the staff check belongs on the write routes only, as an interceptor — inside MVC, where the handler is already matched. Its refusal is problem details from the start, written with the app's `ObjectMapper` (Jackson's entry point, which Boot registers as a bean):

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class KitchenOnlyInterceptor implements HandlerInterceptor {

    private final ObjectMapper objectMapper;

    public KitchenOnlyInterceptor(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) throws Exception {
        if ("GET".equals(request.getMethod()) || "HEAD".equals(request.getMethod())) {
            return true;
        }
        if ("jollof123".equals(request.getHeader("X-Staff-Key"))) {
            return true;
        }
        Problem body = new Problem(
                "https://mamaput.ng/problems/kitchen-only",
                "Kitchen staff only",
                HttpStatus.UNAUTHORIZED.value(),
                "Only kitchen staff can change the menu.",
                "kitchen-only");
        response.setStatus(HttpStatus.UNAUTHORIZED.value());
        response.setContentType("application/problem+json");
        objectMapper.writeValue(response.getWriter(), body);
        return false;
    }
}
```

Three reading notes. First, `preHandle` returning `false` is the short-circuit: Spring does not call the handler, does not call later interceptors' `preHandle`, and does not call this interceptor's `afterCompletion`. What the interceptor wrote to the response *is* the answer, which is why it must write a complete problem body itself — the advice never sees a refusal, because no exception was thrown. Second, the method check belongs *inside* the interceptor, because the interceptor is registered for the resources' paths as a whole: reads pass, writes are checked. Third, `"jollof123".equals(...)` rather than `header.equals(...)` — the constant-first comparison makes a missing header a refused request instead of a `NullPointerException`.

Register it where paths are decided, in a configuration class whose only job today is this list:

```java
package com.mamaput.mamaput.shared;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    private final KitchenOnlyInterceptor kitchenOnlyInterceptor;

    public WebConfig(KitchenOnlyInterceptor kitchenOnlyInterceptor) {
        this.kitchenOnlyInterceptor = kitchenOnlyInterceptor;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(kitchenOnlyInterceptor)
                .addPathPatterns("/menu/**", "/orders/**");
    }
}
```

The patterns are PathPattern syntax (Boot 3.x's parser): `/menu/**` covers `/menu` and everything under it, which is why no bare-path twin is needed. (A secret header is not real security. It's a stand-in until we do proper logins in [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|Authentication 1]].)

## The app's own 404 and 500: one advice class
<!-- bite: 5b7bda45-e67a-4bc7-94a4-5f6a8bb22541 -->

Two more pieces go in `shared/`, and together they are the app's failure dialect. First the shape itself, a record:

```java
package com.mamaput.mamaput.shared;

public record Problem(String type, String title, int status, String detail, String code) {
}
```

Then the advice that builds it. `DishNotFoundException` becomes the dish 404; `NoResourceFoundException` — the exception Boot 3.2 and later raise when *no route* matches — becomes the other 404, so both kinds of not-found from Routing wear one shape; any other `ResponseStatusException` (the orders Practice throws one) becomes a problem by its status; and a catch-all turns the unexpected into a logged 500 with one fixed sentence for the client:

```java
package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.DishNotFoundException;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

@RestControllerAdvice
public class ApiErrors {

    @ExceptionHandler(DishNotFoundException.class)
    public ResponseEntity<Problem> dishNotFound(DishNotFoundException ex) {
        return problem(404, "dish-not-found", "Dish not found", ex.getMessage());
    }

    @ExceptionHandler(NoResourceFoundException.class)
    public ResponseEntity<Problem> noRoute(NoResourceFoundException ex) {
        return problem(404, "not-found", "Not found",
                "No route matches " + ex.getResourcePath());
    }

    @ExceptionHandler(ResponseStatusException.class)
    public ResponseEntity<Problem> fromStatus(ResponseStatusException ex) {
        int status = ex.getStatusCode().value();
        String title = ex.getReason() != null ? ex.getReason() : "Request failed";
        return problem(status, "error-" + status, title, title);
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Problem> unexpected(Exception ex) {
        System.err.println("Unhandled error: " + ex);
        return problem(500, "internal-error", "Something went wrong", "Something went wrong");
    }

    private ResponseEntity<Problem> problem(int status, String code, String title, String detail) {
        Problem body = new Problem(
                "https://mamaput.ng/problems/" + code, title, status, detail, code);
        return ResponseEntity.status(status)
                .contentType(MediaType.APPLICATION_PROBLEM_JSON)
                .body(body);
    }
}
```

Try the four shapes with `curl`:

```bash
curl -i -X PATCH http://localhost:8080/menu/2 -H "Content-Type: application/json" -d '{"priceNaira":1400}'
# HTTP/1.1 401 ...
# {"type":"https://mamaput.ng/problems/kitchen-only","title":"Kitchen staff only","status":401,...,"code":"kitchen-only"}

curl -i http://localhost:8080/menu/99
# 404, problem+json, code dish-not-found

curl -i http://localhost:8080/nope
# 404, problem+json, code not-found, detail "No route matches nope"
```

Read the two 404s slowly: our exception's message became the dish problem's detail, while the no-route problem names the path that matched nothing. Both are 404 `application/problem+json` now, which is the dialect [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]] formalises — request IDs in every problem, one `code` vocabulary, the envelope on successes. What the advice does *not* catch yet, honestly: binding failures from Routing (malformed JSON, the `?available=maybe` conversion) still answer Boot's default shape below this layer, because those exceptions are thrown before a handler method is ever entered and this class only handles its three named types today. Errors 1 gives them doors of their own. And the catch-all's `System.err` line is a placeholder for real logging — Observability 1 replaces the whole logging story properly.

## The Java in this lesson
<!-- bite: 3d0ccf50-918c-443c-bb99-0d66a217411e -->

1. **`extends OncePerRequestFilter` with `doFilterInternal`**: Spring's template-method base class. It implements the container's `Filter` interface once — including the skip-on-error-dispatch bookkeeping — and calls your `doFilterInternal` for the one real pass. You write the body; the framework owns the lifecycle.
2. **`try { chain.doFilter(...); } finally { ... }`**: The `finally` block is the way-out guarantee: it runs on the answer path, on the refusal path and on the throwing path alike, which is why the logger's status read is safe there and would be skipped by a plain statement after the call.
3. **`request.setAttribute`**: Interceptors that must pass a value from `preHandle` to `afterCompletion` stash it as a request attribute, because those are separate method calls with nothing shared but the request object. The filter above needs no attribute: its local `started` variable frames the whole call.
4. **`"jollof123".equals(request.getHeader(...))`**: Constant-first equality. A missing header arrives as `null`, and `null.equals` would throw; `"jollof123".equals(null)` is simply `false`. The guard's most common input is absence.
5. **`@ExceptionHandler(DishNotFoundException.class)`**: The annotation names the exception type the method below handles. Spring picks the most specific matching handler method, which is why the dish-specific handler wins over the `Exception` catch-all for this failure.
6. **`MediaType.APPLICATION_PROBLEM_JSON`**: A ready-made media type constant for the problem-details content type, so `application/problem+json` is named once by the framework rather than typed as a string that can drift.

## Common pitfalls
<!-- bite: 7abe7ddc-b2a3-49bf-9e17-482abf5a5d1e -->

1. **Forgetting `chain.doFilter(...)` in a filter.** The request never enters MVC and the client hangs. Every other filter bug is subtler than this one; check it first.
2. **Putting app-wide work in an interceptor.** Interceptors only run when a handler matched. A logger or stamper that must also cover no-route 404s belongs in the filter — the `/nope` curl in "Order is behaviour" is the test.
3. **Expecting `postHandle` to run after a failure.** It does not: a throwing handler skips it, the advice answers instead, and only `afterCompletion` (for interceptors whose `preHandle` passed) sees the way out, exception in hand.
4. **Letting an interceptor refuse without writing a body.** `preHandle` returning `false` with nothing written sends whatever status and empty body the response happens to hold. The refusal must be a complete answer — here, a problem body — because the advice never sees it.
5. **Path patterns that miss the bare path.** In the older Ant-style matching, `/menu/**` missed `/menu` itself and needed a twin pattern. Boot 3.x's PathPattern parser covers both with the one pattern; if a move between Boot lines ever changes which paths get guarded, this is the first place behaviour silently shifts.
6. **A catch-all handler that hides real errors from yourself.** The 500 problem answers the client politely, but the printed/logged exception line is yours to keep and read. A silent catch-all turns every bug into a mystery 500.
7. **Registered paths vs checked methods drifting apart.** The interceptor covers `/menu/**` and checks methods itself. Add a public write route under `/menu` later and it is guarded without anyone deciding — registration breadth is a policy, review it like one.

## Check your understanding
<!-- bite: 191c774f-f6fc-4a1a-b216-797acb40927f -->

Try each one before you open the answer.

1. <!-- q: mcq id="31315163" -->
   `GET /nope` matches no route. Which pieces of this lesson still run for it?

   - [x] The logging filter, outermost: the request passes through it, gets stamped and logged, and the resulting 404 still carries the header
   - [ ] The kitchen interceptor's `preHandle`, because it is registered for every path
   - [ ] The handler method Spring picks by specificity anyway
   - [ ] Nothing; a 404 is produced before any middleware

   <details><summary>Answer</summary>

   The filter wraps the DispatcherServlet, so it frames even the dispatch that finds no handler. Interceptors require a matched handler, so `/nope` never reaches one. That reach difference is exactly how you choose the home for app-wide work: if a 404 path must carry it, it belongs in a filter.

   </details>

2. <!-- q: mcq id="d72a81e7" -->
   `KitchenOnlyInterceptor.preHandle` answers 401 and returns `false`. What happens next in the dispatch?

   - [x] The handler never runs, later interceptors' `preHandle` never runs, and this interceptor's `afterCompletion` is not called
   - [ ] The handler runs anyway and appends its result to the 401 body
   - [ ] Spring throws, and the advice replaces the interceptor's answer with a 500
   - [ ] The filter re-dispatches the request to the handler

   <details><summary>Answer</summary>

   Returning `false` ends the interceptor phase: the refusal the interceptor wrote is the response. `afterCompletion` is only owed to interceptors whose `preHandle` returned `true`, in reverse order, on the way out.

   </details>

3. <!-- q: open id="831e4bc5" -->
   The handler throws `DishNotFoundException`. Which interceptor moments run, and who builds the response?

   <details><summary>Answer</summary>

   `preHandle` already ran and passed (for GETs, trivially). `postHandle` is skipped — it runs only after a successful handler. `afterCompletion` runs for the interceptors that passed `preHandle`, with the exception handed to it. The response itself is built by `ApiErrors.dishNotFound`, the `@ExceptionHandler` matching that exception type, as a 404 problem.

   </details>

4. <!-- q: mcq id="666fe608" -->
   `curl -X DELETE /menu/1` arrives with no `X-Staff-Key` header. What does the client get, and what still logs?

   - [x] A 401 problem body with `code: kitchen-only`, the handler never runs, and the filter still logs the line with status 401
   - [ ] A 401 with an empty body, and nothing logs, because the request was refused early
   - [ ] The dish deleted, with a warning header instead of a refusal
   - [ ] A 403, because the guard is an interceptor rather than a filter

   <details><summary>Answer</summary>

   DELETE is a write method, the header is absent, so `preHandle` writes the 401 problem and returns `false`. The filter is outside all of it: its `finally` logs the final status either way, refused or served.

   </details>

5. <!-- q: gap id="d2c9f3c7" answers="afterCompletion" -->
   An interceptor that passed `preHandle` always gets ___ on the way out, receiving the exception if the handler threw one.

   <details><summary>Answer</summary>

   `afterCompletion`. It is the guaranteed way-out moment — which is why cleanup and logging that must run on failure live there, not in `postHandle`, which success alone triggers.

   </details>

6. <!-- q: mcq id="01074774" -->
   Why must the kitchen interceptor write its own problem body instead of throwing an exception for the advice to shape?

   - [x] Because its refusal is a normal stop, not a failure: returning `false` ends the dispatch with whatever the interceptor wrote, and no exception exists for the advice to catch
   - [ ] Because interceptors are forbidden from throwing exceptions
   - [ ] Because the advice only runs inside filters
   - [ ] Because a thrown exception would be changed into a 500 by the catch-all

   <details><summary>Answer</summary>

   A refusal is the interceptor doing its job, so it owns the answer complete: status, content type and body, written before returning `false`. Throwing would hand an expected outcome to machinery built for unexpected ones — and in MVC an exception thrown from `preHandle` does get handled, but as an error path, which misreports a guard decision as a fault.

   </details>

7. <!-- q: open id="5820dbfb" -->
   Why is the logger a filter and not an interceptor pair, given that an interceptor also has before/after moments?

   <details><summary>Answer</summary>

   Reach and certainty. A filter frames the whole dispatch: it sees requests no handler claims (the `/nope` 404's header and log line), and its `try/finally` guarantees the way-out logging on the refused and throwing paths alike, with the final status known. An interceptor logger would miss every unmatched path and would need a stashed request attribute to pass its start time from `preHandle` to `afterCompletion`. The filter's single-method frame is the simpler tool for this job.

   </details>

8. <!-- q: exact id="75fc77fc" answer="401" -->
   A write request to `/menu` without the staff key is refused by the interceptor. What status code does the problem body carry?

   <details><summary>Answer</summary>

   `401`: the request lacks valid credentials for this action — here, the staff key. `403` would mean "identified, but not allowed", a distinction Authentication and Authorization draw properly later; the guard's missing-key refusal is 401 in this subject's dialect.

   </details>

9. <!-- q: mcq id="11d664c2" -->
   Two interceptors are registered, A then B. Both pass `preHandle`, and the handler succeeds. In what order do their way-out moments run?

   - [x] B's `postHandle` and `afterCompletion` before A's: way-out moments unwind in reverse registration order
   - [ ] A's before B's, the same order as `preHandle`
   - [ ] Both at once; interceptors run in parallel
   - [ ] Whichever was written first in the source file

   <details><summary>Answer</summary>

   Registration order goes in, reverse comes out — the wraps nest, so the last one on is the first one off. `preHandle` runs A then B; `postHandle` and `afterCompletion` run B then A.

   </details>

10. <!-- q: mcq id="94523a87" -->
    A malformed-JSON `POST /menu` today does not get this lesson's problem shape. Why not, and who owns it later?

    - [x] Binding fails before any handler method is entered, and `ApiErrors` handles named exception types only — Errors 1 gives binding failures their own door
    - [ ] Because malformed JSON is answered by the filter, which prints its own shape
    - [ ] Because the advice class is limited to two handlers by Spring
    - [ ] Because JSON binding errors are 500s, which the catch-all intentionally swallows

    <details><summary>Answer</summary>

    Jackson binding happens while Spring prepares the handler's arguments, before the method — and before the exception types this advice lists. The catch-all `Exception` handler is deliberately not widened to claim it here: Errors 1 builds the binding door (400, problem shape) as its own named piece, rather than by accident.

    </details>

## Practice
<!-- bite: 716c57f2-e7eb-4a61-8610-22057896003e -->

1. Confirm the three homes with your own curls: a good path and a typo'd path both carry `x-mama-put: open` (the filter's reach); `PATCH /menu/2` with the staff header changes the price, without it answers the 401 problem (the interceptor's reach); `GET /menu/99` and `GET /nope` both answer problem+json 404s with different `code` values (the advice's reach).
2. Give the 405 its problem shape: add a handler method to `ApiErrors` for Spring's method-not-supported exception, following the `@ExceptionHandler` pattern above, returning a 405 problem with code `method-not-allowed`. Then `curl -i -X POST http://localhost:8080/menu/2` should show it. (What the exception type is called is yours to find from the status's behaviour — the lesson's named handlers are the pattern.)

**Done when** all three curls in step 1 show their layer's behaviour, `DELETE /menu/1` without the header gets the 401 problem and with `-H "X-Staff-Key: jollof123"` gets 204, and the POST above gets your 405 problem.

## Your project so far
<!-- bite: 96009d86-b814-493a-904f-d878499aa4d9 -->

```text
mama-put/
├── pom.xml
├── mvnw
├── src/
│   ├── main/
│   │   ├── java/com/mamaput/mamaput/
│   │   │   ├── MamaPutApplication.java   ← @SpringBootApplication; main runs Boot
│   │   │   ├── MenuController.java       ← @RestController @RequestMapping("/menu"):
│   │   │   │                               findDish now throws DishNotFoundException
│   │   │   ├── DishNotFoundException.java ← the local exception the advice shapes
│   │   │   ├── Dish.java                 ← the record every menu route speaks
│   │   │   └── shared/
│   │   │       ├── Problem.java              ← the record: type, title, status, detail, code
│   │   │       ├── ApiErrors.java            ← @RestControllerAdvice: both 404s, status errors, 500
│   │   │       ├── LogRequestsFilter.java    ← @Component filter: stamp + log, outermost
│   │   │       ├── KitchenOnlyInterceptor.java ← the write-route guard, 401 problem
│   │   │       └── WebConfig.java            ← registers the interceptor for /menu/**, /orders/**
│   │   └── resources/
│   │       └── application.properties    ← spring.application.name=mama-put, servlet stack
│   └── test/java/com/mamaput/mamaput/
│       └── MamaPutApplicationTests.java  ← the generated context test
└── target/            ← build output from ./mvnw runs (never commit)
```

## Before moving on
<!-- bite: 1b85313e-f6c9-47e4-96e6-433a624788c3 -->

You now see a Boot app the way Boot sees it: a filter in front of everything, interceptors around matched handlers, the handler in the middle, way-out moments unwinding in reverse, and an advice class shaping both 404s and the 500 into one problem dialect. Order decides behaviour — but in Spring there are three orders to keep apart: among filters, among interceptors in each direction, and from the naming of the exception type to the handler that answers it.

But our flat package is getting crowded. The dishes list, two controllers, an exception, a filter, an interceptor, a config class and an advice class, all in one package with the shared pieces sitting beside the feature code. Mama's business is growing, and the code needs rooms.

**Next:** [[backend/frameworks/spring-boot/02-the-core-backend/006-structuring-a-spring-boot-app|Structuring a Spring Boot App]]. One package per feature — controller, service and repository — so each rule, each route and each piece of data has a home you can find, and the kitchen staff can reach only their own pot.

## Related
<!-- bite: 89d91200-2b2d-457e-b143-7d82901baa56 -->

- [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle]] — the same pipeline, in every framework
- [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|Previous: Routing]]

## About this lesson
<!-- bite: f404b5f9-3d8e-4e84-8697-47be427e9164 -->

- **Not run yet:** written from [[backend/frameworks/express/02-the-core-backend/004-middleware|Middleware]] in Spring idiom (a servlet filter, handler interceptors and a `@ControllerAdvice`, where Express has one `next()` chain), against the flat-package state Routing created, and not run as a whole. Compiled while writing against hand-written Spring stubs with the local Java 21: the filter, interceptor, config and the advice as printed all type-check, as does every class in the lessons through Structuring a Spring Boot App. Claims on the live-check list: the filter's reach over unmatched paths (header stamped and logged on the `/nope` 404), `NoResourceFoundException` as the no-route type on the pinned Boot line and `MediaType.APPLICATION_PROBLEM_JSON` as named, the interceptor chain moments (refusal, postHandle skip, afterCompletion), and the PathPattern coverage of `/menu/**` for the bare path. The log durations printed are illustrative.
- **Level:** Beginner → Intermediate. Lesson 05 of [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers servlet filters (`OncePerRequestFilter`, the chain, `try/finally` logging and stamping), handler interceptors (`preHandle`/`postHandle`/`afterCompletion`, registration in `WebMvcConfigurer`), and `@ControllerAdvice` problem-details errors including both 404 kinds.
