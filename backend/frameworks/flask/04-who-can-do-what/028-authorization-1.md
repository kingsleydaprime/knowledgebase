---
id: a422e00b-2562-4a01-bf1b-f4192d6d75dd
---

# Authorization 1: One Policy, Checked at the Door

**Authorization is deciding what a logged-in person is allowed to do: which routes they may call, and which particular things they may see or change.**

## Before you start
<!-- bite: 456493e1-2a23-434e-8717-8d2b37d9ffbb -->

You should have accounts, access tokens and `g.current_user` from [[backend/frameworks/flask/04-who-can-do-what/027-authentication-3|Authentication 3]], including its practice task that gave the kitchen a `"staff"` role.

After this lesson you will be able to:

1. Describe who may do what as a small set of roles and permissions, written in one place.
2. Turn that table into a policy dict whose gaps a runtime test catches (Python has no `Record<Action, Rule>` compiler check — the test *is* the gate).
3. Check "may this person call this route at all?" with a decorator, and retire the shared staff key for good.

## What authorization is
<!-- bite: b2434df0-cc9c-4fb5-be0d-6833447aeabf -->

We know who's calling now. But knowing it's Ada doesn't say what Ada may do. So where do the rules about who may do what live, and how does a route check them? Authentication asked "who are you?"; authorization asks "and are *you* allowed to do *this*?". In a shared document, it's the difference between "you're logged in to Google" and "you can view this doc but not edit it".

This is part 1 of 2. Here we write the policy and check it at the door of each route. Part 2 checks the particular order, inside the service, and chooses the right refusal.

## Where we stopped
<!-- bite: b07273fd-0b3d-42d9-ae17-c894677cf4a7 -->

Authentication 3 ended with two holes:

1. **Ada can read Bayo's order.** She's logged in, so `GET /orders/7` works for her, even though order 7 is Bayo's.
2. **Every staff member can do everything.** The cook who started yesterday can delete the whole menu, or make himself an admin.

The first hole has a famous name. When an API checks that you're logged in, but not that the *thing* you asked for is yours, attackers just change the id in the URL and walk through everyone's data. It's called **broken object level authorization**, and it's the number one risk on OWASP's list of API security risks. Real companies have leaked millions of records this way, by counting `/orders/1`, `/orders/2`, `/orders/3`.

## Think of it like this
<!-- bite: 57050b76-2ea6-435c-ba44-44481be38c22 -->

At Mama Put, everyone who comes in has a wristband now (Authentication 1–3). But wristbands have colours:

1. **Green** for customers. You can order food and ask about **your own** order.
2. **Blue** for kitchen staff. You can see every order, mark them ready, and change the menu.
3. **Gold** for Mama herself. Everything, including giving people blue wristbands.

When Ada (green) asks "where's order 7?", the helper doesn't just check she has *a* wristband. She checks the colour, and then checks that order 7 is Ada's. If it's Bayo's, she says "I don't know any order 7", so Ada doesn't even learn it exists.

**Where the picture stops working.** A helper might forget to check once, on a busy day. In code we make forgetting hard, by building the check into the only way to reach the data — and, in Python, by a test that walks the route table (Authentication 3) because no compiler will do it for us.

## Terms used in authorization
<!-- bite: 71014dc3-a0a7-4300-b415-45917042c807 -->

1. **Role**: This is a named group of permissions, like `customer`, `staff` or `admin`. Each user has one.
2. **Permission**: This is also called an **action**. It's one thing someone may do, written like `order:read` or `menu:write`.
3. **Role-based access control**: This is also called **RBAC**. It means deciding permissions by role: "staff may write the menu".
4. **Policy**: This is the written-down set of rules: who may do what, under which conditions. Ours is one file.
5. **Default deny**: This is the rule that anything not explicitly allowed is refused.

## Step 1: write the policy down, in one place
<!-- bite: 4895cd4b-d90f-444c-b6f3-2ea21545eb9f -->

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
from typing import Literal

from app.auth.tokens import AuthUser

