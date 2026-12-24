---
id: 795b7acd-702b-45f9-aa2a-f3406048e350
---

# Authorization 1: One Policy, Checked at the Door

**Authorization is deciding what a logged-in person is allowed to do: which routes they may call, and which particular things they may see or change.**

## Before you start
<!-- bite: 96d69cd7-a204-4b89-b945-323ec84ae18a -->

You should have accounts, access tokens and the gate from [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3]].

After this lesson you will be able to:

1. Write down who may do what, in one place, so that Mama herself could check it.
2. Turn that table into code that doesn't compile while a rule is missing.
3. Protect a route with one line, and throw away the shared staff key.

## What authorization is
<!-- bite: af0090e6-a1cd-48a3-b960-3e46ed105434 -->

Think of a shared document. Logging in tells Google who you are. Whether you may *edit* the document, or only read it, is a second question. Authentication answers the first one: "who are you?" Authorization answers the second: "may you do this?"

So where do these rules live? If every route has its own `if`, soon nobody knows all the rules, and one route forgets. We'll write them once, and let every route ask.

This is part 1 of 2. Here we check at the door: may this person use this route at all? Part 2 looks at the thing itself: is this *their* order?

## Where we stopped
<!-- bite: 6c7d9ceb-0182-499e-9d39-efa22322f475 -->

Two holes are open:

1. **One key for the whole kitchen.** Whoever knows `jollof123` can change the menu, and we can't tell who did it. When a cook leaves, the key goes with them.
2. **Everybody can read Bayo's order.** `GET /orders/7` answers anybody who asks. Changing the number in an address until you see other people's things is so common that it has a name: **broken object level authorization**. It is number one on the list of API security risks kept by OWASP, the Open Web Application Security Project.

This lesson closes the first hole, and part 2 closes the second.

## Think of it like this
<!-- bite: dc3e2c84-365b-4e8f-b159-a56fd7126e9d -->

The wristbands get colours:

1. **Green** for customers. You can order, and ask about **your own** order.
2. **Blue** for kitchen staff. You see every order, mark them ready, and change the menu.
3. **Gold** for Mama. She can do everything, including giving somebody a blue band.

At the kitchen door, the helper only looks at the colour. That's this lesson. When Ada asks about order 7, the colour isn't enough: the helper has to look at the order too. That's the next one.

**Where the picture stops working.** On a busy day, a helper forgets to look. Code doesn't get tired, but the person writing it does, so we want the compiler and the tests to do the remembering.

## Terms used in authorization
<!-- bite: 5bad8600-b8dc-481a-89c9-4104d7606fb8 -->

1. **Role**: This is a named group of people with the same rights: `customer`, `staff` or `admin`. Each user has one.
2. **Permission**: This is also called an **action**. It's one thing somebody may do, like `menu:write`.
3. **Role-based access control**: This is also called **RBAC**. It means the role decides: "staff may change the menu".
4. **Policy**: This is the whole set of rules, written down.
5. **Default deny**: This means that whatever isn't clearly allowed is refused.

## Step 1: write the table
<!-- bite: 832ddd3c-0698-48b8-afd1-7081fa032490 -->

Before any code, sit down with Mama and fill in a table:

| Action | customer | staff | admin |
|---|---|---|---|
| read the menu | yes, even without a login | yes | yes |
| `menu:write` add, change and remove dishes | no | yes | yes |
| `order:place` | yes | yes | yes |
| `order:read` open one order | **only their own** | yes | yes |
| `order:list` list orders | yes, **their own** | yes | yes |
| `order:list-all` list everybody's orders | no | yes | yes |
| `order:update-status` | no | yes | yes |
| `user:change-role` | no | no | yes |

Anybody can read this and say "no, that's wrong". That's much harder with rules spread over ten files.

## Step 1: turn the table into code
<!-- bite: 67ecce8b-b40b-4f70-83d4-3b9cf56640c5 -->

