---
id: ae6e523a-df4b-40c5-8433-b0aca9960551
---

# Authorization 1: One Policy, Checked at the Door

We know who's calling now. But knowing it's Ada doesn't say what Ada may do. So where do the rules about who may do what live, and how does a route check them?

## Before you start
<!-- bite: 7eb09701-9762-4f27-bd81-b38d9b9aa647 -->

You should have accounts, access tokens and `req.user` from [[backend/frameworks/express/04-who-can-do-what/026-authentication-3|Authentication 3]], including its practice task that gave the kitchen a `"staff"` role.

After this lesson you will be able to:

1. Describe who may do what as a small set of roles and rules, written in one place.
2. Turn that table into a typed policy that can't have gaps.
3. Check "may this person call this route at all?" with a middleware.

## What authorization is
<!-- bite: 10a936cd-f467-4a47-8dcb-2d9c5ddf4610 -->

**Authorization is deciding what a logged-in person is allowed to do: which routes they may call, and which particular things they may see or change.** Authentication asked "who are you?"; authorization asks "and are *you* allowed to do *this*?". In a shared document, it's the difference between "you're logged in to Google" and "you can view this doc but not edit it".

This is part 1 of 2. Here we write the policy and check it at the door of each route. Part 2 checks the particular order, inside the service, and chooses the right refusal.

## Where we stopped
<!-- bite: 56ebd58a-5652-4526-a39f-cd09d2e2c29b -->

Authentication 3 ended with two holes:

1. **Ada can read Bayo's order.** She's logged in, so `GET /v2/orders/7` works for her, even though order 7 is Bayo's.
2. **Every staff member can do everything.** The cook who started yesterday can delete the whole menu, or (once we add it) make himself an admin.

The first hole has a famous name. When an API checks that you're logged in, but not that the *thing* you asked for is yours, attackers just change the id in the URL and walk through everyone's data. It's called **broken object level authorization**, and it's the number one risk on OWASP's list of API security risks. Real companies have leaked millions of records this way, by counting `/orders/1`, `/orders/2`, `/orders/3`.

## Think of it like this
<!-- bite: e003b0c3-f721-4541-a54b-f793dfa585b4 -->

At Mama Put, everyone who comes in has a wristband now (Authentication 1–3). But wristbands have colours:

1. **Green** for customers. You can order food and ask about **your own** order.
2. **Blue** for kitchen staff. You can see every order, mark them ready, and change the menu.
3. **Gold** for Mama herself. Everything, including giving people blue wristbands.

When Ada (green) asks "where's order 7?", the helper doesn't just check she has *a* wristband. She checks the colour, and then checks that order 7 is Ada's. If it's Bayo's, she says "I don't know any order 7", so Ada doesn't even learn it exists.

**Where the picture stops working.** A helper might forget to check once, on a busy day. In code we make forgetting hard, by building the check into the only way to reach the data.

## Terms used in authorization
<!-- bite: f79a8ddb-597b-4ad0-8484-a6fca81ddbab -->

1. **Role**: This is a named group of permissions, like `customer`, `staff` or `admin`. Each user has one.
2. **Permission**: This is also called an **action**. It's one thing someone may do, written like `order:read` or `menu:write`.
3. **Role-based access control**: This is also called **RBAC**. It means deciding permissions by role: "staff may write the menu".
4. **Policy**: This is the written-down set of rules: who may do what, under which conditions. Ours is one file.
5. **Default deny**: This is the rule that anything not explicitly allowed is refused.

## Step 1: write the policy down, in one place
<!-- bite: 1d2dd119-f7bc-4834-abe1-e05dc33d3af9 -->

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

Then turn the table into code, exactly. `src/auth/policy.ts`:

