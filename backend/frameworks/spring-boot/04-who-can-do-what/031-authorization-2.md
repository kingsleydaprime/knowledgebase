---
id: 5d71694d-1a10-4829-81de-e7122abf5172
---

# Authorization 2: Whose Order Is It?

**An ownership check decides by the thing itself, not just the role: a customer may read an order only if it's theirs.**

## Before you start
<!-- bite: a3cc8111-decb-48d9-899c-aca8633820a9 -->

You should have `Policy`, `Action` and `@RequiresPermission` from [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1]].

After this lesson you will be able to:

1. Check permission on *this particular* order, inside the service, where the order is loaded.
2. Make it hard to forget a check, by making services demand to know who's asking.
3. Choose between 401, 403 and 404 for a refusal, and know why the choice matters.
4. Change someone's role safely — and extend the docs pin from 35 to 36 in the open.

## What an ownership check is
<!-- bite: b742e36d-6310-4652-a7b2-ad562a56cf31 -->

The policy checks roles at the door. But Ada and Bayo are both customers, and Ada still can read order 7, which is Bayo's. So where does "is this order *yours*?" get checked, and what should Ada hear when it isn't? It needs the loaded order, so it can't happen before the order is fetched.

This is part 2 of 2. We move the check into the services, scope lists in the database, pick the right refusal, and handle role changes and what each role sees.

## Where we stopped
<!-- bite: 1e9feddc-95e9-406d-82fb-52395553b133 -->

Part 1 checks roles before a route runs, so a customer can't change the menu. But `GET /orders/7` still works for any logged-in customer: the gate only sees *that* someone is logged in (`@RequiresLogin`), not whose order it is. That hole has a name, **broken object level authorization**, and it's the number one risk on OWASP's list of API security risks.

## Terms used in this lesson
<!-- bite: 007f2938-3828-4685-ae47-c975a05b774c -->

1. **Ownership check**: This is deciding by the thing itself: "a customer may read an order *if it's theirs*". Rules that look at the thing, not only the role, are sometimes called **attribute-based**.
2. **Actor**: This is the person (or program) doing something. Services will take the actor as their first argument.

## Step 1: object-level checks, in the service
<!-- bite: 3a3c4e6f-ff3f-475d-8032-a58695c76a5d -->

Now the harder hole: Ada and order 7. A gate interceptor can't check it, because it runs *before* the order is loaded. It only knows someone is logged in, not whose order that is.

So the check goes where the order is loaded: the service. And here's the trick that makes it hard to forget: **every service method that touches protected data takes the actor as its first argument.** `OrdersService` (the `place` signature is Authentication 3's, unchanged; the rest gain their actor now):

```java
    public Order get(AuthUser actor, long orderId) {
        Order order = ordersRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        if (!policy.can(actor, Action.ORDER_READ, order.customerId())) {
            throw new OrderNotFoundException(orderId);
        }
        return order;
    }

    public CursorPage listOldestFirst(AuthUser actor, ListOrdersQuery query) {
        Long scopeCustomer = policy.can(actor, Action.ORDER_LIST_ALL)
                ? null : actor.id();
        return ordersRepository.listOldestFirst(query, scopeCustomer);
    }

    public Order changeStatus(AuthUser actor, long orderId, String status) {
        if (!policy.can(actor, Action.ORDER_UPDATE_STATUS)) {
            throw new NotAllowedException();
        }
        return ordersRepository.updateStatus(orderId, status)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    public KitchenSummary summary(AuthUser actor) {
        if (!policy.can(actor, Action.ORDER_LIST_ALL)) {
            throw new NotAllowedException();
        }
        return ordersRepository.summary();
    }
```

