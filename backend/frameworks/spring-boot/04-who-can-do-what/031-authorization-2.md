---
id: 5d71694d-1a10-4829-81de-e7122abf5172
---

# Authorization 2: Whose Order Is It?

**An ownership check decides by the thing itself, not just the role: a customer may read an order only if it's theirs.**

## Before you start
<!-- bite: a3cc8111-decb-48d9-899c-aca8633820a9 -->

You should have `Policy`, `Action` and `@RequiresPermission` from [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1]].

After this lesson you will be able to:

1. Check who owns an order, in the place where the order is loaded.
2. Make that check hard to forget, with the compiler's help.
3. Choose between 401, 403 and 404 for a refusal.
4. Give Mama a safe way to change somebody's role.

## What an ownership check is
<!-- bite: b742e36d-6310-4652-a7b2-ad562a56cf31 -->

Ada and Bayo both wear green bands. Ada asks the helper: "What's in order 7?" The colour of her band doesn't settle it. The helper has to find order 7, read the name on it, and only then decide.

That's an ownership check. It needs the order itself, so it can't happen at the door. And if order 7 is Bayo's, what should Ada hear? "You may not see it" already tells her that it exists. We'll come to that.

This is part 2 of 2. At the end, customers see their own orders, the kitchen sees them all, and Mama can make a cook staff without touching the database.

## Where we stopped
<!-- bite: 1e9feddc-95e9-406d-82fb-52395553b133 -->

Part 1 protects the menu. The orders are still wide open: anybody can read, list and change every order, even without a login. Only *placing* one needs an account.

## Terms used in this lesson
<!-- bite: 007f2938-3828-4685-ae47-c975a05b774c -->

1. **Ownership check**: This is deciding by the thing itself: "a customer may read an order *if it's theirs*".
2. **Actor**: This is the person (or program) who wants to do something. Our services take the actor as their first argument.
3. **Scoping a list**: This means asking the database only for the rows this person may see.

## Step 1: the service asks who you are
<!-- bite: 3a3c4e6f-ff3f-475d-8032-a58695c76a5d -->

Our rule from now on: **every method in `OrdersService` takes the actor first.** Give the service the `Policy` through its constructor, and change these four methods:

```java
    public Order get(AuthUser actor, long orderId) {
        return ordersRepository.findById(orderId)
                .filter(order -> policy.can(actor, Action.ORDER_READ, order.customerId()))
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    public Order changeStatus(AuthUser actor, long orderId, String status) {
        if (!policy.can(actor, Action.ORDER_UPDATE_STATUS)) {
            throw new NotAllowedException();
        }
        return ordersRepository.updateStatus(orderId, status)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    @Transactional(isolation = Isolation.REPEATABLE_READ, readOnly = true)
    public KitchenSummary summary(AuthUser actor) {
        if (!policy.can(actor, Action.ORDER_LIST_ALL)) {
            throw new NotAllowedException();
        }
        return ordersRepository.summary();
    }

    public CursorPage listOldestFirst(AuthUser actor, ListOrdersQuery query) {
        Long customerId = policy.can(actor, Action.ORDER_LIST_ALL) ? null : actor.id();
        return ordersRepository.listOldestFirst(query, customerId);
    }
```

`get` replaces the old `getOrThrow`. Read it slowly: find the order, keep it only if this person may read it, and otherwise say "not found". A missing order and somebody else's order end in the same line, so they can't give different answers by accident.

`changeQuantity` gets the actor too, and one new line where it loads the order:

```java
                Order order = ordersRepository.findByIdForUpdate(orderId)
                        .filter(found -> policy.can(actor, Action.ORDER_READ, found.customerId()))
                        .orElseThrow(() -> new OrderNotFoundException(orderId));
```

Here we use one rule for two things: whoever may read an order may change its quantity. That fits today. If Mama ever wants to separate them, she needs a new action in the table.

**What does the actor argument buy us?** The old call, `get(orderId)`, no longer compiles. Whoever writes the next feature, a chat bot or a background job, has to say *who* is asking, and then the check runs. You can forget a mark on a route. You can't forget an argument.