```ts
import type { AuthUser } from "./auth.types.ts";

export type Action =
  | "menu:write"
  | "order:place"
  | "order:read"
  | "order:list"
  | "order:list-all"
  | "order:update-status"
  | "user:change-role";

type Resource = { customerId?: string | null };
type Rule = (actor: AuthUser, resource?: Resource) => boolean;

const isStaff = (actor: AuthUser) => actor.role === "staff" || actor.role === "admin";
const owns = (actor: AuthUser, resource?: Resource) =>
  resource?.customerId != null && resource.customerId === actor.id;

const RULES: Record<Action, Rule> = {
  "menu:write": isStaff,
  "order:place": () => true,
  "order:read": (actor, order) => isStaff(actor) || owns(actor, order),
  "order:list": () => true,
  "order:list-all": isStaff,
  "order:update-status": isStaff,
  "user:change-role": (actor) => actor.role === "admin",
};

export function can(actor: AuthUser, action: Action, resource?: Resource): boolean {
  return RULES[action](actor, resource);
}
```

Three things make this good:

1. **It's the table.** Mama could read `RULES` and check it against what she said. When she changes her mind, one line changes.
2. **`Record<Action, Rule>` means every action must have a rule.** Add a new action to the `Action` type and forget its rule, and TypeScript refuses to compile. You can't accidentally leave an action unguarded.
3. **`owns` is careful about `null`.** Orders placed before Authentication 3 have no `customerId`. No real user has an empty id today, so comparing would *probably* be fine. But a permission rule should never rest on "that can't happen". If the order has no owner, `owns` says no, out loud.

## Seeing the policy
<!-- bite: 32dedb36-baea-40a7-bc70-4c350ba2bca7 -->

One table, one file, asked from two places. This lesson builds the left path; part 2 builds the right one.

![One policy asked from two places: the table agreed with Mama becomes RULES in policy.ts, can(actor, action, resource) looks the rule up, requirePermission asks it before a route runs using only the role, and ordersService.get asks it after loading the order to see if it is theirs](../../../images/ex-policy.svg)

## Step 2: route-level checks, as middleware
<!-- bite: 99f0aea9-040b-4b00-a9c7-ae5734195b95 -->

Some checks only need the role: "may this person write the menu at all?". Those fit naturally as middleware, before the route runs:

```ts
// src/auth/require-permission.ts
import type { Request, Response, NextFunction } from "express";
import { can } from "./policy.ts";
import type { Action } from "./policy.ts";
import { AppError } from "../shared/errors.ts";

export function requirePermission(action: Action) {
  return (req: Request, res: Response, next: NextFunction) => {
    if (!req.user) throw new AppError("unauthenticated", "login-required", "Please log in first.");
    if (!can(req.user, action)) {
      throw new AppError("forbidden", "not-allowed", "You don't have permission to do this.");
    }
    next();
  };
}
```

And `kitchenOnly`, the staff key from Middleware, is finally deleted:

```ts
router.post("/", requirePermission("menu:write"), async (req, res) => { ... });
router.patch("/:id", requirePermission("menu:write"), async (req, res) => { ... });
router.delete("/:id", requirePermission("menu:write"), async (req, res) => { ... });
```

Read the route and the permission is right there. Anyone reviewing the code can see what protects it.

## The TypeScript in this lesson
<!-- bite: e12fed12-1257-40ff-8212-227ef0885235 -->

1. **`type Rule = (actor: AuthUser, resource?: Resource) => boolean`**: A type that describes a *function*: it takes an actor and maybe a resource, and gives back true or false. Every rule in the policy has this shape.
2. **`Record<Action, Rule>`**: An object with exactly one rule for every action. Missing one is a compile error. This is how the policy can't have gaps.
3. **`RULES[action](actor, resource)`**: Look up the rule for this action, then call it. Square brackets read a field whose name is in a variable.
4. **`const owns = (actor, resource?) => ...`** and **`"order:place": () => true`**: Rules are plain functions. A rule that ignores its arguments and returns `true` means "everyone may".

## Your project so far
<!-- bite: a7712c36-33ba-4618-89eb-b641f5ff5f2a -->

```text
mama-put-api/
└── src/
    ├── auth/
    │   ├── policy.ts             ← NEW: Action, RULES (the table), can()
    │   └── require-permission.ts ← NEW: route-level checks
    ├── menu/
    │   └── menu.routes.ts        ← requirePermission("menu:write") replaces kitchenOnly
    └── shared/                   ← kitchen-only.ts DELETED
```

Only the changed files are shown.

