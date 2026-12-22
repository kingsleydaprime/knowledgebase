---
id: 21bcb3c4-070a-4ed9-b415-8ce63f800a8d
---

# Authorization 1: One Policy, Checked at the Door

**Authorization is deciding what a logged-in person is allowed to do: which routes they may call, and which particular things they may see or change.**

## Before you start
<!-- bite: 3a0216ab-571b-40d0-b3d8-c559e6fbefc3 -->

You should have accounts, access tokens and the `current_user`/`require_user` dependency chain from [[backend/frameworks/fastapi/04-who-can-do-what/027-authentication-3|Authentication 3]], including its practice audit of which routes are guarded.

After this lesson you will be able to:

1. Describe who may do what as a small set of roles and rules, written in one place.
2. Turn that table into a policy module that cannot silently have gaps.
3. Check "may this person call this route at all?" with a permission dependency.

## What authorization is
<!-- bite: 1ca5a1e7-24e2-4a27-8b27-2e4837303f44 -->

We know who's calling now. But knowing it's Ada doesn't say what Ada may do. So where do the rules about who may do what live, and how does a route check them? Authentication asked "who are you?"; authorization asks "and are *you* allowed to do *this*?". In a shared document, it's the difference between "you're logged in to Google" and "you can view this doc but not edit it".

This is part 1 of 2. Here we write the policy and check it at the door of each route. Part 2 checks the particular order, inside the service, and chooses the right refusal.

## Where we stopped
<!-- bite: 128ffc5e-026e-4984-bdc8-4b157b69b448 -->

Authentication 3 ended with two holes:

1. **Ada can read Bayo's order.** She's logged in, so `GET /v2/orders/7` works for her, even though order 7 is Bayo's.
2. **Every staff member can do everything.** The cook who started yesterday can delete the whole menu, or (once we add it) make himself an admin.

The first hole has a famous name. When an API checks that you're logged in, but not that the *thing* you asked for is yours, attackers just change the id in the URL and walk through everyone's data. It's called **broken object level authorization**, and it's the number one risk on OWASP's list of API security risks. Real companies have leaked millions of records this way, by counting `/orders/1`, `/orders/2`, `/orders/3`.

## Think of it like this
<!-- bite: eb87077b-a75e-4faa-a62b-e414e7cbd265 -->

At Mama Put, everyone who comes in has a wristband now (Authentication 1–3). But wristbands have colours:

1. **Green** for customers. You can order food and ask about **your own** order.
2. **Blue** for kitchen staff. You can see every order, mark them ready, and change the menu.
3. **Gold** for Mama herself. Everything, including giving people blue wristbands.

When Ada (green) asks "where's order 7?", the helper doesn't just check she has *a* wristband. She checks the colour, and then checks that order 7 is Ada's. If it's Bayo's, she says "I don't know any order 7", so Ada doesn't even learn it exists.

**Where the picture stops working.** A helper might forget to check once, on a busy day. In code we make forgetting hard, by building the check into the only way to reach the data — the subject of part 2 for *this particular order* checks.

## Terms used in authorization
<!-- bite: b53ad242-993c-473c-84d9-af60d37c852f -->

1. **Role**: This is a named group of permissions, like `customer`, `staff` or `admin`. Each user has one, stored in the `users.role` column and carried in the access token.
2. **Permission**: This is also called an **action**. It's one thing someone may do, written like `order:read` or `menu:write`.
3. **Role-based access control**: This is also called **RBAC**. It means deciding permissions by role: "staff may write the menu".
4. **Policy**: This is the written-down set of rules: who may do what, under which conditions. Ours is one file.
5. **Default deny**: This is the rule that anything not explicitly allowed is refused.

## Step 1: write the policy down, in one place
<!-- bite: e7afe5de-9375-4d5e-a4fb-56e8c367f24d -->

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

Then turn the table into code, exactly. `app/auth/policy.py`:

