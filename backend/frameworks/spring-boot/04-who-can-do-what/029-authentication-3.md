---
id: 8246cee5-eeea-47c6-92bf-3fcbb386b50f
---

# Authentication 3: The Current User and the Routes

**The current user is the person a request comes from: the server works it out from the access token, once per request, and hands it to the code that needs it.**

## Before you start
<!-- bite: 80a1ce6d-9bb1-4346-8881-753e6da87bfe -->

You should have `AccessTokens`, `AuthService` and the repositories from [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2]], and `JWT_SECRET` set in your terminal.

After this lesson you will be able to:

1. Find out who sent a request, and give your route methods that user as a parameter.
2. Demand a login on the routes that need one, and answer the others as before.
3. Write a test that notices when a new route forgets to ask.

## What the current user is
<!-- bite: 698a8ca6-c3b7-4eb2-8084-3694aba8f889 -->

You're at Mama Put's counter with your wristband on. Nobody asks your name again. The helper at the door looked at the band when you came in, and called to the kitchen: "This is Ada!" From then on, everyone who serves you knows.

Our app needs that helper. Every request that carries a token should be looked at once, at the door, and after that each route just knows who is asking.

This is part 3 of 3. At the end, people can sign up and log in with `curl`, and every order has an owner.

## Where we stopped
<!-- bite: b0a4d9a8-d0fc-42bf-b173-a2e570035683 -->

Part 2 built the auth service, but no route calls it. Nothing reads the token that a request carries, and `POST /orders` lets anybody order without a name.

## Step 1: who does which job
<!-- bite: 0dd49373-03c6-4227-8745-4d93fad70a6b -->

We split the work between three small pieces. You met the first two kinds in [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]].

1. **A filter** reads the token, and writes down who it found. It never refuses anybody.
2. **An interceptor**, our gate, refuses the request if the route needs a login and there's no user.
3. **An argument resolver** gives the user to the route method as a parameter.

**Why doesn't the filter refuse?** A filter runs outside Spring's error handling. If it throws an exception, our `ApiErrors` class never sees it, and the client gets the server's plain error page instead of our problem answer. The interceptor runs inside, so it can throw.

**Why a parameter?** Spring's own security package keeps the user in a hidden place called `SecurityContextHolder`, and any code can look there. That works, and many teams use it. But you can't see from a method whether it needs a user. With `placeOrder(AuthUser currentUser, …)` you can, and so can the compiler. In [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]] that becomes the thing that makes a check hard to forget.

## Step 1: the filter
<!-- bite: ee8af9ae-35fb-4e33-b1fb-14aa17616c5c -->

`auth/AuthenticateFilter.java`:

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

There are three endings:

1. **No header.** That's fine: the request is anonymous. Anybody may read the menu.
2. **A good token.** We write the user into the request, as an attribute.
3. **A bad header or a bad token.** We write down what was wrong. The gate will read it.

Look at where the role comes from: **the database, not the token**. The token says what Tunde's role was when he logged in. If Mama takes him off the kitchen staff at 2:00, his old token still says "staff" until it expires. We look up the row every time, so his next request already has the new role. The price is one small query for each request that carries a token.

## Step 2: the gate
<!-- bite: 50317060-34ea-4401-940a-e478d648cd68 -->

How does the gate know which routes need a login? We mark them. `auth/RequiresLogin.java` is an annotation of our own:

```java
package com.mamaput.mamaput.auth;

import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@SecurityRequirement(name = "bearerAuth")   // the docs show a lock on these routes
public @interface RequiresLogin {
}
```

`RUNTIME` matters. Without it, Java forgets the annotation while the app runs, and the gate would find nothing.

`auth/GateInterceptor.java` reads the mark:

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

Its two refusals are `auth/LoginRequiredException.java` and `auth/BadAuthorizationHeaderException.java`:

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

A 401 answer should also carry a `WWW-Authenticate` header, which tells the client how to log in. Every answer in `ApiErrors` goes through `problemWith`, so we add it there. Change the end of that method:

```java
        ResponseEntity.BodyBuilder answer = ResponseEntity.status(status)
                .contentType(MediaType.APPLICATION_PROBLEM_JSON);
        if (status == 401) {
            answer.header("WWW-Authenticate", "Bearer realm=\"mama-put\"");   // tells the client how to log in
        }
        return answer.body(body);
```

**A bad token is refused everywhere**, even on the open menu. That's on purpose, so the phone notices that it must refresh. But it means one thing for the phone: don't send the old access token along with `POST /auth/refresh`, or the refresh is refused too.

## Step 2: the user as a parameter
<!-- bite: 795232b0-9e22-4f31-a783-9c2b7e571dcc -->

`auth/CurrentUserArgumentResolver.java` fills in every parameter of type `AuthUser`:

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
        return parameter.nestedIfOptional().getNestedParameterType() == AuthUser.class;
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

It also understands `Optional<AuthUser>`, for a route that is open to everybody but wants to know who is there. We'll use that in Authorization 2.

Both pieces are connected in `shared/WebConfig.java`:

```java
package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.CurrentUserArgumentResolver;
import com.mamaput.mamaput.auth.GateInterceptor;
import java.util.List;
import org.springframework.web.method.support.HandlerMethodArgumentResolver;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    private final GateInterceptor gateInterceptor;
    private final KitchenOnlyInterceptor kitchenOnlyInterceptor;
    private final DeprecationInterceptor deprecationInterceptor;
    private final ChooseVersionInterceptor chooseVersionInterceptor;

    public WebConfig(GateInterceptor gateInterceptor,
                     KitchenOnlyInterceptor kitchenOnlyInterceptor,
                     DeprecationInterceptor deprecationInterceptor,
                     ChooseVersionInterceptor chooseVersionInterceptor) {
        this.gateInterceptor = gateInterceptor;
        this.kitchenOnlyInterceptor = kitchenOnlyInterceptor;
        this.deprecationInterceptor = deprecationInterceptor;
        this.chooseVersionInterceptor = chooseVersionInterceptor;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(gateInterceptor);   // no patterns: it covers every path
        registry.addInterceptor(kitchenOnlyInterceptor)
                .addPathPatterns("/menu/**", "/v1/menu/**", "/v2/menu/**");
        registry.addInterceptor(deprecationInterceptor)
                .addPathPatterns("/menu/**", "/v1/menu/**");
        registry.addInterceptor(chooseVersionInterceptor)
                .addPathPatterns("/menu/**");
    }

    @Override
    public void addArgumentResolvers(List<HandlerMethodArgumentResolver> resolvers) {
        resolvers.add(new CurrentUserArgumentResolver());
    }
}
```

The gate covers every path. The mark on the method decides, so there's no second list of paths that somebody forgets to update. The staff key still guards the changes to the menu, until the next lesson.

## Seeing the current user
<!-- bite: 28458c2a-d0e0-40fb-a4c6-6d74d071d95e -->

Follow three requests: one with no token, one with a bad token and one with a good token.

![Three requests on their way to a route that needs a login. The filter reads the token and writes down what it found: nothing, a bad token, or the user with the role from the database. The gate refuses the first with 401 login-required and the second with 401 invalid-token. Only the third reaches the route, which gets the user as a parameter.](../../../images/sb5-current-user.svg)

## Step 3: the account routes
<!-- bite: 5c04a974-c507-44dd-985c-94ce184f709d -->

`auth/AuthController.java`:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Accounts")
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

and `auth/MeView.java`:

```java
package com.mamaput.mamaput.auth;

public record MeView(long id, String email, String name, String role) {
}
```

Why not simply send the `User`? Because it carries the password hash. `MeView` lists exactly what may go out, so nothing else can slip through.

## Step 3: every order gets an owner
<!-- bite: cc5d6233-a389-4136-95d0-0af78588154b -->

The `orders` table has had an empty `customer_id` column since part 1. Now we fill it. First, `Order` gets one more field, at the end:

```java
package com.mamaput.mamaput.orders;

import java.time.OffsetDateTime;

public record Order(long id, long dishId, int quantity, int totalNaira, String status,
                    OffsetDateTime createdAt, Long customerId) {
}
```

It's a `Long`, not a `long`, because old orders have no owner, and only `Long` can be `null`.

The route asks for a login, and passes the user on. In `OrdersController`:

```java
    @PostMapping
    @RequiresLogin
    public ResponseEntity<Envelope<Order>> placeOrder(AuthUser currentUser, @Valid @RequestBody PlaceOrder input) {
        Order order = ordersService.place(currentUser, input);
```

In `OrdersService`, `place` takes the user first and gives the id to the repository:

```java
    public Order place(AuthUser actor, PlaceOrder input) {
        // ...the checks stay the same...
        return ordersRepository.placeTakingPortions(input.dishId(), input.quantity(), actor.id())
                .orElseThrow(() -> new NotEnoughPortionsException(dish.name(), input.quantity()));
    }
```

`placeTakingPortions` gets a third parameter, `long customerId`, in the interface and in both repositories. In `PgOrdersRepository`, four places change:

```java
    private static final String COLUMNS =
            "id, dish_id, quantity, total_naira, status, created_at, customer_id";

    // at the end of toOrder:
                rs.getObject("created_at", OffsetDateTime.class),
                rs.getObject("customer_id", Long.class));

    // the INSERT in placeTakingPortions, and its values:
                        "INSERT INTO orders (dish_id, quantity, total_naira, customer_id) "
                                + "VALUES (:dishId, :quantity, :totalNaira, :customerId) RETURNING " + COLUMNS,
                        Map.of("dishId", dishId, "quantity", quantity,
                                "totalNaira", priceNaira * quantity, "customerId", customerId),
```

Use `getObject`, not `getLong`: `getLong` turns an empty column into 0, and then old orders would seem to belong to user 0.

Everywhere else that says `new Order(...)`, the compiler now asks for the owner. A new order gets `customerId`. In `updateStatus`, `setQuantity` and `changeQuantity`, copy it from the order you already have: `current.customerId()` or `order.customerId()`.

## Step 3: the tests that need a change
<!-- bite: b6a8e6de-1de9-4d99-872f-a330ac50d6f8 -->

Two older tests stop working, and both for a good reason.

**`OrdersServiceTest`** calls `place` without a user. Add one, and pass it:

```java
    private static final AuthUser ADA = new AuthUser(1, Role.CUSTOMER);

    // in both tests:
                () -> orders.place(ADA, new PlaceOrder(9, 1)));
```

**`MenuControllerTest`** fails with `No qualifying bean of type 'com.mamaput.mamaput.auth.AccessTokens'`. `@WebMvcTest` starts only the web part of the app. Our new filter is in that part, but the two things it needs are not. So give the test stand-ins:

```java
    // The authenticate filter needs these two. @WebMvcTest starts filters, but not @Repository or @Configuration classes.
    @MockitoBean
    private AccessTokens accessTokens;

    @MockitoBean
    private UsersRepository users;
```

## Step 4: a test that counts the routes
<!-- bite: ec34fac8-f3f9-46d2-9d03-aa78151d9b39 -->

Nothing stops a tired developer from writing a new route and forgetting `@RequiresLogin`. It compiles, it runs, and it serves everybody.

So we write a test that asks Spring for its own list of routes, and compares it with ours. `RouteAuditTest.java`, next to `OpenApiContractTest`:

```java
package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.auth.RequiresLogin;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerMapping;

@SpringBootTest
class RouteAuditTest {

    private static final Set<String> NEEDS_LOGIN = Set.of(
            "GET /auth/me",
            "POST /orders");

    @Autowired
    RequestMappingHandlerMapping routes;

    @Test
    void everyRouteIsAccountedFor() {
        Set<String> all = new TreeSet<>();
        Set<String> login = new TreeSet<>();
        routes.getHandlerMethods().forEach((route, handler) -> {
            if (!handler.getBeanType().getName().startsWith("com.mamaput.")) {
                return;   // the docs pages and Spring's own error page
            }
            for (var method : route.getMethodsCondition().getMethods()) {
                for (String path : route.getPatternValues()) {
                    all.add(method + " " + path);
                    if (handler.hasMethodAnnotation(RequiresLogin.class)) {
                        login.add(method + " " + path);
                    }
                }
            }
        });

        assertEquals(NEEDS_LOGIN, login);
        assertEquals(35, all.size(), () -> "The routes are now " + all);
    }
}
```

It checks two things: exactly these routes need a login, and there are exactly 35 routes in all. If you add a route, the count is wrong and the test fails, so you have to stop and think: does this one need a login?

**What it can't see.** It checks that the mark is there. It doesn't check that the gate reads it. If somebody removed the gate from `WebConfig`, this test would still pass. That's why we also try the real thing with `curl` below.

## Step 5: the API docs
<!-- bite: c2f830d8-d214-4bdb-9956-076ac6ba1de5 -->

The docs from [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]] should tell the truth about logging in. `shared/OpenApiConfig.java`:

```java
package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.AuthUser;
import org.springdoc.core.utils.SpringDocUtils;
import io.swagger.v3.oas.annotations.enums.SecuritySchemeIn;
import io.swagger.v3.oas.annotations.enums.SecuritySchemeType;
import io.swagger.v3.oas.annotations.security.SecurityScheme;
import org.springframework.context.annotation.Configuration;

@Configuration
@SecurityScheme(name = "staffKey", type = SecuritySchemeType.APIKEY,
        in = SecuritySchemeIn.HEADER, paramName = "X-Staff-Key",
        description = "Kitchen staff only (the stand-in guard, until authentication replaces it).")
@SecurityScheme(name = "bearerAuth", type = SecuritySchemeType.HTTP, scheme = "bearer", bearerFormat = "JWT",
        description = "The access token from POST /auth/login.")
public class OpenApiConfig {

    static {
        // The filter supplies the AuthUser, so it isn't something the client sends.
        SpringDocUtils.getConfig().addRequestWrapperToIgnore(AuthUser.class);
    }
}
```

1. The second `@SecurityScheme` describes the token. `@RequiresLogin` already carries `@SecurityRequirement`, so each route we mark also gets a lock in the docs.
2. The `static` block hides the `AuthUser` parameter. Without it, the docs would tell clients to send a user themselves.

Five new routes make 30 + 5 = 35. In `OpenApiContractTest`, change the number:

```java
        assertEquals(35, operations);   // 8 menu x 3 mounts + 6 orders + 5 accounts
```

Then make the saved file again with `scripts/write-openapi.sh`.

## Trying it
<!-- bite: 0c56d612-fec2-42ca-bc32-59b98690fcd4 -->

Start the app with the database, as in [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]], in the terminal that has `JWT_SECRET`. Then sign up:

```bash
curl -s -X POST http://localhost:8080/auth/signup -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","name":"Ada","password":"jollof-is-life"}'
```

You get back an `accessToken`, a `refreshToken` and `"expiresIn":900`. Copy the access token into the first line here:

```bash
TOKEN=paste-it-here
curl -s http://localhost:8080/auth/me -H "Authorization: Bearer $TOKEN"
curl -s -X POST http://localhost:8080/orders -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"dishId":1,"quantity":2}'
curl -s -X POST http://localhost:8080/orders -H "Content-Type: application/json" -d '{"dishId":1,"quantity":2}'
```

The three answers from our run:

```text
{"data":{"id":1,"email":"ada@example.com","name":"Ada","role":"customer"}}
{"data":{"id":1,"dishId":1,"quantity":2,"totalNaira":3000,"status":"pending","createdAt":"2026-12-24T13:28:41.152038Z","customerId":1}}
{"type":"https://mamaput.example/problems/login-required","title":"Login required","status":401,"detail":"Please log in first.","code":"login-required","requestId":"3c12c2c5-42da-4a23-bc16-c2ad501b8642"}
```

