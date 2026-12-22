---
id: 503c07f9-5d1d-4276-8123-dfe6de51d70d
---

# Authorization 2: Whose Order Is It?

**An ownership check decides by the thing itself, not just the role: "a customer may read an order *if it's theirs*".**

## Before you start
<!-- bite: d2e150d1-c71c-4e7f-a491-d1b8e167e8ec -->

You should have `policy.py` and `require_permission` from [[backend/frameworks/flask/04-who-can-do-what/028-authorization-1|Authorization 1]].

After this lesson you will be able to:

1. Check permission on *this particular* order, inside the service, where the order is loaded.
2. Make it hard to forget a check, by making services demand to know who's asking.
3. Choose between 401, 403 and 404 for a refusal, and know why the choice matters.
4. Change someone's role safely — and extend the docs pin from 35 to 36 in the open.

## What an ownership check is
<!-- bite: 93dc984e-e7af-4402-9962-eeb9367006a5 -->

The policy checks roles at the door. But Ada and Bayo are both customers, and Ada still can read order 7, which is Bayo's. So where does "is this order *yours*?" get checked, and what should Ada hear when it isn't? An ownership check needs the loaded order, so it can't happen before the order is fetched.

This is part 2 of 2. We move the check into the services, scope lists in the database, pick the right refusal, and handle role changes and what each role sees.

## Where we stopped
<!-- bite: c45547b1-b6ea-4260-9e3f-1662367d5c26 -->

Part 1 checks roles before a route runs, so a customer can't change the menu. But `GET /orders/7` still works for any logged-in customer: the decorator only sees that *someone* is logged in, not whose order it is. That hole has a name, **broken object level authorization**, and it's the number one risk on OWASP's list of API security risks.

## Terms used in this lesson
<!-- bite: 72971f72-57db-4620-b9b7-25b3d61cd872 -->

1. **Ownership check**: This is deciding by the thing itself: "a customer may read an order *if it's theirs*". Rules that look at the thing, not just the role, are sometimes called **attribute-based**.
2. **Actor**: This is the person (or program) doing something. Services will take the actor as their first argument.

## Step 1: object-level checks, in the service
<!-- bite: df2a5ca3-a7bb-4f20-80ea-5894ba9678c8 -->

Now the harder hole: Ada and order 7. A decorator can't check it, because it runs *before* the order is loaded. It only knows someone is logged in, not whose order that is.

So the check goes where the order is loaded: the service. And here's the trick that makes it hard to forget: **every service method that touches protected data takes the actor as its first argument.**

```python
# app/orders/service.py
from app.auth.policy import can
from app.auth.tokens import AuthUser
from app.shared.errors import AppError, conflict, not_found, rule_broken


class OrdersService:
    def get(self, actor: AuthUser, order_id: int) -> dict:
        order = self._orders_repository.find_by_id(order_id)
        if order is None or not can(actor, "order:read", order):
            raise not_found("Order", order_id)
        return order

    def list_oldest_first(self, actor: AuthUser, status, limit, after):
        scope_customer = None if can(actor, "order:list-all") else actor.id
        return self._orders_repository.list_oldest_first(
            status, limit, after, customer_id=scope_customer
        )

    def change_status(self, actor: AuthUser, order_id: int, status: str) -> dict:
        if not can(actor, "order:update-status"):
            raise AppError(
                "forbidden", "not-allowed",
                "Only kitchen staff can change an order's status.",
            )
        order = self._orders_repository.update_status(order_id, status)
        if order is None:
            raise conflict("bad-status-change", "That status change isn't allowed.")
        return order

    def place(self, actor: AuthUser, dish_id: int, quantity: int) -> dict:
        pass  # ...the rules from Errors 1 and Data PG 3, with customer_id=actor.id...
```

Look at what this buys:

1. **You can't call `orders_service.get(order_id)` any more.** Python won't *type*-force the argument the way TypeScript does — a missing actor is a `TypeError` at the call site, which is loud but runtime, not compile-time. Every caller, today's REST route, the GraphQL API in GraphQL 1, a background job, has to say *who* is asking, and the check runs every time. You can forget a decorator on a route; you cannot forget a positional argument without the call exploding. (And the route audit from Authentication 3 watches the decorator layer on top.)
2. **Lists are scoped, not filtered afterwards.** A customer's list adds `customer_id = actor.id` to the **database query** (`list_oldest_first` gains the optional filter, using the same bound-parameter pattern as Listing 1). We never load everyone's orders and then throw some away. A list filtered in Python is one bug away from leaking.
3. **Ada gets 404 for Bayo's order, not 403.** More on that in a moment.

