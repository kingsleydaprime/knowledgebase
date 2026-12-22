---
id: 8246cee5-eeea-47c6-92bf-3fcbb386b50f
---

# Authentication 3: The Current User and the Routes

**The current user is the logged-in customer or staff member, verified once per request by a filter and handed to handler methods as a typed `AuthUser` parameter.**

## Before you start
<!-- bite: 80a1ce6d-9bb1-4346-8881-753e6da87bfe -->

You should have `AccessTokens`, `AuthService` and the auth repositories from [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2]], with `JWT_SECRET` set.

After this lesson you will be able to:

1. Put the logged-in user on every request as a typed `AuthUser` handler parameter, with the honest answers for absent, malformed and expired tokens.
2. Require a login on the routes that need one, with an annotation the gate interceptor reads — and prove with a startup route audit that no expected route forgot it.
3. Wire the auth routes in, extend the docs pin from 30 to 35 honestly, and attack your own login to check it holds.

## What the current user is
<!-- bite: 698a8ca6-c3b7-4eb2-8084-3694aba8f889 -->

The auth service can sign people up and log them in. So how does every route find out who's calling — and how do you *prove* that no route forgot to ask? So every handler after it can read who's calling with no extra work.

This is part 3 of 3. We write that filter, the gate interceptor and the argument resolver, add the auth routes, and then try every attack from parts 1 and 2 with `curl`. The mechanism is decided aloud in Step 1, because Spring offers a famous alternative (`SecurityContextHolder`) this subject is deliberately not taking.

## Where we stopped
<!-- bite: b0a4d9a8-d0fc-42bf-b173-a2e570035683 -->

Part 2 built the auth service: sign-up, login, refresh with rotation, logout. Nothing reads the `Authorization` header yet, and no route calls the service.

## Step 1: the current user, decided out loud
<!-- bite: 0dd49373-03c6-4227-8745-4d93fad70a6b -->

Spring's textbook answer puts the authenticated identity in `SecurityContextHolder`, a thread-local the security filter chain fills, read back anywhere via `SecurityContextHolder.getContext().getAuthentication()` or injected into a handler as `@AuthenticationPrincipal`. It works, and in a starter-security application it is the right tool. This subject rejects it for authentication, for the reason part 1 already stated: identity in a thread-local is invisible in every signature. A service method cannot declare "I need to know who's asking" — it reaches sideways into framework state, and a background job or test calling it outside a request finds a different (empty) world. Authorization 2's whole design — services that *demand* the actor as an argument — needs identity to travel as data.

So the subject's mechanism, mirroring Flask's `g.current_user` in Java spelling:

1. **A servlet filter** (`AuthenticateFilter`, the outermost home from [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]]) verifies the bearer token when one is sent and attaches the resulting `AuthUser` as a **request attribute** — the same mechanism [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2]] already uses for `requestId`.
2. **A handler argument resolver** turns that attribute into a typed `AuthUser` method parameter. The handler's signature *is* the declaration, visible to the compiler and to grep.
3. **A gate interceptor** reads a marker annotation on the handler method and refuses (by throwing into the advice, Step 2) when the attribute is absent.

Two consequences to hold before the code. First, **the role is re-read from the database on every authenticated request**: the filter verifies the token (which proves the id), then loads the user row and takes the role from *there*. A demoted cook's existing token still verifies, but resolves to `customer` on the very next request. That is Flask's trade, pinned against Express's claim-trusting token (whose role snapshot lasts until expiry, mitigated there by refresh revocation). Ours costs one `SELECT` per request that carries a token and buys instant role changes; Authorization 2 revisits the trade when role changes arrive.