Now attack it. Guess each answer first:

1. Change one letter in the middle of the token, and call `/auth/me`.
2. Log in with a wrong password, then with an email that has no account. Is there any difference?
3. Send your refresh token to `/auth/refresh` twice.

(The answers: `401 invalid-token`. The same `401 wrong-email-or-password` for both. New tokens the first time, `401 refresh-token-reused` the second time, and now the new refresh token is dead too.)

## The Java in this lesson
<!-- bite: 6e6b78fb-215c-428c-ad19-95fbe9e0815c -->

1. **`@interface`**: This makes an annotation of your own. By itself it does nothing; it's a label that other code looks for.
2. **`request.setAttribute(name, value)`**: This is a pocket on the request. What one piece puts in, a later piece takes out, and it's gone when the request ends.
3. **`handler instanceof HandlerMethod method`**: This checks the type and gives the value a name in one step. Pages that aren't controller methods, like the Swagger page's files, simply pass.
4. **`nestedIfOptional()`**: For `Optional<AuthUser>` it looks at what's inside, and for `AuthUser` it changes nothing. So a plain `Optional<String>` is left alone.
5. **`static { … }`**: This block runs once, when the class is loaded.
6. **`.orElseThrow(InvalidTokenException::new)`**: `InvalidTokenException::new` is short for `() -> new InvalidTokenException()`.

## Your project so far
<!-- bite: d7481d53-d06a-4d71-a57f-6c30f96049f2 -->

```text
mama-put/
├── openapi/openapi.json                       ← made again: 35 operations
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── auth/
    │   │   ├── AuthenticateFilter.java            ← NEW: reads the token
    │   │   ├── RequiresLogin.java                 ← NEW: the mark
    │   │   ├── GateInterceptor.java               ← NEW: refuses
    │   │   ├── CurrentUserArgumentResolver.java   ← NEW: AuthUser as a parameter
    │   │   ├── AuthController.java · MeView.java  ← NEW: the five account routes
    │   │   └── LoginRequiredException · BadAuthorizationHeaderException   ← NEW
    │   ├── orders/                                ← orders have an owner
    │   └── shared/
    │       ├── ApiErrors.java                     ← WWW-Authenticate on every 401
    │       ├── OpenApiConfig.java                 ← + bearerAuth
    │       └── WebConfig.java                     ← + the gate and the resolver
    └── test/java/com/mamaput/mamaput/
        ├── RouteAuditTest.java                    ← NEW: 35 routes, 2 need a login
        ├── OpenApiContractTest.java               ← 30 becomes 35
        ├── menu/MenuControllerTest.java           ← two stand-ins
        └── orders/OrdersServiceTest.java          ← orders as Ada
```

## Common pitfalls
<!-- bite: 5090ab64-032c-4a0c-825b-7fdb9eb8452e -->

1. **Sending the whole `User`.** The password hash goes with it. Choose the fields that go out.
2. **Forgetting `@RequiresLogin`.** The code runs either way. The route test is there to notice.
3. **Trusting the role inside the token.** It's as old as the token. Read it from the database.
4. **Throwing from the filter.** The client gets the server's plain error page instead of our problem answer.
5. **Putting `Optional` on something the client sends.** Keep it for `Optional<AuthUser>`; use `required = false` for a query parameter, as we did for the menu.

## Check your understanding
<!-- bite: c86730cf-d391-49a3-989d-32bd0eb45682 -->

Try each one before you open the answer.

1. <!-- q: open id="0c2e225a" -->
   Why does a route method take `AuthUser` as a *parameter*, instead of looking the user up in a hidden place when it needs one?

   <details><summary>Answer</summary>

   You can see from the method that it needs a user, and the compiler makes sure it gets one. A hidden place is empty outside a request, for example in a background job, and nothing warns you.

   </details>