## Step 1: lists come from the database already scoped
<!-- bite: 49eaec18-6335-410e-b4b0-adb6b6d8367d -->

`listOldestFirst` in the repository gets one more parameter. In `OrdersRepository`:

```java
    /** Only this customer's orders, or everybody's when customerId is null. */
    CursorPage listOldestFirst(ListOrdersQuery query, Long customerId);
```

In `PgOrdersRepository`, the query gets one more condition, before the one about the status:

```java
        if (customerId != null) {
            where.add("customer_id = :customerId");
            params.put("customerId", customerId);
        }
```

and in `InMemoryOrdersRepository`, one more filter:

```java
                .filter(order -> customerId == null || customerId.equals(order.customerId()))
```

Why not load all the orders and throw away the wrong ones in Java? Because then other people's orders are already in our hands, and one small mistake hands them out. It would also break the pages: a page of 20 might keep only 3.

Old orders without an owner are in nobody's list. Only the kitchen sees them.

## Step 1: the routes
<!-- bite: cee2a6d1-b3c7-4219-9d46-1c49cc91ac62 -->

Every order route now gets a mark, and passes the user on. In `OrdersController`:

```java
    @GetMapping("/{orderId}")
    @RequiresLogin
    public Envelope<Order> getOrder(AuthUser currentUser, @PathVariable long orderId) {
        return new Envelope<>(ordersService.get(currentUser, orderId), null);
    }

    @PatchMapping("/{orderId}/status")
    @RequiresPermission(Action.ORDER_UPDATE_STATUS)
    public Envelope<Order> changeStatus(AuthUser currentUser, @PathVariable long orderId,
                                        @Valid @RequestBody StatusChange input) {
        return new Envelope<>(ordersService.changeStatus(currentUser, orderId, input.status()), null);
    }

    @PatchMapping("/{orderId}")
    @RequiresLogin
    public Envelope<Order> changeQuantity(AuthUser currentUser, @PathVariable long orderId,
                                          @Valid @RequestBody ChangeQuantity input) {
        return new Envelope<>(ordersService.changeQuantity(currentUser, orderId, input.quantity()), null);
    }

    @GetMapping("/summary")
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public Envelope<KitchenSummary> summary(AuthUser currentUser) {
        return new Envelope<>(ordersService.summary(currentUser), null);
    }

    @Operation(summary = "List orders, oldest first")
    @GetMapping
    @RequiresLogin
    public Envelope<List<Order>> listOrders(AuthUser currentUser,
            @RequestParam(required = false)
            @Pattern(regexp = "pending|ready|collected",
                    message = "status must be pending, ready or collected") String status,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @Parameter(description = "The bookmark from meta.nextCursor. Leave it out for the first page.")
            @RequestParam(required = false) @Size(max = 200) String cursor) {
        // ...as before, but with ordersService.listOldestFirst(currentUser, query)
```

`placeOrder` stays as it was. For the summary and the status, the gate checks, and the service checks again. That's on purpose. The gate stops people early, and the service also protects callers that never pass the gate.

## Step 1: a test for the biggest hole
<!-- bite: d84f9da4-e7c1-4b43-a4cf-6e03decbcf31 -->

Save this as `OrderOwnershipTest.java` in the `orders` test folder:

```java
package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.NotAllowedException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.InMemoryMenuRepository;
import com.mamaput.mamaput.menu.MenuService;
import java.util.List;
import org.junit.jupiter.api.Test;

class OrderOwnershipTest {

    private static final AuthUser ADA = new AuthUser(1, Role.CUSTOMER);
    private static final AuthUser BAYO = new AuthUser(2, Role.CUSTOMER);
    private static final AuthUser COOK = new AuthUser(3, Role.STAFF);

    private final InMemoryMenuRepository menu = new InMemoryMenuRepository();
    private final OrdersService orders = new OrdersService(
            new InMemoryOrdersRepository(menu), new MenuService(menu), null, new Policy());
    private final Order adas = orders.place(ADA, new PlaceOrder(1, 2));
    private final Order bayos = orders.place(BAYO, new PlaceOrder(1, 1));

    @Test
    void customersOpenOnlyTheirOwnOrders() {
        assertEquals(adas, orders.get(ADA, adas.id()));
        assertThrows(OrderNotFoundException.class, () -> orders.get(ADA, bayos.id()));
        assertEquals(bayos, orders.get(COOK, bayos.id()));
    }

    @Test
    void listsHoldOnlyWhatYouMaySee() {
        ListOrdersQuery everything = ListOrdersQuery.of(null, 20, null);
        assertEquals(List.of(adas), orders.listOldestFirst(ADA, everything).items());
        assertEquals(List.of(adas, bayos), orders.listOldestFirst(COOK, everything).items());
    }

    @Test
    void customersCannotRunTheKitchen() {
        assertThrows(NotAllowedException.class, () -> orders.changeStatus(ADA, adas.id(), "ready"));
        assertThrows(NotAllowedException.class, () -> orders.summary(ADA));
    }
}
```