(`summary` keeps its `@Transactional(isolation = Isolation.REPEATABLE_READ, readOnly = true)` from Transactions and Isolation 1; `changeQuantity(actor, orderId, quantity)` gains the same first argument and reads the order under its existing `FOR UPDATE` lock before checking `ORDER_READ` against the loaded row — a customer editing *their own* pending order passes, anyone else's answers as if it did not exist. The transaction body is otherwise unchanged.)

Look at what this buys:

1. **You can't call `ordersService.get(orderId)` any more.** Java requires `get(actor, orderId)` — the compiler refuses the old call at every site. Every caller, today's REST route, the GraphQL API in GraphQL 1, a background job, has to say *who* is asking, and the check runs every time. You can forget an annotation on a route (the audit test watches that layer); you cannot forget an argument the compiler demands.
2. **Lists are scoped, not filtered afterwards.** A customer's list adds `customer_id = :customerId` to the **database query** (`listOldestFirst` gains the filter in its named-bind builder from Listing 2, applied only when the scope is non-null). We never load everyone's orders and then throw some away. A list filtered in Java is one bug away from leaking. (Legacy orders with no `customer_id` are invisible to customers and visible on the staff kitchen list — scoping means exactly what it says.)
3. **Ada gets 404 for Bayo's order, not 403.** More on that in a moment. Note the shape in `get`: missing and forbidden collapse into the *same* `OrderNotFoundException` — the two cases reach the advice indistinguishable, by construction.

The routes pass the resolved actor along, and gain their annotations in the same change (the audit's expected sets move with them — login-gated reads and quantity edits, permission-gated summary and status):

```java
    @GetMapping("/{orderId}")
    @RequiresLogin
    public Envelope<Order> getOrder(AuthUser currentUser, @PathVariable long orderId) {
        return new Envelope<>(ordersService.get(currentUser, orderId), null);
    }

    @GetMapping("/summary")
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public Envelope<KitchenSummary> summary(AuthUser currentUser) {
        return new Envelope<>(ordersService.summary(currentUser), null);
    }
```

(The `GET /orders` cursor list is `@RequiresLogin` now too — the open kitchen list from Listing 2 closes here: the cook's screen logs in as staff and gets every pending order; Ada's phone gets Ada's. One route, one policy, scoped in the database. `PATCH /orders/{orderId}/status` carries `@RequiresPermission(Action.ORDER_UPDATE_STATUS)`, checked again inside `changeStatus` above — gate and service agreeing is defence in depth, both answering the same `403 not-allowed`.)

## Step 2: 401, 403 or 404?
<!-- bite: 8751a923-e231-4a25-b78c-f8983b50ce2b -->

Three different "no"s, and clients treat them differently:

1. **401 Unauthorized**: "I don't know who you are." No token, or a bad one. The app should send the user to log in.
2. **403 Forbidden**: "I know who you are, and you're not allowed." A customer trying to change the menu. The app should say "you can't do that", not ask them to log in again.
3. **404 Not Found**: "There's no such thing, as far as you're concerned."

For Ada and Bayo's order, we use **404**, on purpose. A 403 would say "order 7 exists, but it's not yours", which tells Ada that order 7 is real, and lets an attacker count how many orders Mama Put gets a day by probing ids. A 404 tells her nothing she didn't know.

The rule of thumb: **if the person shouldn't even know the thing exists, answer 404. If the existence isn't secret, but the action is not allowed, answer 403.** The menu is public, so a customer trying to delete a dish gets 403. Orders are private, so other people's orders are 404.

(Ids that count up, 1, 2, 3, make probing easy even with 404s. Many APIs use random ids, like UUIDs, for private things, so there's nothing to count. That's defence in depth: the policy is what keeps Ada out; random ids just give attackers less to work with.)

## Seeing which refusal
<!-- bite: 4b9a4244-7f17-4206-82fb-79bce32be679 -->

The three questions, in the order the API asks them.

![Choosing the refusal: not logged in is 401 login-required; logged in but the thing is public and the action forbidden is 403 not-allowed, like a customer deleting a dish or reading the kitchen summary; someone else's private order is 404 order-not-found; the owner and staff both read at 200.](../../../images/sb5-ownership.svg)

## Step 3: changing roles, safely
<!-- bite: 4d4ebbae-4fee-4ea4-af87-9724f7882f74 -->

Mama needs to make new cooks into staff without touching `psql`. Add an admin route (one more operation — the docs pin moves to **36**, in this same change, and the audit's permission set grows by its mapping):

```java
package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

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
        return new Envelope<>(adminService.changeRole(currentUser, userId, input.parsed()), null);
    }
}
```

The input record parses its wire text at the door and refuses unknown roles in the door's vocabulary, rather than letting an enum conversion fail into a 500:

```java
package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;
import jakarta.validation.constraints.NotBlank;

public record RoleChange(@NotBlank String role) {

    public Role parsed() {
        try {
            return Role.of(role.trim().toLowerCase());
        } catch (IllegalArgumentException ex) {
            throw new BadRoleException();
        }
    }
}
```

(The parsing method is named `parsed()`, not `role()` — the component's own accessor already owns `role()`.) With `BadRoleException` one more three-line named class in `admin/` — kind `INVALID`, code `invalid-request`, message "role must be customer, staff or admin" — so an unknown role answers at the door in the door's vocabulary, never as a converter's 500:

And in `admin/AdminService.java`:

```java
package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.NotAllowedException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.RefreshTokensRepository;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.Action;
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

    public record RoleChangeResult(long id, String email, Role role) {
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
        return new RoleChangeResult(user.id(), user.email(), user.role());
    }
}
```

with their two refusals as small named classes in `admin/`, in the established shape:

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

(And `BadRoleException` from the `RoleChange` block above: kind `INVALID`, code `invalid-request`, message "role must be customer, staff or admin" — a third three-line file in the same package.)

Three details that matter:

1. **Role freshness, revisited.** The role is *also* inside the access token, from Authentication 2 — but Authentication 3's filter re-reads the row per request and takes the role from the database, so after Mama demotes a cook, his *next* request already resolves as customer. Revoking his refresh tokens (above) additionally stops him minting new tokens at all. Express's sibling relies on the revocation alone and lets the live token's claim run to expiry; ours pays one `SELECT` per token-carrying request to make the change immediate, and revokes anyway — belt and braces, each stated. If even that were too slow for some future dangerous action, the remaining lever is a per-action row check inside the service; name it when you reach for it.
2. **An admin can't demote themselves**, so Mama Put can never end up with zero admins by accident.
3. **Role changes are logged**, with who did it. Who changed permissions, and when, is exactly what you need to know after something goes wrong. In [[backend/frameworks/spring-boot/08-production/077-observability-1|Observability 1]] it becomes a proper audit log.

How does the first admin get made? Once, by hand: `UPDATE users SET role = 'admin' WHERE email = 'mama@example.com'`, or a one-off script. Never a route that anyone can call "if there are no admins yet". That route will be found.

The contract pin moves with it, derived in the open: `assertEquals(36, countOperations(document))` — 35 + `PATCH /admin/users/{userId}/role`.

## Step 4: what each role sees
<!-- bite: 9ff9288a-d3f3-4e78-b934-ce08213cdbf8 -->

Authorization can also decide *which fields* someone sees. Customers don't need `portionsLeft` (Mama would rather they didn't know the pot is nearly empty; it makes people rush), but the kitchen does.

The versioning presenters from [[backend/frameworks/spring-boot/03-designing-the-api-properly/022-versioning-1|Versioning 1]] are typed records with a fixed component list — a customer-shaped hole in a record is a `null` that must be omitted, not a missing key. So `portionsLeft` becomes a nullable `Integer` in both view records, omitted when null:

```java
public record DishV2View(
        long id, String name, Money price, boolean available,
        @JsonInclude(JsonInclude.Include.NON_NULL) Integer portionsLeft) {

    public static DishV2View of(Dish dish, boolean kitchenViewer) {
        return new DishV2View(dish.id(), dish.name(),
                new Money(dish.priceNaira() * 100, "NGN"),
                dish.available(), kitchenViewer ? dish.portionsLeft() : null);
    }
}
```

(`DishV1View` follows identically — its `portionsLeft` becomes `Integer` with the same annotation and overload. The existing one-argument `of(dish)` factories become the kitchen-viewer delegates or are replaced outright by their callers in this change; either way no route keeps serving the customer-visible pot count.)

Whether the viewer is kitchen is the policy's question, asked by the controller (which already holds the resolved `Optional<AuthUser>` — anonymous menu reads stay public, with no portions shown):

```java
        boolean kitchenViewer = currentUser
                .map(user -> policy.can(user, Action.MENU_WRITE))
                .orElse(false);
```

Same route, same data, different view. It's the policy again, deciding at the edge what each actor may see. (Whether Jackson honours `@JsonInclude` placed on a record component exactly as printed is on this batch's live-check list; the schema's property set is unchanged either way — `portionsLeft` remains a documented property, absent from a customer's JSON.)

## The Java in this lesson
<!-- bite: 935dc2cf-aaf2-495c-90fc-5d59f3ff4709 -->

1. **`get(AuthUser actor, long orderId)`**: The actor as a required first parameter is the whole "can't forget" design. Java's compiler refuses every un-actor'd call; there is no default to fall back on.
2. **`policy.can(actor, Action.ORDER_READ, order.customerId())`**: The owner travels as a plain `Long`, so `auth/`'s policy never imports `orders/`'s record shape — the service translates once, at the call it already makes.
3. **`Optional<AuthUser>` menu reads**: The resolver from Authentication 3 already supports it, so public routes can peek at an optional login (for the portions decision) without requiring one.
4. **`Integer portionsLeft` + `@JsonInclude(NON_NULL)`**: Absence expressed in the type system — a customer-shaped view is the same record with a null component the serializer omits.
5. **`users.updateRole(...)` returning `Optional<User>`**: The repository answers "the row after the change, or nothing" in its type; the service converts nothing-ness to `user-not-found` with `orElseThrow`, the boundary pattern from Data with PostgreSQL 2.

## Your project so far
<!-- bite: c457ae30-deaf-47c3-a6ff-6433879f81c9 -->

```text
mama-put/
├── openapi/openapi.json          ← regenerated: 36 operations (admin route added)
└── src/
    ├── test/java/com/mamaput/mamaput/
    │   └── RouteAuditTest.java   ← sets grown: 5 login, 18 permission, pin 36
    └── main/java/com/mamaput/mamaput/
        ├── admin/                              ← NEW feature package
        │   ├── AdminController.java          ← PATCH /users/{userId}/role (admin only)
        │   ├── AdminService.java             ← changeRole: no self-demotion, revoke, log
        │   ├── RoleChange.java               ← door record, role parsed at the boundary
        │   └── CannotDemoteSelfException.java · UserNotFoundException.java · BadRoleException.java
        ├── orders/
        │   ├── OrdersService.java            ← every method takes the actor first; scoped lists
        │   ├── OrdersRepository.java         ← listOldestFirst(query, customerId scope)
        │   └── OrdersController.java         ← login/permission annotations on every handler
        └── menu/
            ├── DishV1View.java · DishV2View.java ← portionsLeft nullable, viewer overloads
            └── MenuController.java · v1/ · v2/ ← Optional<AuthUser> + policy viewer decision
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 6a6e15d0-4537-430c-8bc7-8cba1645f0d1 -->

1. **Checking login but not ownership.** The number one API security bug. If a route takes an id, ask "whose is it?".
2. **Filtering lists in Java.** Scope the query. Don't load other people's data at all.
3. **403 for private things.** It confirms they exist. Use 404 when existence is secret.
4. **A "make me admin if none exists" route.** Bootstrap the first admin by hand.
5. **Forgetting which role source you trust.** This subject re-reads the row per request (instant demotion) *and* revokes refresh tokens on change. If you "optimise" to the token claim later, demotions silently wait for expiry — revisit the trade in writing when you do.
6. **Hiding a field by deleting the component.** Typed presenters keep their component list; a customer-invisible field is a null the serializer omits, not a second record shape to document.

## Check your understanding
<!-- bite: afe0b471-3636-4342-9c36-bf02f9a01ea8 -->

Try each one before you open the answer.

1. <!-- q: open id="09f1cb30" -->
   Why can't the gate interceptor stop Ada from reading Bayo's order?

   <details><summary>Answer</summary>

   The gate runs before the order is loaded. It only sees that *someone* is logged in, not whose order that is. The check needs the order's `customerId`, so it belongs where the order is loaded: the service, via `policy.can(actor, ORDER_READ, order.customerId())`.

   </details>

2. <!-- q: open id="e0534cf8" -->
   What stops a future developer from adding a GraphQL query that returns any order without a check?

   <details><summary>Answer</summary>

   `ordersService.get` requires the actor as its first argument and runs the policy inside. The GraphQL code has to call the service (it can't reach the repository directly without breaking the layering), so it has to pass an actor, and the check runs.

   </details>

3. <!-- q: exact id="1061dbac" answer="403" -->
   A customer calls `DELETE /v2/menu/1`. The menu is public. What status should they get?

   <details><summary>Answer</summary>

   403. The dish's existence isn't a secret; the action is what's not allowed. 404 is for things the person shouldn't know exist.

   </details>

4. <!-- q: exact id="fce57d13" answer="404" -->
   Ada (a customer) calls `GET /orders/7`, which is Bayo's order. What status should she get?

   <details><summary>Answer</summary>

   404. Telling her 403 would confirm order 7 exists; to her, someone else's order doesn't exist at all — missing and forbidden are the same `OrderNotFoundException` here.

   </details>

5. <!-- q: open id="94c06311" -->
   Mama demotes Tunde from staff to customer at 2:00 pm. Access tokens last 15 minutes. Until when can he still change the menu in this subject, and how does that differ from the Express sibling?

   <details><summary>Answer</summary>

   Not at all past 2:00. The filter re-reads the row per request, so his next request resolves as customer (and his refresh tokens were revoked, so he can't mint a staff token either). Express trusts the token's role claim until expiry with revocation as the mitigation.

   </details>

6. <!-- q: exact id="4b0de574" answer="36" -->
   The docs pin was 35 operations after Authentication 3. This lesson adds the admin role route. What does the contract test assert now?

   <details><summary>Answer</summary>

   36 = 35 + 1 (`PATCH /admin/users/{userId}/role`), derived and moved in the same change — and the route audit's permission set grows to match.

   </details>

## Practice
<!-- bite: e9b740fd-1f5f-4e96-b026-2f0e53e62777 -->

1. Add `order:cancel` to the policy: a customer may cancel **their own** order while it's still `pending`; staff may cancel any pending order. Write the enum constant *and* its switch case, the actor-taking service method, and `POST /orders/{orderId}/cancel`. Cancelling should give the portions back, in a transaction.
2. Write a service test (hand-built, the Wiring Dependencies shape) asserting Ada gets `OrderNotFoundException` for Bayo's order and her own order works. Write another that Ada's scoped list never contains anyone else's order.
3. Show `customerId` only to staff in order responses, through the same nullable-component presenter discipline as `portionsLeft`.

**Done when** Ada can cancel her own pending order and gets 404 for Bayo's, a cancelled order's portions are back on the menu, a customer cancelling a ready order gets 422, and both tests pass — with the compile-time completeness of the new action observed on the way (constant without case refuses to build).

## Before moving on
<!-- bite: c318870a-6293-43c5-8928-c1029dc0ed8b -->

Mama Put API now decides what everyone may do: a written policy, role checks on routes, ownership checks in services that can't be skipped, lists scoped in the database, and refusals that leak nothing.

But all of that assumes requests come from our own app, politely, one at a time. Out on the internet, nobody is polite. Someone will try 10,000 passwords against Ada's account. A browser page on another website will try to call our API with a customer's credentials. Someone will upload a "photo" of jollof that's actually a program. That's security.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1: Headers, CORS and Rate Limits]]. Security headers, what CORS is (and isn't), general and login rate limits, and trusting the proxy.

## Related
<!-- bite: 29de7bfd-5df8-4b40-8bfb-4e637953c5fb -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Previous: Authorization 1]]
- [[backend/07-auth/05-authorization-1/index|Authorization]] — the idea in any framework
- [[cybersecurity/index|Cybersecurity]] — the OWASP lists and the attacks behind them

## About this lesson
<!-- bite: 4aa16eb4-07d4-4c2f-9e09-13ce1dd4668a -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/029-authorization-2|Authorization 2: Whose Order Is It?]]. Written from that lesson in Spring idiom (actor-first service signatures the compiler enforces, database-scoped lists through Listing 2's named-bind builder, the owner passed to the policy as a plain `Long`, role freshness by per-request row re-read pinned against Express's claim-trusting token, nullable-component presenters for viewer-specific fields, and the admin route moving the pin 35 → 36 with the audit's sets grown in the same change), against the post-Authorization-1 state, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the refusal mapping (401/403/404), policy cells and inventory counts (36 operations; 5 login, 18 permission audit keys) were modelled in the batch diagram script — but no Maven compile in anger, no service behaviour, no Jackson null-omission on the presenter components and no HTTP answer was observed, there being no Spring jars locally and no network installs; `@JsonInclude` on record components and the audit pattern-string shapes head this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 31, part 2 of 2 on authorization, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers object-level checks in services that demand the actor, scoping lists in the database, choosing 401, 403 or 404, safe role changes (per-request freshness, refresh revocation, no self-demotion, logging, hand-bootstrapped first admin), and viewer-aware presenters.