Second, **the filter never throws**. A servlet filter sits *outside* the DispatcherServlet, so an exception thrown there never reaches `ApiErrors` — the advice only handles dispatch failures. A filter that threw would hand the client the container's error page, not a problem. So the filter's job is verify-and-stash: absent header means "anonymous, carry on"; malformed header or bad token means "stash the failure code as a request attribute". The gate interceptor, running *inside* MVC where the advice can see its exceptions (the `ChooseVersionInterceptor` precedent from Versioning 2), turns the stash into the actual 401. One refinement falls out: because the filter throws nothing, its order against `LogRequestsFilter` is not load-bearing — the logger's `finally` logs 401s correctly whichever filter wraps the other.

The filter, in the new `auth/` package:

```java
package com.mamaput.mamaput.auth;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Optional;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
public class AuthenticateFilter extends OncePerRequestFilter {

    public static final String CURRENT_USER = "currentUser";
    public static final String AUTH_FAILURE = "authFailure";

    private final AccessTokens accessTokens;
    private final UsersRepository users;

    public AuthenticateFilter(AccessTokens accessTokens, UsersRepository users) {
        this.accessTokens = accessTokens;
        this.users = users;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String header = request.getHeader("Authorization");
        if (header != null) {
            authenticate(request, header);
        }
        chain.doFilter(request, response);
    }

    private void authenticate(HttpServletRequest request, String header) {
        if (!header.startsWith("Bearer ") || header.length() == "Bearer ".length()) {
            request.setAttribute(AUTH_FAILURE, "bad-authorization-header");
            return;
        }
        try {
            AuthUser claims = accessTokens.verify(header.substring("Bearer ".length()));
            Optional<User> row = users.findById(claims.id());
            if (row.isEmpty()) {
                request.setAttribute(AUTH_FAILURE, "invalid-token");
                return;
            }
            // The role comes from the freshly read row, not from the token's claim.
            request.setAttribute(CURRENT_USER, new AuthUser(row.get().id(), row.get().role()));
        } catch (InvalidTokenException ex) {
            request.setAttribute(AUTH_FAILURE, "invalid-token");
        }
    }
}
```

## Step 2: the gate, the resolver, and the annotation
<!-- bite: 50317060-34ea-4401-940a-e478d648cd68 -->

The marker annotation — one line of policy on the handler method, readable by the interceptor and greppable by the audit:

```java
package com.mamaput.mamaput.auth;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface RequiresLogin {
}
```

The gate interceptor. Note the throw, and why it is allowed here when `KitchenOnlyInterceptor` writes its own body: that guard's refusal is a normal stop with no exception in flight, so it owns a complete answer (Middleware's lesson). The gate's refusals are *expected business outcomes with kinds* — `UNAUTHORIZED` was declared in Errors 1 for exactly this — and throwing lets the one advice door answer them (including the `WWW-Authenticate` header below), the same mechanism `ChooseVersionInterceptor` already uses for `400 unsupported-version`:

```java
package com.mamaput.mamaput.auth;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class GateInterceptor implements HandlerInterceptor {

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) {
        if (!(handler instanceof HandlerMethod method)) {
            return true;
        }
        Object failure = request.getAttribute(AuthenticateFilter.AUTH_FAILURE);
        if (failure != null) {
            throw failure.equals("bad-authorization-header")
                    ? new BadAuthorizationHeaderException()
                    : new InvalidTokenException();
        }
        if (method.getMethodAnnotation(RequiresLogin.class) != null
                && request.getAttribute(AuthenticateFilter.CURRENT_USER) == null) {
            throw new LoginRequiredException();
        }
        return true;
    }
}
```

with their refusals as two more small `ApiException` subclasses in `auth/`, kind `UNAUTHENTICATED` both:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LoginRequiredException extends ApiException {

    public LoginRequiredException() {
        super(ErrorKind.UNAUTHENTICATED, "login-required", "Please log in first.");
    }
}
```

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadAuthorizationHeaderException extends ApiException {

    public BadAuthorizationHeaderException() {
        super(ErrorKind.UNAUTHENTICATED, "bad-authorization-header",
                "Send the header as: Authorization: Bearer <token>");
    }
}
```

And the 401s should carry the header HTTP expects. In `ApiErrors`' kind door, when the kind is `unauthenticated`, set it — every 401 this API sends gets the hint, from whatever door refused:

```java
    @ExceptionHandler(ApiException.class)
    public ResponseEntity<Problem> apiError(ApiException ex) {
        ResponseEntity<Problem> answer =
                problem(ex.kind().status(), ex.code(), titleFor(ex.code()), ex.getMessage());
        if (ex.kind() == ErrorKind.UNAUTHENTICATED) {
            return ResponseEntity.status(answer.getStatusCode())
                    .headers(headers -> headers.set("WWW-Authenticate", "Bearer realm=\"mama-put\""))
                    .contentType(MediaType.APPLICATION_PROBLEM_JSON)
                    .body(answer.getBody());
        }
        return answer;
    }
```

(The `problem(...)` helper from Errors and Structured Responses 2 already builds the status, content type and body; this edit only adds the header on the unauthenticated branch.)

The resolver, so handlers declare `AuthUser currentUser` and get the attribute typed — including `Optional<AuthUser>` for the rare handler that peeks at an optional login:

```java
package com.mamaput.mamaput.auth;

import jakarta.servlet.http.HttpServletRequest;
import java.util.Optional;
import org.springframework.core.MethodParameter;
import org.springframework.web.bind.support.WebDataBinderFactory;
import org.springframework.web.context.request.NativeWebRequest;
import org.springframework.web.method.support.HandlerMethodArgumentResolver;
import org.springframework.web.method.support.ModelAndViewContainer;

public class CurrentUserArgumentResolver implements HandlerMethodArgumentResolver {

    @Override
    public boolean supportsParameter(MethodParameter parameter) {
        return AuthUser.class.isAssignableFrom(parameter.getParameterType())
                || parameter.getParameterType() == Optional.class;
    }

    @Override
    public Object resolveArgument(MethodParameter parameter, ModelAndViewContainer mav,
                                  NativeWebRequest webRequest, WebDataBinderFactory binder) {
        Object user = webRequest.getNativeRequest(HttpServletRequest.class)
                .getAttribute(AuthenticateFilter.CURRENT_USER);
        return parameter.getParameterType() == Optional.class
                ? Optional.ofNullable(user) : user;
    }
}
```

Registration, in `WebConfig` beside the existing interceptors — the gate covers *every* path, because the annotation, not the path list, decides (a path list is a second copy of the policy that can drift; the annotation sits on the handler it protects):

```java
    private final GateInterceptor gateInterceptor;

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(kitchenOnlyInterceptor)
                .addPathPatterns("/menu", "/menu/**", "/v1/menu", "/v1/menu/**",
                        "/v2/menu", "/v2/menu/**", "/orders", "/orders/**");
        registry.addInterceptor(gateInterceptor)
                .addPathPatterns("/**");
        // ...deprecation and choose-version registrations unchanged...
    }

    @Override
    public void addArgumentResolvers(List<HandlerMethodArgumentResolver> resolvers) {
        resolvers.add(new CurrentUserArgumentResolver());
    }
}
```

One transitional edit, named so nobody mistakes it for permanent: `POST /orders` becomes login-gated in this lesson, but `KitchenOnlyInterceptor` (still registered for `/orders/**`, still refusing writes without the staff key) would refuse a customer's order placement before the gate ever runs. Its `preHandle` gains two lines for exactly this route, deleted with the whole guard in Authorization 1:

```java
        // Transitional (Authentication 3): order placement is owned by the login gate now.
        if ("POST".equals(request.getMethod()) && "/orders".equals(request.getRequestURI())) {
            return true;
        }
```

Menu writes stay staff-key guarded until Authorization 1 replaces the guard with the permission annotation; order *reads* stay as Listing 2 left them (open) until Authorization 2 scopes them. Both are named holes with named closing lessons, not oversights.

## Seeing the current user
<!-- bite: 28458c2a-d0e0-40fb-a4c6-6d74d071d95e -->

The path one request takes through the filter, the gate and the resolver.