The actions become an enum, `auth/Action.java`:

```java
package com.mamaput.mamaput.auth;

public enum Action {
    MENU_WRITE("menu:write"),
    ORDER_PLACE("order:place"),
    ORDER_READ("order:read"),
    ORDER_LIST("order:list"),
    ORDER_LIST_ALL("order:list-all"),
    ORDER_UPDATE_STATUS("order:update-status"),
    USER_CHANGE_ROLE("user:change-role");

    private final String wire;

    Action(String wire) {
        this.wire = wire;
    }

    public String wire() {
        return wire;
    }
}
```

and the rules become one `switch`, in `auth/Policy.java`:

```java
package com.mamaput.mamaput.auth;

import org.springframework.stereotype.Component;

@Component
public class Policy {

    /** Role-only half: what the gate asks before a handler runs. */
    public boolean can(AuthUser actor, Action action) {
        return can(actor, action, null);
    }

    /** Full rule, with the thing's owner where the rule needs it (ORDER_READ). */
    public boolean can(AuthUser actor, Action action, Long customerId) {
        return switch (action) {
            case MENU_WRITE, ORDER_UPDATE_STATUS, ORDER_LIST_ALL -> isStaff(actor);
            case ORDER_PLACE, ORDER_LIST -> true;
            case ORDER_READ -> isStaff(actor) || owns(actor, customerId);
            case USER_CHANGE_ROLE -> actor.role() == Role.ADMIN;
        };
    }

    static boolean isStaff(AuthUser actor) {
        return actor.role() == Role.STAFF || actor.role() == Role.ADMIN;
    }

    static boolean owns(AuthUser actor, Long customerId) {
        return customerId != null && customerId.longValue() == actor.id();
    }
}
```

Three things to notice:

1. **It is the table.** When Mama changes her mind, one line changes.
2. **It can't have holes.** Because we *return* the switch, Java insists on an answer for every action. We deleted the `USER_CHANGE_ROLE` line to see, and the build stopped: `the switch expression does not cover all possible input values`.
3. **`owns` is careful about `null`.** Old orders have no owner. No owner means not yours, so the answer is no.

There are two `can` methods. The short one is for the door, where we only know the person. The long one also takes the owner of the order, for part 2. If you ask the short one about `ORDER_READ`, a customer gets "no", because nobody told it whose order it is. When in doubt, refuse.

## Seeing the policy
<!-- bite: 1d01f987-2b54-4da4-abd6-235d8f7651de -->

One set of rules, and two places that ask. This lesson builds the left one.

![One policy with two callers. On the left, the gate asks with only the user, before the route runs, for example whether this person may change the menu. On the right, the orders service asks with the user and the owner of the order, after loading the order. Both get their answer from the same Policy class, which is the table agreed with Mama.](../../../images/sb5-policy.svg)

## Step 1: test the table
<!-- bite: 9fa71621-05c5-4af6-9e67-defeff8bdd80 -->

Save this as `PolicyTest.java` in the `auth` test folder. It says the table once more, in a different way, so a slip in one of them shows:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.EnumSet;
import java.util.Set;
import java.util.stream.Collectors;
import org.junit.jupiter.api.Test;

class PolicyTest {

    private final Policy policy = new Policy();

    /** Everything a role may do when it asks about nobody's order in particular. */
    private Set<Action> allowed(Role role) {
        return EnumSet.allOf(Action.class).stream()
                .filter(action -> policy.can(new AuthUser(1, role), action))
                .collect(Collectors.toSet());
    }

    @Test
    void matchesTheTableWeAgreedWithMama() {
        assertEquals(Set.of(Action.ORDER_PLACE, Action.ORDER_LIST), allowed(Role.CUSTOMER));
        assertEquals(EnumSet.complementOf(EnumSet.of(Action.USER_CHANGE_ROLE)), allowed(Role.STAFF));
        assertEquals(EnumSet.allOf(Action.class), allowed(Role.ADMIN));
    }