```python
from dataclasses import dataclass
from typing import Callable, Literal, get_args

from app.auth.models import AuthUser

Action = Literal[
    "menu:write",
    "order:place",
    "order:read",
    "order:list",
    "order:list-all",
    "order:update-status",
    "user:change-role",
]


@dataclass(frozen=True)
class Resource:
    customer_id: int | None = None


Rule = Callable[[AuthUser, "Resource | None"], bool]


def _is_staff(actor: AuthUser) -> bool:
    return actor.role in ("staff", "admin")


def _owns(actor: AuthUser, resource: Resource | None) -> bool:
    return (
        resource is not None
        and resource.customer_id is not None
        and resource.customer_id == actor.id
    )


RULES: dict[Action, Rule] = {
    "menu:write": lambda actor, resource: _is_staff(actor),
    "order:place": lambda actor, resource: True,
    "order:read": lambda actor, resource: _is_staff(actor) or _owns(actor, resource),
    "order:list": lambda actor, resource: True,
    "order:list-all": lambda actor, resource: _is_staff(actor),
    "order:update-status": lambda actor, resource: _is_staff(actor),
    "user:change-role": lambda actor, resource: actor.role == "admin",
}


def can(actor: AuthUser, action: Action, resource: Resource | None = None) -> bool:
    return RULES[action](actor, resource)


def policy_gaps() -> list[Action]:
    return [action for action in get_args(Action) if action not in RULES]
```

Three things make this good — and one of them is honestly weaker in Python than in Express, so say it plainly:

1. **It's the table.** Mama could read `RULES` and check it against what she said. When she changes her mind, one line changes.
2. **The gap check is a test, not a compiler.** Express's `Record<Action, Rule>` made a missing rule a compile error. A Python `dict` annotation makes it a type-checker warning at best; at runtime, `can(actor, "order:refund")` with no rule is a `KeyError`. So the module ships its own guard: `policy_gaps()` lists actions with no rule, and the practice's test asserts it's empty. Adding an action without a rule then fails the test suite immediately — one step later than a compiler would, but before any route can KeyError in production. Same honesty pattern as Authentication 3's forgotten dependency: Python moves the gate from the language to the test, and the test is load-bearing.
3. **`_owns` is careful about `None`.** Orders placed before Authentication 3 have no `customer_id`. No real user has an empty id today, so comparing would *probably* be fine. But a permission rule should never rest on "that can't happen". If the order has no owner, `_owns` says no, out loud.

## Seeing the policy
<!-- bite: 136eeab8-69c3-4ac0-aa5a-d6909b531ef5 -->

One table, one file, asked from two places. This lesson builds the route-level path; part 2 builds the service-level one.

![One policy asked from two places: the table agreed with Mama becomes RULES in policy.py with every cell asserted (customer place/read-own/list-own only, staff adds menu write and list-all, admin alone changes roles), require_permission asks it before a route runs using only the role, and the orders service asks it after loading the order to see if it is theirs](../../../images/fa-policy-matrix.svg)

## Step 2: route-level checks, as a dependency factory
<!-- bite: 8f6da83f-b229-4421-b694-4f2da0c797b3 -->

Some checks only need the role: "may this person write the menu at all?". Those fit naturally as a dependency, before the handler runs. In `app/auth/dependencies.py`, beside `require_user`:

```python
from app.auth.policy import Action, can


def create_require_permission(current_user):
    def require_permission(action: Action):
        async def permission(user: AuthUser | None = Depends(current_user)) -> AuthUser:
            if user is None:
                raise AppError("unauthenticated", "login-required", "Please log in first.")
            if not can(user, action):
                raise AppError("forbidden", "not-allowed", "You don't have permission to do this.")
            return user

        return permission

    return require_permission
```

`require_permission(action)` is a factory: call it with an action, get back a dependency function for exactly that action. The lifespan builds one maker and hands it to the router factories in place of the staff-key dependency:

```python
require_permission = create_require_permission(current_user)
menu_v1 = create_menu_router(menu_service, require_permission, version=1)
# ...and the/orders router's protected routes take require_user as before...
```

And `kitchen_only`, the staff key from Middleware, is finally deleted — its file, its lifespan wiring, and its hardcoded key all go:

```python
@menu_router.post("", status_code=201, response_model=Envelope[out_model],
                  dependencies=[Depends(require_permission("menu:write"))])
async def add_dish(body: NewDish, response: Response, request: Request):
    ...  # unchanged from Versioning 2

@menu_router.patch("/{dish_id}", dependencies=[Depends(require_permission("menu:write"))])
async def change_dish(dish_id: int, body: DishPatch):
    ...  # unchanged

@menu_router.delete("/{dish_id}", status_code=204,
                    dependencies=[Depends(require_permission("menu:write"))])
async def remove_dish(dish_id: int):
    ...  # unchanged
```

Read the route and the permission is right there. Anyone reviewing the code can see what protects it — and, per Authentication 3's honesty note, a route that *forgets* the dependency is caught by the route-protection test in Testing 2, not by the language. The factory shape helps review: `require_permission("menu:write")` in a decorator is greppable in a way a scattered `if role ==` never was.

## The Python in this lesson
<!-- bite: 47a8be8e-d087-4d9b-a3d8-09f274b354be -->

1. **`Action = Literal[...]` + `get_args(Action)`**: `Literal` makes a type out of exact strings; `get_args` (from `typing`) reads those strings back at runtime — which is what makes the runtime gap test possible at all.
2. **`dict[Action, Rule]`**: The annotation says keys are actions and values are rules. At runtime it's a plain dict — the annotation is checked by tools, not enforced by the interpreter, hence `policy_gaps()`.
3. **`Rule = Callable[[AuthUser, "Resource | None"], bool]`**: A type alias describing a function shape, so every entry in `RULES` advertises the same signature. Lambdas that ignore arguments (`lambda actor, resource: True`) fit it fine.
4. **`@dataclass(frozen=True) class Resource`**: An immutable value object for "the thing being asked about", currently just its owner. Frozen so policy code can't accidentally mutate what it was asked to judge.
5. **A factory returning a factory**: `create_require_permission(current_user)` binds the chain once; `require_permission("menu:write")` stamps out one dependency per action. Closures all the way down — the same mechanism as `load_dish` inside the menu router factory from Wiring Dependencies.

## Your project so far
<!-- bite: 7852a7ef-3626-45d3-b9e0-1431ab907337 -->

```text
mama-put/
└── app/
    ├── auth/
    │   ├── policy.py            ← NEW: Action, RULES (the table), can(), policy_gaps()
    │   └── dependencies.py      ← gains create_require_permission(current_user)
    ├── factory.py               ← lifespan builds require_permission; kitchen_only wiring gone
    ├── menu/
    │   └── routes.py            ← require_permission("menu:write") replaces kitchenOnly
    └── shared/
        └── kitchen_only.py      ← DELETED (the shared staff key retires here)
```

Only the changed files are shown.

## Common mistakes
<!-- bite: 19eb714b-20f1-4d33-94b0-ee7618322bf7 -->