## Common mistakes
<!-- bite: 17575528-8d53-4cc0-8a1e-cba1d993d798 -->

1. **Checks scattered through route files.** Write the policy once, and have routes and services ask it.
2. **Trusting the role from the request body.** `{"role": "admin"}` in a signup body must be ignored (zod stripping does this). Roles come only from your database.

## Check your understanding
<!-- bite: 1290207a-9e47-4e05-851d-9c81e8ff8e63 -->

Try each one before you open the answer.

1. <!-- q: mcq id="afd4db10" -->
   The policy is typed `Record<Action, Rule>`. A developer adds the action `"order:refund"` to `Action` but forgets to add its rule. What happens?

   - [x] TypeScript refuses to compile until the rule is added
   - [ ] Refunds are allowed for everyone
   - [ ] Refunds are refused for everyone at run time
   - [ ] Nothing until someone calls the route

   <details><summary>Answer</summary>

   `Record<Action, Rule>` needs one rule for every action, so the gap is a compile error, caught before anything runs.

   </details>

2. <!-- q: gap id="153a7fd5" answers="deny" -->
   Anything the policy doesn't explicitly allow is refused. This rule is called default ___.

   <details><summary>Answer</summary>

   Default deny.

   </details>

3. <!-- q: mcq id="76e1ca4d" -->
   In the policy table, which roles may do `menu:write`?

   - [x] staff and admin
   - [ ] admin only
   - [ ] everyone logged in
   - [ ] customer and staff

   <details><summary>Answer</summary>

   Staff and admin may change the menu; customers may only read it.

   </details>

4. <!-- q: open id="88429a29" -->
   Why write the policy as one table in one file, instead of an `if (req.user.role === "staff")` in each route that needs it?

   <details><summary>Answer</summary>

   So the rules are in one place you can read, check with Mama, and change once. Checks scattered through route files get missed, drift apart, and can't be reviewed as a whole.

   </details>

5. <!-- q: mcq id="b974e27e" -->
   A signup body arrives with `{"email": "...", "password": "...", "role": "admin"}`. What role does the new user get?

   - [x] customer: the schema strips role, and new users start as customers
   - [ ] admin, as asked
   - [ ] 400, because role is not allowed
   - [ ] staff, as a middle ground

   <details><summary>Answer</summary>

   The signup schema doesn't list `role`, so zod strips it. Roles come only from our database.

   </details>

## Practice
<!-- bite: c5c45c72-a124-46f4-a533-2a11f88e498e -->

1. Add `menu:photo` to the policy (staff and admin) and use `requirePermission("menu:photo")` on the photo route you'll build in Security 2 (for now, on a placeholder `POST /menu/:id/photo` that answers 204).
2. Log in as a customer and call `POST /v2/menu`.

**Done when** the customer gets 403, a staff member gets past the check, and removing `menu:photo` from `RULES` makes `npm run check` fail.

## Before moving on
<!-- bite: 2369f09d-6d94-44e5-946a-c1a7ed631968 -->

The rules are written down once, typed so they can't have gaps, and checked at the door of every route that needs a role.

But the biggest hole is still open: Ada can read Bayo's order. A middleware can't see whose order it is, because it runs before the order is loaded.

**Next:** [[backend/frameworks/express/04-who-can-do-what/028-authorization-2|Authorization 2: Whose Order Is It?]]. Ownership checks inside the service, lists scoped in the database, and the choice between 401, 403 and 404.

## Related
<!-- bite: d2324caa-baef-4caf-aba7-a059eda401a1 -->

- [[backend/07-auth/05-authorization-1/index|Authorization 1]] in the core: roles and ownership in any framework
- [[backend/frameworks/express/04-who-can-do-what/026-authentication-3|Previous: Authentication 3]]

## About this lesson
<!-- bite: a2e2f47e-e0d8-4c82-9e39-3abf747386d7 -->

**Level:** Intermediate → Advanced. Lesson 27, part 1 of 2 on authorization, in [[backend/frameworks/express/index|Express]]. Covers roles and permissions, a policy written once as a typed table, default deny, and route-level checks with `requirePermission`. Split from the single "Authorization" lesson on 2026-12-09.