    @Test
    void customersReadOnlyTheirOwnOrders() {
        AuthUser ada = new AuthUser(1, Role.CUSTOMER);
        assertTrue(policy.can(ada, Action.ORDER_READ, 1L));
        assertFalse(policy.can(ada, Action.ORDER_READ, 2L));
        assertFalse(policy.can(ada, Action.ORDER_READ, null));   // an old order that belongs to nobody
    }
}
```

## Step 2: check it at the gate
<!-- bite: 5d59c9b2-c474-4bdc-98ab-7d7479bc65f3 -->

`auth/RequiresPermission.java` is a second mark for route methods. This one also says *which* permission:

```java
package com.mamaput.mamaput.auth;

import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
@SecurityRequirement(name = "bearerAuth")
public @interface RequiresPermission {
    Action value();
}
```

The value is an `Action`, not a text, so `"menu-write"` instead of `"menu:write"` can't happen.

The gate learns to read it. `auth/GateInterceptor.java` is now:

```java
package com.mamaput.mamaput.auth;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class GateInterceptor implements HandlerInterceptor {

    private final Policy policy;

    public GateInterceptor(Policy policy) {
        this.policy = policy;
    }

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
        AuthUser currentUser = (AuthUser) request.getAttribute(AuthenticateFilter.CURRENT_USER);
        RequiresPermission permission = method.getMethodAnnotation(RequiresPermission.class);
        if (currentUser == null && (permission != null || method.hasMethodAnnotation(RequiresLogin.class))) {
            throw new LoginRequiredException();
        }
        if (permission != null && !policy.can(currentUser, permission.value())) {
            throw new NotAllowedException();
        }
        return true;
    }
}
```

`auth/NotAllowedException.java`:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NotAllowedException extends ApiException {

    public NotAllowedException() {
        super(ErrorKind.FORBIDDEN, "not-allowed", "You don't have permission to do this.");
    }
}
```

So there are two different refusals. **401** means "I don't know who you are, please log in". **403** means "I know who you are, and you may not do this". Logging in again won't help with a 403.

## Step 2: mark the routes, and throw the staff key away
<!-- bite: de12e68a-61d3-4a9c-a2da-151da23db327 -->

Each of the three menu controllers has five methods that change something: add, restock many, restock one, change and remove. Put the mark on all fifteen, like this one in `MenuV2Controller`:

```java
    @PostMapping
    @RequiresPermission(Action.MENU_WRITE)
    public ResponseEntity<Envelope<DishV2View>> addDish(@Valid @RequestBody NewDishV2 input) {
```

Now the shared key has no job left:

1. Delete `shared/KitchenOnlyInterceptor.java`.
2. In `WebConfig`, delete its field, its constructor parameter and its `addInterceptor` lines.
3. In `OpenApiConfig`, delete the `staffKey` scheme. The docs shouldn't describe a lock we don't have.

**This breaks the old clients, so tell them first.** The code `kitchen-only` no longer exists, and `X-Staff-Key` does nothing. The kitchen's screen must log in with a real staff account. In a live app you would accept both for a while, and remove the key when nobody uses it any more.

How do the first staff accounts get their role? For now by hand, in the database. Part 2 gives Mama a route for it.

## Step 3: the tests
<!-- bite: 1dfebdf6-0a24-4401-8756-8a0e968682a1 -->

**`RouteAuditTest`** should know about the new mark. Add the expected routes:

```java
    private static final Set<String> CHANGES_THE_MENU = Set.of(
            "POST /menu", "POST /menu/restock", "POST /menu/{dishId}/restock",
            "PATCH /menu/{dishId}", "DELETE /menu/{dishId}",
            "POST /v1/menu", "POST /v1/menu/restock", "POST /v1/menu/{dishId}/restock",
            "PATCH /v1/menu/{dishId}", "DELETE /v1/menu/{dishId}",
            "POST /v2/menu", "POST /v2/menu/restock", "POST /v2/menu/{dishId}/restock",
            "PATCH /v2/menu/{dishId}", "DELETE /v2/menu/{dishId}");
```