Action = Literal[
    "menu:write",
    "order:place",
    "order:read",
    "order:list",
    "order:list-all",
    "order:update-status",
    "user:change-role",
]

ACTIONS: tuple[Action, ...] = (
    "menu:write",
    "order:place",
    "order:read",
    "order:list",
    "order:list-all",
    "order:update-status",
    "user:change-role",
)

# Role-level permissions. "order:read"/"order:list" for a customer are
# additionally scoped to their own orders — can() handles that below.
PERMISSIONS: dict[str, set[Action]] = {
    "customer": {"order:place", "order:read", "order:list"},
    "staff": {
        "menu:write", "order:place", "order:read", "order:list",
        "order:list-all", "order:update-status",
    },
    "admin": {
        "menu:write", "order:place", "order:read", "order:list",
        "order:list-all", "order:update-status", "user:change-role",
    },
}


def _is_staff(actor: AuthUser) -> bool:
    return actor.role in ("staff", "admin")


def _owns(actor: AuthUser, resource: dict | None) -> bool:
    return (
        resource is not None
        and resource.get("customer_id") is not None
        and resource["customer_id"] == actor.id
    )


def can(actor: AuthUser, action: Action, resource: dict | None = None) -> bool:
    if action == "order:read":
        return _is_staff(actor) or _owns(actor, resource)
    if action == "order:list":
        return True  # any logged-in actor; the service scopes the query
    return action in PERMISSIONS[actor.role]


def policy_gaps() -> list[Action]:
    """Actions no role grants and no special rule handles. Must be empty."""
    handled = {"order:read", "order:list"}
    granted = set().union(*PERMISSIONS.values())
    return [a for a in ACTIONS if a not in granted and a not in handled]
```

Three things make this good:

1. **It's the table.** Mama could read `PERMISSIONS` and `can` and check them against what she said. When she changes her mind, one line changes.
2. **The gap check is a test, not a compiler.** Express's `Record<Action, Rule>` made a missing rule a compile error. A Python `dict` annotation makes it a type-checker warning at best; at runtime, a missing action is a silent `False` (default deny) or a `KeyError` elsewhere. So the module ships its own guard: `policy_gaps()` lists actions with no granting role and no special rule, and the practice's test asserts it's empty. Adding an action without a rule then fails the test suite immediately — one step later than a compiler would, but before any route can silently mis-decide in production. Python moves the gate from the language to the test, and the test is load-bearing. (Same honesty pattern as Authentication 3's forgotten decorator.)
3. **`_owns` is careful about `None`.** Orders placed before Authentication 3 have no `customer_id`. No real user has an empty id today, so comparing would *probably* be fine. But a permission rule should never rest on "that can't happen". If the order has no owner, `_owns` says no, out loud.

## Seeing the policy
<!-- bite: a68f86ed-456c-48ed-8b5e-0232af9b7073 -->

One table, one file, asked from two places. This lesson builds the left path; part 2 builds the right one.

![One policy asked from two places: the agreed table becomes PERMISSIONS plus can() in policy.py (21 cells, completeness asserted by the policy_gaps test), require_permission asks it before a route runs using only the role, and orders_service.get asks it again after loading the order to see if it is theirs](../../../images/fl-policy-matrix.svg)

## Step 2: route-level checks, as a decorator
<!-- bite: aba0bc50-f974-4ec5-a99f-9ab44dce3d25 -->

Some checks only need the role: "may this person write the menu at all?". Those fit naturally as decorators, before the view runs. The decorator also stamps the audit markers from Authentication 3 (`__mama_login_required__` plus the permission name), so the route-audit test sees it:

```python
# app/auth/require_permission.py
import functools

from flask import g

from app.auth.policy import can
from app.shared.errors import AppError


def require_permission(action):
    def decorator(view):
        @functools.wraps(view)
        def wrapper(*args, **kwargs):
            user = getattr(g, "current_user", None)
            if user is None:
                raise AppError("unauthenticated", "login-required", "Please log in first.")
            if not can(user, action):
                raise AppError("forbidden", "not-allowed", "You don't have permission to do this.")
            return view(*args, **kwargs)

        wrapper.__mama_login_required__ = True
        wrapper.__mama_permission__ = action
        return wrapper

    return decorator