The routes pass `g.current_user` along (every one of them now `@login_required` or permission-gated; the kitchen-only cursor list from Listing 2 becomes login-gated and scoped, so Ada's phone and the kitchen screen call the *same* `GET /orders` and get their own shapes):

```python
    @orders_bp.get("/<int:order_id>")
    @login_required
    def get_order(order_id):
        return ok(orders_service.get(g.current_user, order_id))

    @orders_bp.get("")
    @login_required
    def list_orders():
        query = parse_query(ListOrdersQuery)
        after = decode_cursor(query.cursor) if query.cursor else None
        items, next_cursor = orders_service.list_oldest_first(
            g.current_user, query.status, query.limit, after
        )
        return ok(items, meta={...})
```

## Step 2: 401, 403 or 404?
<!-- bite: 9acbae41-3dab-4388-b840-df9222d05d9b -->

Three different "no"s, and clients treat them differently:

1. **401 Unauthorized**: "I don't know who you are." No token, or a bad one. The app should send the user to log in.
2. **403 Forbidden**: "I know who you are, and you're not allowed." A customer trying to change the menu. The app should say "you can't do that", not ask them to log in again.
3. **404 Not Found**: "There's no such thing, as far as you're concerned."

For Ada and Bayo's order, we use **404**, on purpose. A 403 would say "order 7 exists, but it's not yours", which tells Ada that order 7 is real, and lets an attacker count how many orders Mama Put gets a day by probing ids. A 404 tells her nothing she didn't know.

The rule of thumb: **if the person shouldn't even know the thing exists, answer 404. If the existence isn't secret, but the action is not allowed, answer 403.** The menu is public, so a customer trying to delete a dish gets 403. Orders are private, so other people's orders are 404.

(Ids that count up, 1, 2, 3, make probing easy even with 404s. Many APIs use random ids, like UUIDs, for private things, so there's nothing to count. That's defence in depth: the policy is what keeps Ada out; random ids just give attackers less to work with.)

## Seeing which refusal
<!-- bite: 0ed8ca6f-1989-4575-aac2-d2725aabea58 -->

The three questions, in the order the API asks them.

![Choosing the refusal: not logged in is 401 login-required; logged in but not allowed is 403 not-allowed when the thing is public, like a customer deleting a dish, and 404 order-not-found when its existence is private, like Ada asking for Bayo's order 7; owner and staff both read at 200](../../../images/fl-ownership.svg)

## Step 3: changing roles, safely
<!-- bite: 66f3f513-e55e-4695-8aad-abb5fb135aaf -->

Mama needs to make new cooks into staff without touching `psql`. Add an admin route (one more operation — the docs pin moves to **36**, in this same change):

```python
# app/admin/routes.py
@admin_bp.patch("/users/<int:user_id>/role")
@require_permission("user:change-role")
def change_role(user_id):
    body = parse_body(RolePatch)
    return ok(admin_service.change_role(g.current_user, user_id, body.role))
```

And in `admin_service.change_role`:

```python
def change_role(self, actor: AuthUser, user_id: int, role: Role) -> dict:
    if not can(actor, "user:change-role"):
        raise AppError("forbidden", "not-allowed", "Only an admin can change roles.")
    if user_id == actor.id and role != "admin":
        raise rule_broken(
            "cannot-demote-self",
            "You can't remove your own admin role. Ask another admin.",
        )
    user = self._users.update_role(user_id, role)
    if user is None:
        raise not_found("User", user_id)
    self._refresh_tokens.revoke_all_for_user(user_id)
    print({
        "event": "role-changed",
        "by": actor.id,
        "user": user_id,
        "role": role,
        "request_id": getattr(g, "request_id", None),
    })
    return user
```

Three details that matter:

1. **Role freshness is this subject's stated trade.** Our current-user hook reloads the role from the database every request (Authentication 3), so a demoted cook loses menu-write access at the *next* request, token or no token. Revoking refresh tokens still matters: it forces a fresh login pair, and without it the demoted cook's *refresh* would happily mint tokens forever (harmless for role, since we re-read it — but a stolen refresh token should still die with the demotion). If your API instead trusts the role claim inside the token (the Express sibling's shape), the same revocation is what bounds the stale-role window to the access token's remaining minutes. Know which one you built; both lessons name theirs.
2. **An admin can't demote themselves**, so Mama Put can never end up with zero admins by accident.
3. **Role changes are logged**, with who did it. Who changed permissions, and when, is exactly what you need to know after something goes wrong. In [[backend/frameworks/flask/08-production/075-observability-1|Observability 1]] it becomes a proper audit log.

How does the first admin get made? Once, by hand: `UPDATE users SET role = 'admin' WHERE email = 'mama@example.com'`, or a one-off script. Never a route that anyone can call "if there are no admins yet". That route will be found.

## Step 4: what each role sees
<!-- bite: 12b2c324-bebd-4ee6-b083-20ce7cc0a5d5 -->

Authorization can also decide *which fields* someone sees. Customers don't need `portions_left` (Mama would rather they didn't know the pot is nearly empty; it makes people rush), but the kitchen does.

The presenters from Versioning 1 take the viewer into account:

```python
def present_dish_v1(dish: dict, viewer: AuthUser | None = None) -> dict:
    shown = {
        "id": dish["id"],
        "name": dish["name"],
        "price_naira": dish["price_naira"],
        "available": dish["available"],
    }
    if viewer is not None and can(viewer, "menu:write"):
        shown["portions_left"] = dish["portions_left"]
    return shown
```

Same route, same data, different view. It's the policy again, deciding at the edge what each actor may see. (Routes pass `g.current_user` — which is `None` for anonymous menu reads, and `can()` is only asked when a viewer exists.)

## The Python in this lesson
<!-- bite: a570b4f7-0a53-4be1-86bd-42a13492fec2 -->

1. **`def get(self, actor: AuthUser, order_id: int)`**: Actor-first signatures. Python enforces the argument exists (a missing one is a `TypeError` at the call), though it cannot enforce *which kind* of object arrives — the audit test and code review carry that half, stated plainly.
2. **`scope_customer = None if can(...) else actor.id`**: The list scope as data, decided once in the service and pushed into the SQL `WHERE`. `None` means "no filter" (staff); an id means `customer_id = %s`. The repository never decides who may see what.
3. **`if order is None or not can(...)`**: One branch, one indistinguishable 404. The `or` short-circuits exactly as the security argument requires: existence and ownership are answered together, never sequentially observable.
4. **`getattr(g, "request_id", None)` in the audit log line**: Role-change logging runs inside a request, so the ID is there; the getattr keeps the log line itself from ever raising inside a security-sensitive path.

## Your project so far
<!-- bite: 00a710df-5ca8-4b48-9a68-6ba00f41353a -->

```text
mama-put/
├── openapi/openapi.json        ← regenerated: 36 operations (admin role route added)
└── app/
    ├── main.py                 ← mounts /admin too
    ├── admin/
    │   ├── service.py          ← NEW: change_role (no self-demotion, revokes tokens, logs)
    │   └── routes.py           ← NEW: PATCH /admin/users/<int:user_id>/role
    ├── menu/
    │   ├── routes.py           ← require_permission("menu:write") (from Authorization 1); presenters take the viewer
    │   └── presenters.py       ← portions_left only for menu:write viewers
    ├── orders/
    │   ├── service.py          ← every method takes the actor; lists scoped; others' orders are 404
    │   ├── pg_repository.py    ← list_oldest_first accepts a customer_id filter
    │   └── routes.py           ← passes g.current_user to the service
    └── auth/                   ← unchanged this lesson
    tests/test_route_audit.py   ← expected gated set grows with the admin route
```

## Common mistakes
<!-- bite: 70f211b3-dfe6-4c64-a35c-8bcd763bdc41 -->

1. **Checking login but not ownership.** The number one API security bug. If a route takes an id, ask "whose is it?".
2. **Filtering lists in Python.** Scope the query. Don't load other people's data at all.
3. **403 for private things.** It confirms they exist. Use 404 when existence is secret.
4. **A "make me admin if none exists" route.** Bootstrap the first admin by hand.
5. **Forgetting what your token-role freshness actually is.** Ours re-reads the DB per request; a claim-trusting design must revoke on role change and accept the ≤15-minute window. Pick one knowingly.

## Check your understanding
<!-- bite: 5946cebc-d0cb-4299-9adf-3177e6bb0a9e -->

Try each one before you open the answer.

1. <!-- q: open id="2e3fdedc" -->
   Why can't a decorator stop Ada from reading Bayo's order?

   <details><summary>Answer</summary>

   The decorator runs before the order is loaded. It only knows someone is logged in, not whose order that is. The check needs the order's `customer_id`, so it belongs where the order is loaded: the service, which takes the actor as its first argument so no caller can skip saying who's asking.

   </details>

2. <!-- q: open id="00b63a69" -->
   What stops a future developer from adding a GraphQL query that returns any order without a check?

   <details><summary>Answer</summary>

   `orders_service.get(actor, ...)` demands the actor positionally and runs the policy inside. The GraphQL code has to call the service (it can't reach the repository directly without breaking the layering), so it has to pass an actor, and the check runs. (Python enforces the argument's presence at runtime, not its type at compile time — the audit test and review carry the rest.)

   </details>

3. <!-- q: exact id="0c618c8d" answer="403" -->
   A customer calls `DELETE /menu/1`. The menu is public. What status should they get?

   <details><summary>Answer</summary>

   403. The dish's existence isn't a secret; the action is what's not allowed. 404 is for things the person shouldn't know exist.

   </details>

4. <!-- q: exact id="b9ec2e12" answer="404" -->
   Ada (a customer) calls `GET /orders/7`, which is Bayo's order. What status should she get?

   <details><summary>Answer</summary>

   404. Telling her 403 would confirm order 7 exists; to her, someone else's order doesn't exist at all.

   </details>

5. <!-- q: open id="e9d2c00a" -->
   Mama demotes Tunde from staff to customer at 2:00 pm, revokes his refresh tokens, and his access token runs until 2:15. Until when can he still change the menu in this subject — and what would change in the claim-trusting sibling design?

   <details><summary>Answer</summary>

   Not at all past 2:00: our hook reloads his role from the database on the next request, so he resolves as customer immediately (the revoked refresh tokens still matter — a stolen one should die with the demotion). In a claim-trusting design his token's staff role would work until 2:15, bounded by the revocation stopping renewal.

   </details>

6. <!-- q: exact id="32d1e2f2" answer="36" -->
   The docs pin was 35 after Authentication 3. Authorization 2 adds the admin role route. What does the contract test assert now?

   <details><summary>Answer</summary>

   36 = 35 + 1 (`PATCH /admin/users/{user_id}/role`). The pin moves in the same change, derived from the route table — never silently.

   </details>

## Practice
<!-- bite: 0c7d7f39-a103-4608-ac37-7528a2eab576 -->

1. Add `order:cancel`: a customer may cancel **their own** order while it's still `pending`; staff may cancel any pending order. Write the rule in `PERMISSIONS`/`can`, the method in the service, and `POST /orders/<int:order_id>/cancel`. Cancelling should give the portions back, in a transaction.
2. Write a test (with the in-memory repositories) that Ada gets `not_found` for Bayo's order and her own order works. Write another that Ada's list never contains anyone else's order.
3. Show `customer_id` only to staff in order responses, through an order presenter like the dish one.

**Done when** Ada can cancel her own pending order and gets 404 for Bayo's, a cancelled order's portions are back on the menu, a customer cancelling a ready order gets 422, and both tests pass.

## Before moving on
<!-- bite: b4cc2650-4971-440e-8de8-e089fd23ca5e -->

Mama Put API now decides what everyone may do: a written policy, permission checks on routes, ownership checks in services that demand the actor, lists scoped in the database, and refusals that leak nothing.

But all of that assumes requests come from our own app, politely, one at a time. Out on the internet, nobody is polite. Someone will try 10,000 passwords against Ada's account. A browser page on another website will try to call our API with a customer's credentials. Someone will upload a "photo" of jollof that's actually a program. That's security.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Security 1]]. Security headers, what CORS is (and isn't), and rate limits that make password guessing hopeless.

## Related
<!-- bite: 0ce767f7-614c-4106-b096-c0df808214f2 -->

- [[backend/07-auth/05-authorization-1/index|Authorization]] — the idea in any framework
- [[backend/frameworks/flask/04-who-can-do-what/028-authorization-1|Previous: Authorization 1]]
- [[cybersecurity/index|Cybersecurity]] — the OWASP lists and the attacks behind them

## About this lesson
<!-- bite: 495fdecc-924c-4c84-94c8-17d41aac7aaf -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/029-authorization-2|Authorization 2]] in Flask idiom (actor-first service signatures enforced at runtime rather than by a compiler, database-scoped lists, per-request DB role freshness stated against the token-claim sibling), and not run as a whole. The refusal mapping (401/403/404 and owner/staff 200s) is asserted in `scripts/diagrams/backend_flask.py`; ownership walks were verified in scratch with the test client (owner 200, other customer 404, staff 200). Docs pin extension 35 → 36 with the admin route. Official runs are on this batch's live-check list.
- **Level:** Intermediate → Advanced. Lesson 29, part 2 of 2 on authorization, in [[backend/frameworks/flask/index|Flask]]. Covers object-level checks in services that require the actor, scoping lists in the database, broken object level authorization, choosing 401, 403 and 404, safe role changes (revocation, no self-demotion, logging, bootstrapping the first admin), and role-aware presenters.