`OrdersServiceTest` needs one small change: pass `new Policy()` as the last argument of `new OrdersService(...)`.

## Step 2: 401, 403 or 404?
<!-- bite: 8751a923-e231-4a25-b78c-f8983b50ce2b -->

There are three ways to say no, and the phone reacts differently to each:

1. **401**: "I don't know who you are." The phone shows the login screen.
2. **403**: "I know you, and you may not do this." Logging in again won't help.
3. **404**: "There's no such thing, as far as you're concerned."

For Bayo's order, Ada gets **404**, on purpose. With a 403 she would learn that order 7 is real. Somebody could try every number and find out how many orders Mama Put sells in a day.

The rule: **if the person shouldn't even know it exists, say 404. If it's no secret, but they may not do this to it, say 403.** The menu is public, so a customer who tries to delete a dish gets 403. This is what we got:

```text
GET /orders/1      (Ada, but it's Bayo's)   404 order-not-found
GET /orders/1      (Bayo)                   200
DELETE /v2/menu/1  (Ada)                    403 not-allowed
```

One leak is left: our ids count up. When Ada places an order and gets number 1,204, she knows how many came before. Many APIs give private things a random id for that reason. It hides the count, but it doesn't replace the check.

## Seeing which refusal
<!-- bite: 4b9a4244-7f17-4206-82fb-79bce32be679 -->

Ask the questions from top to bottom, and stop at the first "no".

![Choosing the answer. First question: do we know who you are? If not, 401, please log in. Second question: may you know that this thing exists? If not, 404, there is no such order. Third question: may you do this to it? If not, 403, not allowed. If all three are yes, 200.](../../../images/sb5-ownership.svg)

## Step 3: Mama changes a role
<!-- bite: 4d4ebbae-4fee-4ea4-af87-9724f7882f74 -->

Until now, somebody had to open the database to make a cook staff. Let's give Mama a route, in a new `admin/` package. `admin/RoleChange.java` is what she sends:

```java
package com.mamaput.mamaput.admin;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

@JsonIgnoreProperties(ignoreUnknown = true)
public record RoleChange(
        @NotNull @Pattern(regexp = "customer|staff|admin",
                message = "role must be customer, staff or admin") String role) {
}
```

`admin/AdminController.java`:

```java
package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Admin")
@RestController
@RequestMapping("/admin")
public class AdminController {

    private final AdminService adminService;

    public AdminController(AdminService adminService) {
        this.adminService = adminService;
    }

    @PatchMapping("/users/{userId}/role")
    @RequiresPermission(Action.USER_CHANGE_ROLE)
    public Envelope<AdminService.RoleChangeResult> changeRole(
            AuthUser currentUser,
            @PathVariable long userId,
            @Valid @RequestBody RoleChange input) {
        return new Envelope<>(adminService.changeRole(currentUser, userId, Role.of(input.role())), null);
    }
}
```

`admin/AdminService.java`:

```java
package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.NotAllowedException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.RefreshTokensRepository;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import org.springframework.stereotype.Service;

@Service
public class AdminService {

    private final UsersRepository users;
    private final RefreshTokensRepository refreshTokens;
    private final Policy policy;

    public AdminService(UsersRepository users, RefreshTokensRepository refreshTokens, Policy policy) {
        this.users = users;
        this.refreshTokens = refreshTokens;
        this.policy = policy;
    }

    public record RoleChangeResult(long id, String email, String role) {
    }

    public RoleChangeResult changeRole(AuthUser actor, long userId, Role role) {
        if (!policy.can(actor, Action.USER_CHANGE_ROLE)) {
            throw new NotAllowedException();
        }
        if (userId == actor.id() && role != Role.ADMIN) {
            throw new CannotDemoteSelfException();
        }
        User user = users.updateRole(userId, role)
                .orElseThrow(() -> new UserNotFoundException(userId));
        refreshTokens.revokeAllForUser(userId);
        System.out.println("role-changed by=" + actor.id() + " user=" + userId + " role=" + role.wire());
        return new RoleChangeResult(user.id(), user.email(), user.role().wire());
    }
}
```

and its two refusals, `admin/CannotDemoteSelfException.java` and `admin/UserNotFoundException.java`:

```java
package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class CannotDemoteSelfException extends ApiException {

    public CannotDemoteSelfException() {
        super(ErrorKind.RULE_BROKEN, "cannot-demote-self",
                "You can't remove your own admin role. Ask another admin.");
    }
}
```

```java
package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class UserNotFoundException extends ApiException {

    public UserNotFoundException(long userId) {
        super(ErrorKind.NOT_FOUND, "user-not-found", "User " + userId + " was not found.");
    }
}
```

## Step 3: what makes it safe
<!-- bite: c6996027-4e2d-406c-ab8e-c9961aa87c51 -->

1. **It works at once.** The filter reads the role from the database on every request, so the next request already has the new role. We also cancel the refresh tokens, so the person logs in again on their phone and the app shows the right screens.
2. **Mama can't demote herself.** Otherwise one wrong tap leaves Mama Put with no admin. (With two admins there's still a tiny gap: each could demote the other at the same moment.)
3. **It's written down.** The log line says who changed whom. After something goes wrong, that's the first thing you'll look for. [[backend/frameworks/spring-boot/08-production/077-observability-1|Observability 1]] turns it into a proper log.

**And the very first admin?** Make that one by hand, once, in the database:

```sql
UPDATE users SET role = 'admin' WHERE email = 'mama@example.com';
```

Never write a route that says "if there's no admin yet, become one". Somebody will find it before Mama does.

## Step 4: different people see different fields
<!-- bite: 9ff9288a-d3f3-4e78-b934-ce08213cdbf8 -->

Mama doesn't want customers to see `portionsLeft`. When people see "3 left", they rush. The kitchen needs it, though.

So the same dish gets two faces. In `DishV2View`, the field may now be empty, and an empty one is left out of the JSON:

```java
        @Schema(description = "How many plates are cooked and not yet sold. Only kitchen staff see it.", example = "40")
        @JsonInclude(JsonInclude.Include.NON_NULL)
        Integer portionsLeft) {

    public static DishV2View of(Dish dish, boolean forKitchen) {
        return new DishV2View(dish.id(), dish.name(),
                new Money(dish.priceNaira() * 100, "NGN"),
                dish.available(), forKitchen ? dish.portionsLeft() : null);
    }
```

Do the same in `DishV1View`. Then the compiler shows you every place that must decide. The five methods that change the menu pass `true`, because only the kitchen gets there. The three that read it ask the policy. The menu stays open to everybody, so the user is `Optional`:

```java
    @GetMapping("/{dishId}")
    public Envelope<DishV2View> getDish(Optional<AuthUser> currentUser, @PathVariable long dishId) {
        boolean forKitchen = policy.can(currentUser, Action.MENU_WRITE);
        return new Envelope<>(DishV2View.of(menuService.getOrThrow(dishId), forKitchen), null);
    }
```

For that, `Policy` gets one more `can`, and each menu controller gets the policy through its constructor:

```java
    /** For routes that are open to everybody. Someone who isn't logged in has no permissions. */
    public boolean can(Optional<AuthUser> actor, Action action) {
        return actor.isPresent() && can(actor.get(), action);
    }
```

The same address, asked by Ada and then by Mama:

```text
{"data":{"id":1,"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},"available":true}}
{"data":{"id":1,"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},"available":true,"portionsLeft":38}}
```