```

And `kitchen_only`, the shared staff key from Middleware, is finally deleted — every menu write route (add, change, remove, both restocks, and the photo route Security 2 adds) takes the permission decorator instead:

```python
    @menu_bp.post("")
    @require_permission("menu:write")
    def add_dish():
        ...
```

Read the route and the permission is right there. Anyone reviewing the code can see what protects it — and the audit test lists every route carrying either marker, so a write route that lost its decorator fails the suite by name.

## The Python in this lesson
<!-- bite: 587313d3-8e17-4962-90bb-00024a535bcc -->

1. **`Action = Literal[...]` plus `ACTIONS` tuple**: The literal documents the set for type checkers; the tuple is the runtime copy the gap guard iterates. Python needs both spellings — the annotation alone enforces nothing at runtime, which is the whole point of `policy_gaps()`.
2. **`dict[str, set[Action]]`**: Role → its granted actions. Membership (`action in PERMISSIONS[actor.role]`) is the default-deny check: anything not listed is refused.
3. **`resource.get("customer_id") is not None`**: The explicit-None ownership guard from the text above, in one clause.
4. **Decorator factory shape** (`require_permission(action)` returning `decorator` returning `wrapper`): A decorator *with an argument* is two nested functions. The marker attributes are set on the wrapper after `functools.wraps` runs, so the audit's chain walk finds them at this link.
5. **`policy_gaps()` as a function, not a constant**: Computable on demand by the test, so adding an action to `ACTIONS` without granting or handling it reddens the suite the same day.

## Your project so far
<!-- bite: ae372d27-6944-4cfb-b73a-0c020a3f6664 -->

```text
mama-put/
└── app/
    ├── auth/
    │   ├── policy.py             ← NEW: ACTIONS, PERMISSIONS, can(), policy_gaps()
    │   └── require_permission.py ← NEW: route-level checks (marker attributes for the audit)
    ├── menu/
    │   └── routes.py             ← require_permission("menu:write") replaces kitchen_only everywhere
    └── shared/
        └── kitchen_only.py       ← DELETED (the shared key retires here)
    tests/test_policy.py          ← NEW: gaps empty + three matrix cells (practice)