![Finding the current user: the authenticate filter verifies a Bearer token when one is sent and attaches the AuthUser with role re-read from the database (a bad token is stashed as a failure attribute, never thrown), the gate interceptor reads the RequiresLogin annotation and throws into the advice for 401 login-required or invalid-token, the resolver supplies the typed AuthUser parameter, and the audit test enumerates the startup handler inventory.](../../../images/sb5-current-user.svg)

## Step 3: the routes, and wiring
<!-- bite: 5c04a974-c507-44dd-985c-94ce184f709d -->

`auth/AuthController.java` — mounted **once, unversioned** at `/auth`, like orders (the auth shapes do not change between menu versions):

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.Envelope;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/auth")
public class AuthController {

    private final AuthService authService;
    private final UsersRepository users;

    public AuthController(AuthService authService, UsersRepository users) {
        this.authService = authService;
        this.users = users;
    }

    @PostMapping("/signup")
    public ResponseEntity<Envelope<TokenPair>> signup(@Valid @RequestBody SignupRequest input) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(new Envelope<>(authService.signup(input), null));
    }

    @PostMapping("/login")
    public ResponseEntity<Envelope<TokenPair>> login(@Valid @RequestBody LoginRequest input) {
        return ResponseEntity.ok(new Envelope<>(authService.login(input), null));
    }

    @PostMapping("/refresh")
    public ResponseEntity<Envelope<TokenPair>> refresh(@Valid @RequestBody RefreshRequest input) {
        return ResponseEntity.ok(new Envelope<>(authService.refresh(input.refreshToken()), null));
    }

    @PostMapping("/logout")
    public ResponseEntity<Void> logout(@Valid @RequestBody RefreshRequest input) {
        authService.logout(input.refreshToken());
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/me")
    @RequiresLogin
    public Envelope<MeView> me(AuthUser currentUser) {
        User user = users.findById(currentUser.id())
                .orElseThrow(InvalidTokenException::new);
        return new Envelope<>(new MeView(user.id(), user.email(), user.name(), user.role().wire()), null);
    }
}
```

with `MeView` a four-field record in the same package. `/me` never sends `passwordHash`. The users repository returns it (login needs it), but nothing that faces the outside world ever includes it — `MeView`'s components are the whole allowed list, the presenter discipline from Versioning 1.

And orders now belong to whoever places them. `Order` gains its nullable owner (last component, so existing constructors' field order reads naturally in JSON):

```java
public record Order(long id, long dishId, int quantity, int totalNaira, String status,
                    OffsetDateTime createdAt, Long customerId) {
}
```

`OrdersService.place` gains the actor first — the shape Authorization 2 generalises to every method — and the repository's taking statement gains the column (`placeTakingPortions(dishId, quantity, customerId)`, its `INSERT` binding `customer_id`; the in-memory twin stamps the same value, `null` only for rows seeded before users existed):

```java
    @PostMapping
    @RequiresLogin
    public ResponseEntity<Envelope<Order>> placeOrder(AuthUser currentUser,
                                                      @Valid @RequestBody PlaceOrder input) {
        Order order = ordersService.place(currentUser, input);
        return ResponseEntity.status(201)
                .header("Location", "/orders/" + order.id())
                .body(new Envelope<>(order, null));
    }
```

## Step 4: the audit — the startup inventory as tripwire
<!-- bite: ec34fac8-f3f9-46d2-9d03-aa78151d9b39 -->

Here is the honesty this lesson owes you. In Boot there is one genuine compile-time gift — the typed `AuthUser` parameter — and one genuine gap: nothing stops a developer writing a protected handler *without* `@RequiresLogin`. The handler compiles, the gate passes everyone, and the route serves anonymously forever. Spring has no `url_map` to walk, but it has the equivalent data: the `RequestMappingHandlerMapping` bean holds every handler method with its patterns and methods, built at startup. The audit enumerates that inventory and asserts the classification exactly — every expected gated handler carries its annotation, and every handler is classified (gated or explicitly public), so a new route cannot slip in unclassified:

```java
package com.mamaput.mamaput;   // src/test/java/...

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.HashSet;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.mvc.method.RequestMappingInfo;
import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerMapping;

