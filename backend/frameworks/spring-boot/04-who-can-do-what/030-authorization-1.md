---
id: 795b7acd-702b-45f9-aa2a-f3406048e350
---

# Authorization 1: One Policy, Checked at the Door

**Authorization is deciding what a logged-in person is allowed to do: which routes they may call, and which particular things they may see or change.**

## Before you start
<!-- bite: 96d69cd7-a204-4b89-b945-323ec84ae18a -->

You should have accounts, access tokens, `AuthUser` parameters and the gate interceptor from [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3]], including its Practice task that promoted a user to `"staff"` in the database.

After this lesson you will be able to:

1. Describe who may do what as a small set of roles and permissions, written in one place.
2. Turn that table into a typed policy whose gaps the compiler catches — Java's exhaustive switch doing the job other subjects' `Record` types and runtime tests do.
3. Check "may this person call this route at all?" with a permission annotation, and retire the shared staff key for good.

## What authorization is
<!-- bite: af0090e6-a1cd-48a3-b960-3e46ed105434 -->

We know who's calling now. But knowing it's Ada doesn't say what Ada may do. So where do the rules about who may do what live, and how does a route check them? Authentication asked "who are you?"; authorization asks "and are *you* allowed to do *this*?". In a shared document, it's the difference between "you're logged in to Google" and "you can view this doc but not edit it".

This is part 1 of 2. Here we write the policy and check it at the door of each route. Part 2 checks the particular order, inside the service, and chooses the right refusal.

## Where we stopped
<!-- bite: 6c7d9ceb-0182-499e-9d39-efa22322f475 -->

Authentication 3 ended with two holes:

1. **Ada can read Bayo's order.** She's logged in, so `GET /orders/7` works for her, even though order 7 is Bayo's. (Part 2's hole.)
2. **Every staff member can do everything.** The cook who started yesterday can delete the whole menu, or (once we add it) make himself an admin.

The first hole has a famous name. When an API checks that you're logged in, but not that the *thing* you asked for is yours, attackers just change the id in the URL and walk through everyone's data. It's called **broken object level authorization**, and it's the number one risk on OWASP's (Open Web Application Security Project's) list of API security risks. Real companies have leaked millions of records this way, by counting `/orders/1`, `/orders/2`, `/orders/3`.

## Think of it like this
<!-- bite: dc3e2c84-365b-4e8f-b159-a56fd7126e9d -->

At Mama Put, everyone who comes in has a wristband now (Authentication 1–3). But wristbands have colours:

1. **Green** for customers. You can order food and ask about **your own** order.
2. **Blue** for kitchen staff. You can see every order, mark them ready, and change the menu.
3. **Gold** for Mama herself. Everything, including giving people blue wristbands.

When Ada (green) asks "where's order 7?", the helper doesn't just check she has *a* wristband. She checks the colour, and then checks that order 7 is Ada's. If it's Bayo's, she says "I don't know any order 7", so Ada doesn't even learn it exists.

**Where the picture stops working.** A helper might forget to check once, on a busy day. In code we make forgetting hard, by building the check into the only way to reach the data — and by making the policy itself impossible to leave half-written (Step 1).

## Terms used in authorization
<!-- bite: 5bad8600-b8dc-481a-89c9-4104d7606fb8 -->

1. **Role**: This is a named group of permissions, like `customer`, `staff` or `admin`. Each user has one.
2. **Permission**: This is also called an **action**. It's one thing someone may do, written like `order:read` or `menu:write`.
3. **Role-based access control**: This is also called **RBAC**. It means deciding permissions by role: "staff may write the menu".
4. **Policy**: This is the written-down set of rules: who may do what, under which conditions. Ours is one file.
5. **Default deny**: This is the rule that anything not explicitly allowed is refused.

## Step 1: write the policy down, in one place
<!-- bite: 832ddd3c-0698-48b8-afd1-7081fa032490 -->

Before code, write the table. This is the conversation to have with Mama, not with the compiler:

| Action | customer | staff | admin |
|---|---|---|---|
| read the menu | yes (even logged out) | yes | yes |
| `menu:write` (add, change, remove dishes) | no | yes | yes |
| `order:place` | yes | yes | yes |
| `order:read` one order | **only their own** | yes | yes |
| `order:list` | **only their own** | all | all |
| `order:update-status` | no | yes | yes |
| `user:change-role` | no | no | yes |

Then turn the table into code, exactly. The actions are an enum — its constants *are* the action vocabulary, each carrying its wire spelling (the same shape `Role` already uses):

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