Next to `login`, make a map that collects the routes for each permission:

```java
        Map<Action, Set<String>> permissions = new EnumMap<>(Action.class);
```

Fill it under the `if` that fills `login`:

```java
                    RequiresPermission permission = handler.getMethodAnnotation(RequiresPermission.class);
                    if (permission != null) {
                        permissions.computeIfAbsent(permission.value(), action -> new TreeSet<>())
                                .add(method + " " + path);
                    }
```

and compare it at the end:

```java
        assertEquals(Map.of(Action.MENU_WRITE, CHANGES_THE_MENU), permissions);
```

**`MenuControllerTest`** needs the policy, because the gate asks it. Use the real one, by adding a line under `@WebMvcTest`:

```java
@WebMvcTest(MenuController.class)
@Import(Policy.class)   // the gate needs the real policy
```

`@Import` comes from `org.springframework.context.annotation`. The number of routes stays 35.

## The Java in this lesson
<!-- bite: 2ef950a9-fb59-4fa3-8b71-3e6dc6476431 -->

1. **`return switch (action) { … };`**: A switch that gives back a value must have an answer for every enum constant. Don't add a `default` line: it would answer for new actions too, and the compiler would stop warning you.
2. **`case A, B, C -> …`**: Several cases can share one answer.
3. **Two methods called `can`**: Java picks one by the number of parameters. This is called **overloading**.
4. **`customerId.longValue() == actor.id()`**: Comparing two `Long` objects with `==` asks whether they are the same *object*, which can be false for equal numbers. `longValue()` gives the plain number.
5. **`EnumSet` and `EnumMap`**: A set and a map made for enums. `EnumSet.complementOf(x)` is "all the constants that are not in x".

## Your project so far
<!-- bite: 15841e6a-fb66-4b4c-a508-2b838e5db5e9 -->

```text
mama-put/
├── openapi/openapi.json                    ← made again: no staffKey
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── auth/
    │   │   ├── Action.java                 ← NEW: the seven actions
    │   │   ├── Policy.java                 ← NEW: the table
    │   │   ├── RequiresPermission.java     ← NEW: the second mark
    │   │   ├── NotAllowedException.java    ← NEW: 403
    │   │   └── GateInterceptor.java        ← also checks permissions
    │   ├── menu/                           ← 15 methods marked, in 3 controllers
    │   └── shared/
    │       ├── KitchenOnlyInterceptor.java ← DELETED
    │       ├── OpenApiConfig.java          ← staffKey gone
    │       └── WebConfig.java              ← its lines gone
    └── test/java/com/mamaput/mamaput/
        ├── auth/PolicyTest.java            ← NEW
        ├── RouteAuditTest.java             ← + the 15 menu routes
        └── menu/MenuControllerTest.java    ← + @Import(Policy.class)
```

## Common pitfalls
<!-- bite: 295f2f55-5105-4e3a-9639-20a5b8898921 -->

1. **An `if` about roles in every route.** Write the rules once, and let the gate and the services ask.
2. **Believing a role that the client sends.** `"role": "admin"` in a sign-up is ignored. Roles come only from our database.
3. **A `default` line in the policy.** Then a new action quietly gets an answer that nobody thought about.
4. **Mixing up 401 and 403.** If a customer gets 401 for changing the menu, the phone sends them to log in again, and again.
5. **Removing a lock but leaving it in the docs.** Change both together.