@SpringBootTest
class RouteAuditTest {

    @Autowired
    RequestMappingHandlerMapping mappings;

    // "METHOD pattern" keys. Gated at this stage: the two @RequiresLogin handlers.
    private static final Set<String> EXPECTED_LOGIN = Set.of(
            "GET /auth/me",
            "POST /orders");

    @Test
    void everyHandlerIsClassified() {
        Set<String> login = new HashSet<>();
        Set<String> seen = new HashSet<>();
        mappings.getHandlerMethods().forEach((info, handler) -> {
            for (String pattern : info.getPathPatternsCondition().getPatterns()) {
                for (var method : info.getMethodsCondition().getMethods()) {
                    String key = method.name() + " " + pattern.getPatternString();
                    seen.add(key);
                    if (handler.getMethodAnnotation(RequiresLogin.class) != null) {
                        login.add(key);
                    }
                }
            }
        });

        assertEquals(EXPECTED_LOGIN, login);
        assertEquals(35, seen.size());   // 30 (API Docs 2) + 5 auth operations, machinery excluded
    }
}
```

How this works, and where it is fragile — both stated, because you are the one maintaining it:

1. **The inventory is the startup route table itself**, not a copy of it: `getHandlerMethods()` returns the mappings Boot built from the scanned controllers. A handler that exists is enumerated whether or not anyone remembered to classify it — and `seen` must equal the pinned 35, so an unclassified new route fails the count even before the gated-set assertion.
2. **Fragile, honestly, in two named places.** (a) The audit proves the *annotation* is present; it cannot prove the gate interceptor's registration still covers the path (`addPathPatterns("/**")` is this subject's structural answer — if a future edit narrows it, this test does not see that edit; review the registration like code, because it is). (b) Pattern strings come from PathPattern (`/orders/{orderId}`); a mount added with a trailing-slash variant changes the key spelling and the test must be updated deliberately — loud, in the safe direction.
3. The expected set grows in Authorization 1 (permission annotations join the classification) and Authorization 2 (more login-gated order handlers); each growth is a deliberate edit to this test in the same change, exactly like the docs pin.

## Step 5: extend the pin, honestly
<!-- bite: c2f830d8-d214-4bdb-9956-076ac6ba1de5 -->

Auth adds five operations (`POST /auth/signup`, `/login`, `/refresh`, `/logout`, `GET /auth/me`). The document grows with them — and its security description grows in the same change, keeping the promise [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]] made when it registered the stand-in scheme: the document describes each guard the code still has, and is rewritten when a guard is replaced. `OpenApiConfig` gains the bearer scheme *alongside* `staffKey` for now (the staff key still guards menu writes until Authorization 1 — both schemes describe live guards):

```java
@Configuration
@SecurityScheme(name = "staffKey", type = SecuritySchemeType.APIKEY,
        in = SecuritySchemeIn.HEADER, paramName = "X-Staff-Key",
        description = "Kitchen staff only (the stand-in guard, until authentication replaces it).")
@SecurityScheme(name = "bearerAuth", type = SecuritySchemeType.HTTP, scheme = "bearer",
        bearerFormat = "JWT",
        description = "Access token from POST /auth/login.")
public class OpenApiConfig {
}
```

with `@SecurityRequirement(name = "bearerAuth")` on `GET /auth/me` and `POST /orders`, and the contract test moving with the route table in the same commit:

```java
        assertEquals(35, countOperations(document));   // 30 (API Docs 2) + 5 auth operations
```

That is the pin's whole discipline, unchanged from API Docs 2: the number is *derived* (count the mounts), changed deliberately, and reviewed in the diff. Authorization 2 adds one more (the admin role route); each lesson moves the pin in the open. (Whether springdoc honours two `@SecurityScheme` declarations on one class exactly as printed is on this batch's live-check list, with the rest of 152's springdoc risks.)

## Trying it
<!-- bite: 0c56d612-fec2-42ca-bc32-59b98690fcd4 -->

```bash
./mvnw spring-boot:run