And the rules, as one switch expression — the Java spelling of the siblings' policy tables. Read what the compiler does for us here, because it replaces two different mechanisms in two sibling subjects: Express's `Record<Action, Rule>` (a missing rule is a type error) and Flask's runtime `policy_gaps()` test (Python has no such type, so a test enumerates the gaps). A switch *expression* over an enum must cover every constant or it does not compile — add `REFUND("order:refund")` to `Action` and forget its case, and `./mvnw compile` refuses the project. Java gives this subject the compile-time gate for free; the audit test in Step 2 is still needed for the *route* layer, which no switch can see.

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

Three things make this good:

1. **It's the table.** Mama could read the switch and check it against what she said. When she changes her mind, one case changes.
2. **The switch expression cannot have gaps.** An unhandled action is a compile error, caught before anything runs — the exhaustive-switch equivalent of Express's `Record<Action, Rule>`, arrived at by Java's own rules rather than a checked mapping type.
3. **`owns` is careful about `null`.** Orders placed before Authentication 3 have no `customerId`. No real user has an empty id today, so comparing would *probably* be fine. But a permission rule should never rest on "that can't happen". If the order has no owner, `owns` says no, out loud. (The owner travels as a plain `Long`, not the `Order` record: `auth/` asking about an order's owner need not depend on `orders/`'s whole shape — the service passes `order.customerId()`.)

Note the two `can` shapes already: the role-only half the route gate uses in this lesson, and the owner-aware half part 2's services will use. `ORDER_LIST` answers `true` here for any logged-in actor — scoping a customer's list to their own rows is the service's query job (part 2), not this switch's.

## Seeing the policy
<!-- bite: 1d01f987-2b54-4da4-abd6-235d8f7651de -->

One table, one file, asked from two places. This lesson builds the left path; part 2 builds the right one.

![One policy asked from two places: the table agreed with Mama becomes an Action enum and an exhaustive switch in Policy, the gate interceptor asks can() with the role alone before a menu write runs across its fifteen mappings, and ordersService will ask it again with the loaded order inside the service in the next lesson.](../../../images/sb5-policy.svg)

## Step 2: route-level checks, as an annotation — and the staff key retired
<!-- bite: 5d59c9b2-c474-4bdc-98ab-7d7479bc65f3 -->

Some checks only need the role: "may this person write the menu at all?". Those fit the gate interceptor from Authentication 3, which gains a second annotation to read (`auth/RequiresPermission.java`, carrying the action as an enum value — not a string someone can mistype):

```java
package com.mamaput.mamaput.auth;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface RequiresPermission {
    Action value();
}
```

The gate's new branch (the interceptor gains `Policy` by constructor injection; the login branch and the bad-token stash from Authentication 3 are unchanged):

```java
        AuthUser currentUser =
                (AuthUser) request.getAttribute(AuthenticateFilter.CURRENT_USER);
        RequiresPermission permission = method.getMethodAnnotation(RequiresPermission.class);
        if (permission != null) {
            if (currentUser == null) {
                throw new LoginRequiredException();
            }
            if (!policy.can(currentUser, permission.value())) {
                throw new NotAllowedException();
            }
        }
```

with the refusal in the door's vocabulary — kind `FORBIDDEN` was declared in Errors 1 beside `UNAUTHENTICATED`, and this is its first spend:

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

And on the handlers — one representative from `MenuV2Controller` (the pattern repeats on all five write methods of all three menu controllers, fifteen mappings in all):

```java
    @PostMapping
    @RequiresPermission(Action.MENU_WRITE)
    public ResponseEntity<Envelope<DishV2View>> addDish(@Valid @RequestBody NewDishV2 input) { /* ... */ }
```

Read the route and the permission is right there. Anyone reviewing the code can see what protects it.

Finally, the stand-in guard is **deleted**, in this same change:

1. `KitchenOnlyInterceptor.java` goes (its `X-Staff-Key` check, its write-it-yourself 401 body, and Authentication 3's transitional `POST /orders` pass with it), along with `WebConfig`'s registration of it. Interceptors remaining: the gate (`/**`), deprecation, choose-version — in that registration order (gate first now: an unauthenticated call to a retired v1 write learns "login first", not "version retired"; the order is a stated choice, visible in one file).
2. The retirement is a **breaking change for clients, said out loud**: the code `kitchen-only` no longer exists. A cook with no token now gets `401 login-required`; a customer with a token gets `403 not-allowed`. The phone team updates its handling in this change, not after it.
3. `OpenApiConfig` loses the `staffKey` scheme in the same edit (the document never describes a guard the code no longer has) and the menu writes' `@SecurityRequirement` names `bearerAuth` instead. The operation pin does not move — no operations are added — but the contract test's scheme expectations change with the document.

The route audit grows to match, in the same commit: the permission-annotated handlers are a second expected set (all fifteen menu-write mappings, enumerated from the inventory), required disjoint from the login set, with every handler still classified exactly once:

```java
    private static final Set<String> EXPECTED_PERMISSION = Set.of(
            "POST /menu", "POST /menu/restock", "POST /menu/{dishId}/restock",
            "PATCH /menu/{dishId}", "DELETE /menu/{dishId}",
            "POST /v1/menu", "POST /v1/menu/restock", "POST /v1/menu/{dishId}/restock",
            "PATCH /v1/menu/{dishId}", "DELETE /v1/menu/{dishId}",
            "POST /v2/menu", "POST /v2/menu/restock", "POST /v2/menu/{dishId}/restock",
            "PATCH /v2/menu/{dishId}", "DELETE /v2/menu/{dishId}");
```

5 writes × 3 mounts = 15. Remove one annotation and the audit names the mapping; add a sixth write operation to one menu controller and the count (35) *and* both sets redden until the change is classified deliberately.

## The Java in this lesson
<!-- bite: 2ef950a9-fb59-4fa3-8b71-3e6dc6476431 -->

1. **An exhaustive switch expression over an enum**: `return switch (action) { ... }` must cover every constant — Java 21 refuses to compile a partial one. That is the completeness gate (the statement-switch spelling, by contrast, may fall through silently, which is why the expression form matters).
2. **`case MENU_WRITE, ORDER_UPDATE_STATUS, ORDER_LIST_ALL -> isStaff(actor)`**: Multiple constants per branch — the table's repeated "staff and up" rows written once. Enum constants compare by identity, so `==` on `Role` is the correct, null-safe test.
3. **`customerId.longValue() == actor.id()`**: Unboxing made explicit where a `Long` meets a `long` — the `null` case is already excluded by the `&&` short-circuit, and this spelling says where.
4. **`Action` as the annotation value type**: `@RequiresPermission(Action.MENU_WRITE)` cannot be mistyped into a string no rule handles; the annotation's value set is the enum, checked at compile time.

## Your project so far
<!-- bite: 15841e6a-fb66-4b4c-a508-2b838e5db5e9 -->

```text
mama-put/
├── openapi/openapi.json          ← regenerated: staffKey scheme removed, bearerAuth named
└── src/
    ├── test/java/com/mamaput/mamaput/
    │   └── RouteAuditTest.java   ← + EXPECTED_PERMISSION (15 menu writes), sets disjoint
    └── main/java/com/mamaput/mamaput/
        ├── shared/
        │   ├── WebConfig.java             ← kitchen registration DELETED; gate first
        │   └── KitchenOnlyInterceptor.java ← DELETED (staff key retired)
        ├── auth/
        │   ├── Action.java                ← NEW: the seven-action enum
        │   ├── Policy.java                ← NEW: exhaustive switch can(actor, action[, owner])
        │   ├── RequiresPermission.java    ← NEW: the gate's second annotation
        │   ├── NotAllowedException.java   ← NEW: FORBIDDEN not-allowed
        │   └── GateInterceptor.java       ← + permission branch (Policy injected)
        └── menu/
            ├── MenuController.java · v1/MenuV1Controller.java · v2/MenuV2Controller.java
            │                            ← @RequiresPermission(MENU_WRITE) on all 15 writes
```

Only the new, changed and deleted files are shown.

## Common pitfalls
<!-- bite: 295f2f55-5105-4e3a-9639-20a5b8898921 -->

1. **Checks scattered through route files.** Write the policy once, and have the gate and the services ask it.
2. **Trusting the role from the request body.** `{"role": "admin"}` in a signup body must be ignored (unknown-field stripping does this). Roles come only from your database.
3. **A statement switch where an expression switch was needed.** `switch (action) { case ... }` as a statement compiles with missing cases and falls through; the *expression* is exhaustive or refuses. The completeness gate is the spelling.
4. **Permission strings at call sites.** `"menu:write"` typed in fifteen places drifts into `"menu-write"` in the sixteenth. The enum value is checked at compile time; the string never appears outside `Action`.
5. **Deleting a guard and leaving its description.** The `staffKey` OpenAPI scheme, the docs, and any client handling of `kitchen-only` must change in the same commit as the interceptor's deletion, or the document advertises a door that no longer exists.

## Check your understanding
<!-- bite: 94eefa13-e1c9-44ab-a511-96d5e45ea1b8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fa39a07e" -->
   A developer adds `ORDER_REFUND("order:refund")` to the `Action` enum but forgets its switch case. What happens?

   - [x] `./mvnw compile` refuses the project: the switch expression is not exhaustive
   - [ ] Refunds are allowed for everyone
   - [ ] Refunds are refused for everyone at run time
   - [ ] Nothing until someone calls the route

   <details><summary>Answer</summary>

   A switch expression over an enum must cover every constant. The missing case is a compile error — Java's spelling of Express's `Record<Action, Rule>` completeness, without Flask's runtime gaps test.

   </details>

2. <!-- q: gap id="5cfb1150" answers="deny" -->
   Anything the policy doesn't explicitly allow is refused. This rule is called default ___.

   <details><summary>Answer</summary>

   Default deny.

   </details>

3. <!-- q: mcq id="cfa9b2b0" -->
   In the policy table, which roles may do `menu:write`?

   - [x] staff and admin
   - [ ] admin only
   - [ ] everyone logged in
   - [ ] customer and staff

   <details><summary>Answer</summary>

   Staff and admin may change the menu; customers may only read it (`isStaff`).

   </details>

4. <!-- q: open id="db73f968" -->
   Why write the policy as one table in one file, instead of an `if (role == STAFF)` in each route that needs it?

   <details><summary>Answer</summary>

   So the rules are in one place you can read, check with Mama, and change once. Checks scattered through route files get missed, drift apart, and can't be reviewed as a whole.

   </details>

5. <!-- q: mcq id="15f1844f" -->
   A signup body arrives with `{"email": "...", "password": "...", "role": "admin"}`. What role does the new user get?

   - [x] customer: the record declares no `role`, unknown fields are stripped, and new users start as customers
   - [ ] admin, as asked
   - [ ] `400`, because role is not allowed in the body
   - [ ] staff, as a middle ground

   <details><summary>Answer</summary>

   `SignupRequest` has no `role` component and strips unknown fields; `UsersRepository.create` always writes `customer`. Roles come only from our database.

   </details>

6. <!-- q: exact id="1e596051" answer="15" -->
   Menu writes carry `@RequiresPermission(MENU_WRITE)` on every mount. How many handler mappings does the audit's permission set pin?

   <details><summary>Answer</summary>

   15: five write operations (add, restock batch, restock one, change, remove) under each of the legacy, v1 and v2 mounts.

   </details>

## Practice
<!-- bite: 8ee1f238-d8fa-4a59-8645-85233d2ed190 -->

1. Add `ORDER_CANCEL` handling to the policy's vocabulary only if you can also write its case — then remove the case (keep the constant) and watch `./mvnw compile` refuse the project. Restore, then remove both.
2. Log in as a customer and call `POST /v2/menu` (token in hand, no staff key anywhere). Then promote the same user to staff in the database and call it again with the *same* token.

**Done when** the compile refusal in step 1 is observed and restored, the customer gets `403 not-allowed`, and the promoted user's existing token writes successfully — re-read role, observed end to end.

## Before moving on
<!-- bite: 3340cd37-6e10-4058-81e5-f6e25a9470b3 -->

The rules are written down once, typed so they can't have gaps, and checked at the door of every route that needs a role. The staff key is deleted; `401` means "log in", `403` means "not you".

But the biggest hole is still open: Ada can read Bayo's order. A gate interceptor can't see whose order it is, because it runs before the order is loaded.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2: Whose Order Is It?]]. Ownership checks inside services that demand the actor, lists scoped in the database, and the choice between 401, 403 and 404.