1. **Checks scattered through route files.** Write the policy once, and have routes and services ask it.
2. **Trusting the role from the request body.** `{"role": "admin"}` in a signup body must be ignored — and in FastAPI it is, structurally: `SignupIn` declares no `role` field, so Pydantic drops it (Input Validation 1's stripping). Roles come only from your database, via the token we signed.
3. **Believing the dict annotation enforces completeness.** It doesn't at runtime. `policy_gaps()` asserted empty in tests is the enforcement.
4. **Forgetting a route's dependency and assuming a safety net.** There is none in the language (Authentication 3). The grep-able decorator plus the route-protection test are the net.

## Check your understanding
<!-- bite: 7b736d3e-e1ef-46c0-ba9e-00e0c58a9894 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a2c88d54" -->
   A developer adds the action `"order:refund"` to `Action` but forgets to add its rule to `RULES`. In Python, what happens?

   - [x] Nothing at import; `can(actor, "order:refund")` raises `KeyError` at runtime — unless the `policy_gaps()` test runs, which fails listing the gap
   - [ ] A compile error, like Express's `Record<Action, Rule>`
   - [ ] Refunds are allowed for everyone
   - [ ] Refunds are refused for everyone at run time

   <details><summary>Answer</summary>

   Python dict annotations are not enforced by the interpreter. The missing rule is a runtime `KeyError` waiting for its first caller — which is why `policy_gaps()` exists and its test asserts `[]`. The gate moved from compiler to test; the test is load-bearing.

   </details>

2. <!-- q: gap id="5fcc75ff" answers="deny" -->
   Anything the policy doesn't explicitly allow is refused. This rule is called default ___.

   <details><summary>Answer</summary>

   Default deny. `can()` only ever answers from `RULES`; there is no implicit allow.

   </details>

3. <!-- q: mcq id="bba1d817" -->
   In the policy table, which roles may do `menu:write`?

   - [x] staff and admin
   - [ ] admin only
   - [ ] everyone logged in
   - [ ] customer and staff

   <details><summary>Answer</summary>

   Staff and admin may change the menu; customers may only read it (`_is_staff`).

   </details>

4. <!-- q: open id="51e72512" -->
   Why write the policy as one table in one file, instead of an `if user.role == "staff"` in each route that needs it?

   <details><summary>Answer</summary>

   So the rules are in one place you can read, check with Mama, and change once. Checks scattered through route files get missed (and in Python, missed silently), drift apart, and can't be reviewed as a whole.

   </details>

5. <!-- q: mcq id="3d4e70d7" -->
   A signup body arrives with `{"email": "...", "password": "...", "role": "admin"}`. What role does the new user get?

   - [x] customer: `SignupIn` declares no `role`, so Pydantic drops it, and users start as customers
   - [ ] admin, as asked
   - [ ] 422, because role is not allowed
   - [ ] staff, as a middle ground

   <details><summary>Answer</summary>

   The model has no `role` field and extra fields are ignored by default, so the claim never enters the model. Roles come only from our database.

   </details>

## Practice
<!-- bite: bbf7226d-8e54-415a-8c79-09347454c401 -->

1. Add `menu:photo` to the policy (staff and admin) and use `require_permission("menu:photo")` on the photo route you'll build in Security 2 (for now, a placeholder `POST /menu/{dish_id}/photo` that answers 204 behind the dependency).
2. Write the gap guard as a runnable test: `tests/test_policy.py` asserting `policy_gaps() == []` plus three table cells (customer `menu:write` is False, staff `user:change-role` is False, admin both True), run as `uv run python -m tests.test_policy`. Then delete one rule temporarily and watch it fail.
3. Log in as a customer and call `POST /v2/menu`.

**Done when** the customer gets 403, a staff member gets past the check, removing `menu:photo` from `RULES` makes the policy test fail (not a server), and the placeholder photo route answers 204 to staff and 403 to customers.

## Before moving on
<!-- bite: a0df8b70-52db-4626-bfa3-aaac460b8ee3 -->

The rules are written down once, guarded by a test against gaps, and checked at the door of every route that needs a role.

But the biggest hole is still open: Ada can read Bayo's order. A dependency can't see whose order it is, because it runs before the order is loaded.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/029-authorization-2|Authorization 2: Whose Order Is It?]]. Ownership checks inside the service, lists scoped in the database, and the choice between 401, 403 and 404.

## Related
<!-- bite: 510f8b28-687a-47e5-b41c-6f46225f184a -->

- [[backend/07-auth/05-authorization-1/index|Authorization 1]] — roles and ownership in any framework
- [[backend/frameworks/fastapi/04-who-can-do-what/027-authentication-3|Previous: Authentication 3]]

## About this lesson
<!-- bite: 898ba7e0-2e13-4bff-b45a-3e259a955e67 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Authorization 1]] in FastAPI idiom, and not run. The policy is one `dict[Action, Rule]` module; unlike Express's `Record<Action, Rule>` compile-time completeness, Python enforces nothing at runtime, so the lesson teaches the `policy_gaps()` runtime guard and its test as the load-bearing substitute — stated plainly, with the same honesty as Authentication 3's forgotten-dependency gap. The whole 21-cell matrix (3 roles × 7 actions, own-order read) is asserted in `scripts/diagrams/backend_fastapi.py`. Live-check risks: `get_args(Literal)` behaviour, factory-closure dependencies in decorators, and `kitchen_only` removal leaving no dangling imports.
- **Level:** Intermediate → Advanced. Lesson 28, part 1 of 2 on authorization, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers roles and permissions, a policy written once as a table with a runtime gap guard, default deny, and route-level checks with `require_permission` dependencies.