## Check your understanding
<!-- bite: 94eefa13-e1c9-44ab-a511-96d5e45ea1b8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fa39a07e" -->
   A developer adds `ORDER_REFUND("order:refund")` to the `Action` enum, but forgets the line in the policy's switch. What happens?

   - [x] The project doesn't compile
   - [ ] Everybody may refund
   - [ ] Nobody may refund, and nothing warns us
   - [ ] Nothing, until somebody calls the route

   <details><summary>Answer</summary>

   A switch that returns a value must cover every constant, so the compiler stops and points at it.

   </details>

2. <!-- q: gap id="5cfb1150" answers="deny" -->
   Whatever the policy doesn't clearly allow is refused. This rule is called default ___.

   <details><summary>Answer</summary>

   Default deny.

   </details>

3. <!-- q: mcq id="cfa9b2b0" -->
   In Mama's table, which roles may do `menu:write`?

   - [x] staff and admin
   - [ ] admin only
   - [ ] everybody who is logged in
   - [ ] customer and staff

   <details><summary>Answer</summary>

   Staff and admin change the menu. Customers only read it.

   </details>

4. <!-- q: open id="db73f968" -->
   Why do we write the policy in one file, instead of an `if (role == STAFF)` in each route that needs it?

   <details><summary>Answer</summary>

   In one file you can read all the rules, check them with Mama, and change them once. Spread over many routes, one gets forgotten, and nobody can see the whole picture.

   </details>

5. <!-- q: mcq id="15f1844f" -->
   Somebody signs up with `{"email": "...", "name": "...", "password": "...", "role": "admin"}`. What role do they get?

   - [x] customer
   - [ ] admin, as they asked
   - [ ] none: the answer is `400`
   - [ ] staff

   <details><summary>Answer</summary>

   `SignupRequest` has no `role`, so that part is ignored. The database gives every new user the role `customer`.

   </details>

6. <!-- q: exact id="1e596051" answer="15" -->
   Five methods change the menu: add, restock many, restock one, change and remove. Each exists under `/menu`, `/v1/menu` and `/v2/menu`. How many routes need `@RequiresPermission(Action.MENU_WRITE)`?

   <details><summary>Answer</summary>

   5 × 3 = 15.

   </details>

## Practice
<!-- bite: 8ee1f238-d8fa-4a59-8645-85233d2ed190 -->

1. Add `ORDER_CANCEL("order:cancel")` to `Action`, and nothing else. Run `./mvnw compile` and read the error. Remove it again.
2. Log in as a customer and call `DELETE /v2/menu/1`. Make yourself staff in the database, and send `POST /v2/menu/1/restock` with the **same** token. Try the old `X-Staff-Key` too.
3. Remove the mark from one of the fifteen methods and run `RouteAuditTest`. Does the failure tell you which one? Put it back.

**Done when** you have seen the build stop, a 403 for the customer, a success for the staff member and a 401 for the old key.

## Before moving on
<!-- bite: 3340cd37-6e10-4058-81e5-f6e25a9470b3 -->

The rules are written once, they can't have holes, and the gate checks them. The shared key is gone.

But the biggest hole is still open: anybody can read Bayo's order. The gate can't help here. It runs *before* the order is loaded, so it can't know whose it is.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2: Whose Order Is It?]]. We check the owner where the order is loaded, and choose between 401, 403 and 404.

## Related
<!-- bite: 6b2e16aa-fda8-4b75-8ad8-7723dfa472cc -->

- [[backend/07-auth/05-authorization-1/index|Authorization 1]] in the core: roles and ownership in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Previous: Authentication 3]]

## About this lesson
<!-- bite: 4f1ca105-d0a1-4733-ab48-22485a913bf9 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All the tests pass. All fifteen routes were called as a customer (403), with the old staff key (401) and as staff (they work). The compile error is from a real build. Practice task 1 is the same error, seen by removing a line instead of adding an action; tasks 2 and 3 were run.
- **Level:** Intermediate. Lesson 30, part 1 of 2 on authorization, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers roles and permissions, one policy the compiler keeps complete, permission marks on routes, and replacing the shared staff key.