# Sign up
curl -s -X POST http://localhost:8080/auth/signup -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","name":"Ada","password":"jollof-is-life"}'
# {"data":{"accessToken":"eyJhbGciOi...","refreshToken":"...","expiresIn":900}}

TOKEN=eyJhbGciOi...     # paste your access token

curl -s http://localhost:8080/auth/me -H "Authorization: Bearer $TOKEN"
# {"data":{"id":1,"email":"ada@example.com","name":"Ada","role":"customer"}}

# Order, logged in
curl -s -X POST http://localhost:8080/orders -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"dishId":1,"quantity":2}'

# Order, not logged in: 401 login-required, with a WWW-Authenticate header
curl -si -X POST http://localhost:8080/orders -H "Content-Type: application/json" \
  -d '{"dishId":1,"quantity":2}' | head -5
```

Then try the attacks:

1. Change one character in the middle of `$TOKEN` and call `/auth/me`. Predict the answer: 401 `invalid-token`.
2. Log in with a wrong password, then with an email that doesn't exist. Same answer both times.
3. Call `/auth/refresh` with your refresh token. It works and gives you a new pair. Call it again with the **old** refresh token. Predict: 401 `refresh-token-reused`, and now the *new* refresh token is dead too.
4. Delete `@RequiresLogin` from `placeOrder` temporarily and run `RouteAuditTest`. Watch it fail by name. Put it back.

## The Java in this lesson
<!-- bite: 6e6b78fb-215c-428c-ad19-95fbe9e0815c -->

1. **`extends OncePerRequestFilter` with `doFilterInternal`**: The same template-method base class `LogRequestsFilter` uses (Middleware) — one guaranteed pass per request, the `chain.doFilter(...)` inward step explicit in your own code.
2. **Request attributes as the identity channel**: `setAttribute`/`getAttribute` carry the `AuthUser` (and the failure stash) within one request — the `requestId` pattern from Errors and Structured Responses 2, applied to identity.
3. **`handler instanceof HandlerMethod method`**: A pattern-matching instanceof in the gate: springdoc's own endpoints and static resources arrive as other handler types and pass untouched; only controller methods carry annotations to read.
4. **`method.getMethodAnnotation(RequiresLogin.class)`**: Runtime-retention annotation lookup on the handler method — the reason `@RequiresLogin` declares `@Retention(RUNTIME)`. An annotation a reader cannot see at runtime cannot gate anything.
5. **A `HandlerMethodArgumentResolver`**: `supportsParameter` claims `AuthUser`/`Optional<AuthUser>` parameters; resolution reads the request attribute. Registration is one `addArgumentResolvers` override in the existing `WebMvcConfigurer`.
6. **`info.getPathPatternsCondition().getPatterns()`**: The startup inventory as data — patterns and methods per handler — which is what makes the audit a walk over Boot's own route table rather than a second, driftable list.

## Your project so far
<!-- bite: d7481d53-d06a-4d71-a57f-6c30f96049f2 -->

```text
mama-put/
├── openapi/openapi.json          ← regenerated: 35 operations, bearerAuth scheme added
└── src/
    ├── test/java/com/mamaput/mamaput/
    │   └── RouteAuditTest.java   ← NEW: startup-inventory audit (35, gated set exact)
    └── main/java/com/mamaput/mamaput/
        ├── shared/
        │   ├── WebConfig.java             ← gate interceptor (/**) + argument resolver registered
        │   ├── KitchenOnlyInterceptor.java ← transitional /orders POST pass (deleted next lesson)
        │   └── ApiErrors.java             ← WWW-Authenticate on every unauthenticated answer
        ├── auth/
        │   ├── AuthenticateFilter.java    ← NEW: verify-and-stash, role re-read per request
        │   ├── GateInterceptor.java       ← NEW: @RequiresLogin reader, throws into the advice
        │   ├── RequiresLogin.java         ← NEW: the marker annotation
        │   ├── CurrentUserArgumentResolver.java ← NEW: AuthUser handler parameters
        │   ├── AuthController.java        ← NEW: signup / login / refresh / logout / me
        │   └── ... (part-2 auth files unchanged)
        └── orders/
            ├── Order.java                 ← + nullable customerId (last component)
            └── OrdersController.java      ← POST /orders @RequiresLogin, actor passed to service
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 5090ab64-032c-4a0c-825b-7fdb9eb8452e -->

1. **Sending `passwordHash` in a response.** Choose the fields that go out, every time (`MeView`'s components are the allowed list).
2. **Forgetting `@RequiresLogin` and shipping it.** The handler compiles either way. The audit test is the tripwire — if you wrote the classified sets and listed the route. Both halves are load-bearing.
3. **Trusting the token's role claim for authorization.** Ours re-reads the user row per request; if you shortcut to the claim, role changes wait for token expiry (the Express trade — know which one you took).
4. **Throwing from the filter.** Exceptions outside the DispatcherServlet never reach the advice; the client gets the container's error page. Verify-and-stash in the filter, throw in the interceptor.
5. **401 without `WWW-Authenticate`.** Clients need the hint; the advice door sets it for every `unauthenticated` answer.
6. **Leaving the transitional kitchen pass forever.** The two-line `POST /orders` exemption in `KitchenOnlyInterceptor` exists only until Authorization 1 deletes the guard; a permanent bypass in a guard is a hole with a comment on it.

## Check your understanding
<!-- bite: c86730cf-d391-49a3-989d-32bd0eb45682 -->

Try each one before you open the answer.

1. <!-- q: open id="0c2e225a" -->
   Why is `AuthUser` a handler *parameter* in this subject, instead of a value read from `SecurityContextHolder` wherever needed?

   <details><summary>Answer</summary>

   A parameter is visible in the signature — to the compiler, to grep, and to the audit — and services can demand it as an argument (Authorization 2). A thread-local read is invisible at every call site and empty outside a request, which is exactly the forgetting this arc is built to prevent.

   </details>

2. <!-- q: mcq id="d7fce06d" -->
   A request to `POST /orders` has no `Authorization` header. What does it get?

   - [x] `401 login-required`, with a `WWW-Authenticate` header
   - [ ] `401 invalid-token`
   - [ ] `403 Forbidden`
   - [ ] `201`, as an anonymous order

   <details><summary>Answer</summary>

   The filter lets it through anonymously (no header is not an error); the gate then refuses it for lacking the user `@RequiresLogin` requires.

   </details>

3. <!-- q: mcq id="c446d86b" -->
   A request has `Authorization: Bearer` with a token that expired five minutes ago. Which piece answers, and with what?

   - [x] The filter stashes `invalid-token`; the gate throws it into the advice: `401 invalid-token`
   - [ ] The gate with `401 login-required`, because nobody is logged in
   - [ ] The error handler with `500`
   - [ ] Nothing; expired tokens are ignored on public routes

   <details><summary>Answer</summary>

   The filter checks every token that's sent; an expired one fails verification and becomes the `authFailure` stash, which the gate converts to `401 invalid-token` before any handler runs.

   </details>

4. <!-- q: gap id="bc84c5bd" answers="currentUser" -->
   The argument resolver reads the verified identity from the request attribute named ___.

   <details><summary>Answer</summary>

   `currentUser` (`AuthenticateFilter.CURRENT_USER`) — set by the filter from the freshly re-read user row, read by the resolver into the typed `AuthUser` parameter.

   </details>

5. <!-- q: open id="9dfe7c98" -->
   Mama demotes Tunde from staff to customer at 2:00 pm. His access token (role claim: staff) is valid until 2:15. Until when can he still write the menu in this subject's mechanism, and why does that differ from the Express sibling?

   <details><summary>Answer</summary>

   Not at all past 2:00. The filter re-reads the user row per request and takes the role from the database, so his next request resolves as customer immediately. Express trusts the token's role claim until expiry (mitigated by revoking refresh tokens); we pay one `SELECT` per token-carrying request to make role changes instant.

   </details>

6. <!-- q: exact id="4900632b" answer="35" -->
   The docs pin was 30 operations after API Docs 2. Auth adds signup, login, refresh, logout and me. What does the contract test assert now?

   <details><summary>Answer</summary>

   35 = 30 + 5. The pin moves in the open, derived from the route table, in the same change that adds the routes — and `RouteAuditTest` pins the same 35 from the startup inventory.

   </details>

## Practice
<!-- bite: dc086ca4-affc-4615-82b1-6693ae4de000 -->

1. Add `PATCH /auth/me` to change your name (login-gated, actor from the parameter), and `POST /auth/change-password`, which needs the current password and revokes all refresh tokens afterwards (so other phones are logged out).
2. Delete `@RequiresLogin` from `placeOrder`, run `RouteAuditTest`, and read its failure. Put it back.
3. Promote yourself in the database (`UPDATE users SET role = 'staff' WHERE email = '...'`) and confirm the *same* access token now resolves as staff on the next request — the re-read, observed.

**Done when** signup, login, `/me`, refresh, reuse detection and logout all behave as in "Trying it"; the audit test passes with the annotation restored and fails without it; and step 3's existing token changed role without re-login.

## Before moving on
<!-- bite: 327f5bf2-6f9f-4e69-b034-4a83a68d5966 -->

Mama Put API now knows who's calling. Passwords are hashed, access tokens are short and signed, refresh tokens rotate and catch thieves, and `AuthUser` arrives as a typed parameter on every gated handler — guarded by a test that walks the startup inventory because no annotation enforces itself.

But knowing *who* someone is doesn't say what they *may do*. Right now, Ada is logged in, so she can call `GET /orders/7`, which is Bayo's order. And the staff-key door is still the only thing between a customer and the menu writes. That's authorization.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1: One Policy, Checked at the Door]]. Roles and permissions in one typed policy, permission checks replacing the staff key, and the completeness the compiler now gives us.

## Related
<!-- bite: 0ced53dd-5d92-4423-a0ba-c486f3e3a411 -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]] — the idea in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Previous: Authentication 2]]

## About this lesson
<!-- bite: d2b5ac20-d518-4a54-82e9-cd2adb2a091b -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/027-authentication-3|Authentication 3: req.user and the Routes]]. Written from that lesson in Spring idiom (a verify-and-stash `OncePerRequestFilter` with the role re-read from the database per request, a `GateInterceptor` reading `@RequiresLogin` and throwing into the advice, a handler argument resolver supplying typed `AuthUser` parameters instead of `SecurityContextHolder` — chosen aloud against the starter-security mechanism — and a startup-inventory audit over `RequestMappingHandlerMapping` substituting for the siblings' route-table walks, with its two fragilities named), against the part-2 auth service, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 (including stub MVC, servlet, filter and resolver types), and the gated-set counts (2 login-gated handlers, 35 inventory operations) were modelled in the batch diagram script — but no Maven resolution, no filter/interceptor ordering, no argument resolution, no `springdoc` scheme behaviour and no HTTP answer was observed, there being no Spring jars locally and no network installs; the resolver registration, the `getHandlerMethods()` inventory keys (`PathPatternsRequestCondition` shapes) and the dual `@SecurityScheme` declarations head this batch's live-check list (the springdoc risks inherited from live-check entry 152). Lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 29, part 3 of 3 on authentication, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the authenticate filter and gate interceptor with typed `AuthUser` parameters, `WWW-Authenticate` on 401s, the auth routes, orders belonging to their customer, the startup-inventory route audit, the 30 → 35 docs pin extension, and attacking your own login.