## Related
<!-- bite: 6b2e16aa-fda8-4b75-8ad8-7723dfa472cc -->

- [[backend/07-auth/05-authorization-1/index|Authorization 1]] in the core: roles and ownership in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Previous: Authentication 3]]

## About this lesson
<!-- bite: 4f1ca105-d0a1-4733-ab48-22485a913bf9 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Authorization 1: One Policy, Checked at the Door]]. Written from that lesson in Spring idiom (the policy table as an `Action` enum plus an exhaustive switch expression — Java's compile-time completeness replacing Express's `Record<Action, Rule>` and Flask's runtime `policy_gaps()` test, stated aloud — route checks as a `@RequiresPermission` annotation read by the gate interceptor, the fifteen menu-write mappings across three mounts enumerated in the startup audit, and `KitchenOnlyInterceptor` deleted in the same change as its OpenAPI scheme), against the post-Authentication-3 state, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 (the exhaustive-switch refusal itself exercised in the scratch harness: a switch missing a case does not compile), and the 21 policy cells and 15-mapping permission set were modelled in the batch diagram script — but no Maven compile in anger, no interceptor dispatch, no HTTP answer and no audit run against a real context was observed, there being no Spring jars locally and no network installs. Lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 30, part 1 of 2 on authorization, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers roles and permissions, a typed policy with compile-time completeness via exhaustive switch, default deny, permission annotations on routes, the staff-key retirement, and the audit's permission set.