`?fields=portionsLeft` doesn't help Ada either: she gets only the id. But remember this day when we add caching. One address now has two answers, and the kitchen's must never be saved and shown to a customer.

## Step 4: the docs and the counts
<!-- bite: bcc6f06e-e453-4ea3-bbf4-6d170f4ca081 -->

`Optional<AuthUser>` shows up in the API docs as something the client must send. Our checks caught that. Hide it in `OpenApiConfig` too:

```java
        // Optional is here for Optional<AuthUser>. Don't use Optional for a query parameter: it would be hidden too.
        SpringDocUtils.getConfig().addRequestWrapperToIgnore(AuthUser.class, Optional.class);
```

Mama's route makes 35 + 1 = 36, so change the number in `OpenApiContractTest` and in `RouteAuditTest`. In `RouteAuditTest`, both lists grow:

```java
    private static final Set<String> NEEDS_LOGIN = Set.of(
            "GET /auth/me",
            "GET /orders", "POST /orders", "GET /orders/{orderId}", "PATCH /orders/{orderId}");
```

```java
        assertEquals(Map.of(
                Action.MENU_WRITE, CHANGES_THE_MENU,
                Action.ORDER_LIST_ALL, Set.of("GET /orders/summary"),
                Action.ORDER_UPDATE_STATUS, Set.of("PATCH /orders/{orderId}/status"),
                Action.USER_CHANGE_ROLE, Set.of("PATCH /admin/users/{userId}/role")), permissions);
```

Before these changes, the test fails and names every route you touched. That's its job.

## The Java in this lesson
<!-- bite: 935dc2cf-aaf2-495c-90fc-5d59f3ff4709 -->

1. **`Optional.filter(...)`**: This keeps the value if the test is true, and otherwise gives an empty `Optional`. That's how "not yours" becomes the same as "not there".
2. **`condition ? null : actor.id()`**: The result goes into a `Long`, which can be `null`. A `long` can't.
3. **`Integer` with `@JsonInclude(NON_NULL)`**: `null` means "leave this out of the JSON".
4. **`Optional<AuthUser>` as a parameter**: The method says openly that maybe nobody is logged in.
5. **A record inside a class**: `RoleChangeResult` lives inside `AdminService`, because nothing else needs it.

## Your project so far
<!-- bite: c457ae30-deaf-47c3-a6ff-6433879f81c9 -->

```text
mama-put/
├── openapi/openapi.json                     ← made again: 36 operations
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── admin/                           ← NEW: Mama changes roles
    │   │   ├── AdminController.java · AdminService.java · RoleChange.java
    │   │   └── CannotDemoteSelfException.java · UserNotFoundException.java
    │   ├── auth/Policy.java                 ← + can(Optional<AuthUser>, …)
    │   ├── menu/                            ← portionsLeft only for the kitchen
    │   ├── orders/
    │   │   ├── OrdersService.java           ← every method takes the actor first
    │   │   ├── OrdersController.java        ← every route has a mark
    │   │   └── OrdersRepository.java · Pg… · InMemory…   ← lists can be scoped
    │   └── shared/OpenApiConfig.java        ← hides Optional<AuthUser>
    └── test/java/com/mamaput/mamaput/
        ├── orders/OrderOwnershipTest.java   ← NEW
        ├── orders/OrdersServiceTest.java    ← + new Policy()
        ├── RouteAuditTest.java              ← 5 with login, 18 with a permission, 36 in all
        └── OpenApiContractTest.java         ← 36
```

## Common pitfalls
<!-- bite: 6a6e15d0-4537-430c-8bc7-8cba1645f0d1 -->

1. **Checking the login but not the owner.** If a route takes an id, ask: whose is it?
2. **Filtering a list in Java.** Ask the database only for the rows this person may see.
3. **Answering 403 for a private thing.** It confirms that the thing exists.
4. **Hiding a field only on the phone.** Anybody can read the JSON. Leave it out on the server.
5. **A route that makes the first admin.** Do it once, by hand.

## Check your understanding
<!-- bite: afe0b471-3636-4342-9c36-bf02f9a01ea8 -->