2. <!-- q: mcq id="d7fce06d" -->
   A request to `POST /orders` has no `Authorization` header. What does it get?

   - [x] `401 login-required`, with a `WWW-Authenticate` header
   - [ ] `401 invalid-token`
   - [ ] `403 Forbidden`
   - [ ] `201`, as an order without an owner

   <details><summary>Answer</summary>

   No header is not a mistake, so the filter lets it pass as anonymous. The gate refuses it, because this route is marked with `@RequiresLogin`.

   </details>

3. <!-- q: mcq id="c446d86b" -->
   A request carries a token that expired five minutes ago. Who answers, and with what?

   - [x] The filter writes down that the token is bad, and the gate answers `401 invalid-token`
   - [ ] The gate answers `401 login-required`, because nobody is logged in
   - [ ] The error handler answers `500`
   - [ ] Nobody; expired tokens are ignored on open routes

   <details><summary>Answer</summary>

   The filter checks every token that is sent, but it never refuses. It leaves a note, and the gate turns the note into `401 invalid-token` before the route runs.

   </details>

4. <!-- q: gap id="bc84c5bd" answers="currentUser" -->
   The filter stores the user on the request under the name in `AuthenticateFilter.CURRENT_USER`, and the argument resolver reads it from there. That name is ___.

   <details><summary>Answer</summary>

   `currentUser`.

   </details>

5. <!-- q: open id="9dfe7c98" -->
   Mama moves Tunde from staff to customer at 2:00 pm. His access token says "staff" and is valid until 2:15. Until when does our app treat him as staff?

   <details><summary>Answer</summary>

   Until 2:00. We read the role from the database on every request, so his next request already sees "customer". An app that trusts the role in the token would treat him as staff until 2:15. It saves one query per request, and pays with those 15 minutes.

   </details>

6. <!-- q: exact id="4900632b" answer="35" -->
   The API had 30 operations. This lesson adds sign-up, login, refresh, logout and me. What number does the contract test expect now?

   <details><summary>Answer</summary>

   30 + 5 = 35. `RouteAuditTest` counts the same 35 in Spring's own list.

   </details>

## Practice
<!-- bite: dc086ca4-affc-4615-82b1-6693ae4de000 -->

1. Delete `@RequiresLogin` from `placeOrder` and run `RouteAuditTest`. Read the failure, and put it back.
2. Make yourself staff in the database: `UPDATE users SET role = 'staff' WHERE email = 'ada@example.com'`. Call `/auth/me` with the **same** token. Then change it back.
3. Add `PATCH /auth/me` to change your name, and `POST /auth/change-password`. The second needs the current password, and should cancel all your refresh tokens afterwards. Why? Remember to update both counts.

**Done when** the route test failed without the mark and passes with it, the old token showed the new role, and your two new routes refuse somebody who isn't logged in.

## Before moving on
<!-- bite: 327f5bf2-6f9f-4e69-b034-4a83a68d5966 -->

Mama Put knows who is calling. People sign up and log in, each request carries a token, and every new order has an owner.

But knowing *who* somebody is doesn't say what they *may do*. `GET /orders/7` still shows Bayo's order to anybody, even without a login. And one shared staff key is still all that protects the menu.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1: One Policy, Checked at the Door]]. We write down who may do what, check it at the gate, and throw the staff key away.

## Related
<!-- bite: 0ced53dd-5d92-4423-a0ba-c486f3e3a411 -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: the idea in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Previous: Authentication 2]]

## About this lesson
<!-- bite: d2b5ac20-d518-4a54-82e9-cd2adb2a091b -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All the tests pass, the answers under "Trying it" are from a real run, and every attack there was tried, along with expired tokens, tokens for another app, and two sign-ups with one email at the same moment. We broke the app on purpose (no gate on the orders, the role from the token, refresh tokens that work twice), and the checks noticed. Practice tasks 1 and 2 were run; task 3 was not.
- **Level:** Intermediate. Lesson 29, part 3 of 3 on authentication, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a filter that reads the token, a gate that demands a login, the user as a method parameter, the account routes, orders with an owner, and a test that counts the routes.