```

## Common mistakes
<!-- bite: 2151531f-66db-46d5-bf10-45a36a33f5d3 -->

1. **Checks scattered through route files.** Write the policy once, and have routes and services ask it.
2. **Trusting the role from the request body.** `{"role": "admin"}` in a signup body must be ignored (the door schema strips it, Input Validation 1). Roles come only from your database.
3. **Believing the dict annotation enforces completeness.** It doesn't at runtime. `policy_gaps()` asserted empty in tests is the enforcement.
4. **Keeping the staff key "just in case" beside the permissions.** Two doors means the weaker one is the policy. Delete it.

## Check your understanding
<!-- bite: e2ce44df-69b8-49a3-b29c-6b8eb6dbf120 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bbf08535" -->
   The policy is a dict plus `policy_gaps()`. A developer adds the action `"order:refund"` to `ACTIONS` but grants it to no role and handles it nowhere. What happens?

   - [x] Nothing at import; the `policy_gaps()` test fails listing the gap before any route can mis-decide
   - [ ] Refunds are allowed for everyone
   - [ ] Python refuses to import the module
   - [ ] Nothing until someone calls the route

   <details><summary>Answer</summary>

   `policy_gaps()` lists actions with no granting role and no special rule, so the completeness test fails immediately. That test is the load-bearing substitute for Express's compile-time `Record<Action, Rule>` check.

   </details>

2. <!-- q: gap id="d60a3c2a" answers="deny" -->
   Anything the policy doesn't explicitly allow is refused. This rule is called default ___.

   <details><summary>Answer</summary>

   Default deny. `can()` only ever answers from `PERMISSIONS` or the two special rules; there is no implicit allow.

   </details>

3. <!-- q: mcq id="5203d6ee" -->
   In the policy table, which roles may do `menu:write`?

   - [x] staff and admin
   - [ ] admin only
   - [ ] everyone logged in
   - [ ] customer and staff

   <details><summary>Answer</summary>

   Staff and admin may change the menu; customers may only read it.

   </details>

4. <!-- q: open id="f90332ce" -->
   Why write the policy as one table in one file, instead of an `if g.current_user.role == "staff"` in each route that needs it?

   <details><summary>Answer</summary>

   So the rules are in one place you can read, check with Mama, and change once. Checks scattered through route files get missed, drift apart, and can't be reviewed as a whole — and in Python there is no compiler to catch a forgotten one, only the audit test over the route table.

   </details>

5. <!-- q: mcq id="3657518d" -->
   A signup body arrives with `{"email": "...", "password": "...", "role": "admin"}`. What role does the new user get?

   - [x] customer: the schema strips role, and new users start as customers
   - [ ] admin, as asked
   - [ ] 400, because role is not allowed
   - [ ] staff, as a middle ground

   <details><summary>Answer</summary>

   The signup schema doesn't list `role`, so the door strips it (extra="ignore"). Roles come only from our database.

   </details>

6. <!-- q: exact id="bb3896ea" answer="21" -->
   The matrix is 3 roles by 7 actions. How many cells does the completeness picture assert?

   <details><summary>Answer</summary>

   21 cells — asserted in the diagram script from the same `PERMISSIONS` shape, and spot-checked by the policy test's three named cells.

   </details>

## Practice
<!-- bite: 70e3c29d-a8d8-40e4-90cd-a47efdb9fb56 -->

1. Add `menu:photo` to the policy (staff and admin) and use `require_permission("menu:photo")` on the photo route you'll build in Security 2 (for now, on a placeholder `POST /menu/<int:dish_id>/photo` that answers 204).
2. Write the gap guard as a runnable test: `tests/test_policy.py` asserting `policy_gaps() == []` plus three table cells (customer `menu:write` is False, staff `user:change-role` is False, admin both True), run as `uv run python -m tests.test_policy`. Then delete one grant temporarily and watch it fail.
3. Log in as a customer and call `POST /menu`.

**Done when** the customer gets 403, a staff member gets past the check, the audit test lists the menu writes as permission-gated, and removing `menu:photo`'s grant (or an action from a role) makes the policy test fail.

## Before moving on
<!-- bite: d3795067-1d57-4e33-a692-d25ef44cf50e -->

The rules are written down once, completeness-guarded by a test because Python has no compiler for it, and checked at the door of every route that needs a role. The shared staff key is gone.

But the biggest hole is still open: Ada can read Bayo's order. A decorator can't see whose order it is, because it runs before the order is loaded.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/029-authorization-2|Authorization 2: Whose Order Is It?]]. Ownership checks inside the service, lists scoped in the database, and the choice between 401, 403 and 404.

## Related
<!-- bite: 5db7716b-89b9-44a0-9fc2-24e488e3b5d9 -->

- [[backend/07-auth/05-authorization-1/index|Authorization 1]] in the core: roles and ownership in any framework
- [[backend/frameworks/flask/04-who-can-do-what/027-authentication-3|Previous: Authentication 3]]

## About this lesson
<!-- bite: bcf700ae-994b-4728-9b05-1147f5e1b4d3 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Authorization 1]] in Flask idiom (policy dict + `can()` with a `policy_gaps()` runtime completeness test substituting for Express's compile-time `Record<Action, Rule>`, marker-stamping `require_permission` decorator), and not run as a whole. The 21-cell matrix (3 roles × 7 actions) is asserted in `scripts/diagrams/backend_flask.py`; the gap guard and decorator/audit interplay follow the mechanisms verified in Authentication 3's scratch checks. Official runs are on this batch's live-check list.
- **Level:** Intermediate → Advanced. Lesson 28, part 1 of 2 on authorization, in [[backend/frameworks/flask/index|Flask]]. Covers roles and permissions, a policy written once as a dict table with a runtime completeness guard, default deny, and route-level checks with `require_permission` replacing the shared staff key.