Try each one before you open the answer.

1. <!-- q: open id="09f1cb30" -->
   Why can't the gate stop Ada from reading Bayo's order?

   <details><summary>Answer</summary>

   The gate runs before the order is loaded. It knows that Ada is logged in, but not whose order she's asking for. The check needs the owner, so it belongs in the service, where the order is loaded.

   </details>

2. <!-- q: open id="e0534cf8" -->
   Next month somebody adds a new way to read orders, and never looks at our policy. What makes sure the ownership check still runs?

   <details><summary>Answer</summary>

   They have to call `ordersService.get`, and it doesn't compile without an actor. The check is inside that method, so it always runs. (Unless they skip the service and use the repository directly. That's what code review is for.)

   </details>

3. <!-- q: exact id="1061dbac" answer="403" -->
   A customer calls `DELETE /v2/menu/1`. The menu is public. What status should they get?

   <details><summary>Answer</summary>

   403. Everybody knows the dish exists. They just may not delete it.

   </details>

4. <!-- q: exact id="fce57d13" answer="404" -->
   Ada, a customer, calls `GET /orders/7`, which is Bayo's order. What status should she get?

   <details><summary>Answer</summary>

   404. A 403 would tell her that order 7 exists.

   </details>

5. <!-- q: open id="94c06311" -->
   Mama's new route changes Tunde from staff to customer at 2:00 pm. His access token is valid until 2:15. Can he still change the menu at 2:05? And what happens when his phone tries to refresh?

   <details><summary>Answer</summary>

   No. The role comes from the database on every request, so at 2:05 he gets `403 not-allowed`. His refresh tokens were cancelled too, so at 2:15 his phone has to ask him to log in again.

   </details>

6. <!-- q: exact id="4b0de574" answer="36" -->
   The API had 35 operations. This lesson adds one route, to change a role. What number does the contract test expect now?

   <details><summary>Answer</summary>

   35 + 1 = 36.

   </details>

## Practice
<!-- bite: e9b740fd-1f5f-4e96-b026-2f0e53e62777 -->

1. Remove the `.filter(...)` line from `get` and run `OrderOwnershipTest`. Then do the same in the list. Put both back.
2. Let customers cancel: `POST /orders/{orderId}/cancel`, with a new action `order:cancel`. A customer may cancel their own pending order, and staff any pending one. The portions go back on the menu, in the same transaction. You'll need a new status, so look at the `CHECK` in the migration that made the `orders` table.
3. Show `customerId` in an order only to staff, the way we did with `portionsLeft`.

**Done when** the tests caught both holes, Ada can cancel her own order but gets 404 for Bayo's, the portions are back, and a ready order can't be cancelled.

## Before moving on
<!-- bite: c318870a-6293-43c5-8928-c1029dc0ed8b -->

Mama Put now decides what each person may do: at the door by role, and in the service by owner. Lists hold only what you may see, and our refusals give nothing away.

But all of this assumes that requests come politely, one at a time, from our own app. Out on the internet, somebody will try 10,000 passwords on Ada's account. Another website will try to call our API from a customer's browser.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1: Headers, CORS and Rate Limits]]. We limit how often each person may try, and decide which websites may call us.

## Related
<!-- bite: 29de7bfd-5df8-4b40-8bfb-4e637953c5fb -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Previous: Authorization 1]]
- [[backend/07-auth/05-authorization-1/index|Authorization]]: the idea in any framework
- [[cybersecurity/index|Cybersecurity]]: the OWASP lists, and the attacks behind them

## About this lesson
<!-- bite: 4aa16eb4-07d4-4c2f-9e09-13ce1dd4668a -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All the tests pass. Every order route was called without a login, as Ada, Bayo, staff and admin, and the answers shown are from a real run. We removed the owner check, the scoped list, the hidden field and the cancelled refresh tokens on purpose, and the checks noticed each one. Practice task 1 was run too; tasks 2 and 3 were not.
- **Level:** Intermediate. Lesson 31, part 2 of 2 on authorization, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers ownership checks in services that demand the actor, scoped lists, choosing between 401, 403 and 404, changing roles safely, and fields that only some people see.
