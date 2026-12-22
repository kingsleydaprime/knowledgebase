---
id: cd0e61f8-af5a-4a25-a488-6008c2813e5c
---

# Authorization 2: Whose Order Is It?

**An ownership check decides by the thing itself, not just the role: "a customer may read an order *if it's theirs*".**

## Before you start
<!-- bite: 5c92eed9-18ec-45f0-9ac0-398862c21805 -->

You should have `policy.py` and `require_permission` from [[backend/frameworks/fastapi/04-who-can-do-what/028-authorization-1|Authorization 1]].

After this lesson you will be able to:

1. Check permission on *this particular* order, inside the service, where the order is loaded.
2. Make it hard to forget a check, by making services demand to know who's asking.
3. Choose between 401, 403 and 404 for a refusal, and know why the choice matters.
4. Change someone's role safely.

## What an ownership check is
<!-- bite: 5e711412-549e-451c-ba57-12a565ba7ade -->

The policy checks roles at the door. But Ada and Bayo are both customers, and Ada still can read order 7, which is Bayo's. So where does "is this order *yours*?" get checked, and what should Ada hear when it isn't? An ownership check needs the loaded order, so it can't happen before the order is fetched.

This is part 2 of 2. We move the check into the services, scope lists in the database, pick the right refusal, and handle role changes and what each role sees.

## Where we stopped
<!-- bite: 3d197beb-75f3-48ea-8e70-5d94758b082d -->

Part 1 checks roles before a route runs, so a customer can't change the menu. But `GET /v2/orders/7` still works for any logged-in customer: the dependency only sees the id `7`, not whose order it is. That hole has a name, **broken object level authorization**, and it's the number one risk on OWASP's list of API security risks.

## Terms used in this lesson
<!-- bite: 9d678509-3c36-4857-8d45-79b725278849 -->

1. **Ownership check**: This is deciding by the thing itself: "a customer may read an order *if it's theirs*". Rules that look at the thing, not just the role, are sometimes called **attribute-based**.
2. **Actor**: This is the person (or program) doing something. Services will take the actor as their first argument — in Python a required positional, which is the closest thing to a compile-time demand this language offers (see Step 1 for the honest limits).

## Step 1: object-level checks, in the service
<!-- bite: c9ed67b1-30ed-4250-b9f5-1b2a63ede6f0 -->

Now the harder hole: Ada and order 7. A dependency can't check it, because it runs *before* the order is loaded. It only knows the id in the URL, not whose order that is.

So the check goes where the order is loaded: the service. And here's the trick that makes it hard to forget: **every service method that touches protected data takes the actor as its first argument.**

```python
# app/orders/service.py (get/list/update_status shown; place and change_quantity follow)
from app.auth.models import AuthUser
from app.auth.policy import Resource, can
from app.shared.errors import AppError, conflict, not_found, rule_broken


async def get(self, actor: AuthUser, order_id: int) -> Order:
    order = await self._orders_repository.find_by_id(order_id)
    if order is None or not can(actor, "order:read", Resource(customer_id=order.customer_id)):
        raise not_found("Order", order_id)
    return order


async def list(self, actor: AuthUser, status, limit: int, after):
    customer_id = None if can(actor, "order:list-all") else actor.id
    return await self._orders_repository.list_oldest_first(
        status, limit, after, customer_id=customer_id
    )


async def update_status(self, actor: AuthUser, order_id: int, status: OrderStatus) -> Order:
    if not can(actor, "order:update-status"):
        raise AppError("forbidden", "not-allowed", "Only kitchen staff can change an order's status.")
    order = await self._orders_repository.update_status(order_id, status)
    if order is None:
        raise conflict("bad-status-change", "That status change isn't allowed.")
    return order
```

Look at what this buys:

1. **You can't call `orders_service.get(order_id)` any more** — well, you *can* call it, and Python will raise `TypeError` at runtime the moment the signature demands two arguments and gets one. That is weaker than a compiler refusal, and this lesson won't dress it up: it is a loud, immediate failure at the call site (in tests, the first time), not a silent pass. Every caller — today's REST route, the GraphQL API in GraphQL 1, a background job — has to say *who* is asking, and the check runs every time. Combined with Authentication 3's route-protection test, the remaining hole is a handler that never calls the service method at all, which the route test catches because the route itself must be guarded to pass.
2. **Lists are scoped, not filtered afterwards.** A customer's list adds `customer_id = actor.id` to the **database query** (`list_oldest_first` gains the optional `customer_id` filter, using the same `add()` placeholder pattern from Listing 1; the in-memory repository filters identically). We never load everyone's orders and then throw some away. A list that's filtered in application code is one bug away from leaking — and one `return` away from emailing the whole table to a debug log.
3. **Ada gets 404 for Bayo's order, not 403.** More on that in a moment.

The route just passes the dependency's user along:

```python
@orders_router.get("/{order_id}", response_model=Envelope[OrderOutV2])
async def get_order(order_id: int, user: AuthUser = Depends(require_user)):
    return {"data": present_order_v2(await orders_service.get(user, order_id), user)}
```

(and likewise list — which replaces the staff-key dependency Listing 2 put on it: the kitchen screen and Ada's phone now share one route, scoped by the service — and summary, which becomes `Depends(require_permission("order:list-all"))` since only staff may see all-status numbers).

The same `GET /orders` route now serves two people. The kitchen screen gets every pending order; Ada's phone gets Ada's orders. One route, one policy, scoped in the database.

## Step 2: 401, 403 or 404?
<!-- bite: b5313d2d-7b70-4444-9829-51189b146b51 -->

Three different "no"s, and clients treat them differently:

1. **401 Unauthorized**: "I don't know who you are." No token, or a bad one. The app should send the user to log in.
2. **403 Forbidden**: "I know who you are, and you're not allowed." A customer trying to change the menu. The app should say "you can't do that", not ask them to log in again.
3. **404 Not Found**: "There's no such thing, as far as you're concerned."

For Ada and Bayo's order, we use **404**, on purpose. A 403 would say "order 7 exists, but it's not yours", which tells Ada that order 7 is real, and lets an attacker count how many orders Mama Put gets a day by probing ids. A 404 tells her nothing she didn't know.

The rule of thumb: **if the person shouldn't even know the thing exists, answer 404. If the existence isn't secret, but the action is not allowed, answer 403.** The menu is public, so a customer trying to delete a dish gets 403. Orders are private, so other people's orders are 404.

(Ids that count up, 1, 2, 3, make probing easy even with 404s. Many APIs use random ids, like UUIDs, for private things, so there's nothing to count. That's defence in depth: the policy is what keeps Ada out; random ids just give attackers less to work with.)

## Seeing which refusal
<!-- bite: 82c839ce-0256-49c3-a8f9-7769fd132bc2 -->

The three questions, in the order the API asks them.

![Choosing the refusal: not logged in is 401; logged in but not allowed is 403 when the thing is public, like a customer deleting a dish, and 404 when its existence is private, like Ada asking for Bayo's order 7 (own order and staff read answer 200)](../../../images/fa-ownership.svg)

## Step 3: changing roles, safely
<!-- bite: 8038b614-717d-497f-8408-8491484729ee -->

Mama needs to make new cooks into staff without touching `psql`. Add an admin router:

```python
# app/admin/routes.py
@admin_router.patch("/users/{user_id}/role", response_model=Envelope[UserOut],
                    dependencies=[Depends(require_permission("user:change-role"))])
async def change_role(request: Request, user_id: int, body: RoleIn, actor: AuthUser = Depends(require_user)):
    return {"data": await admin_service.change_role(actor, user_id, body.role)}
```

And in `app/admin/service.py`:

```python
async def change_role(self, actor: AuthUser, user_id: int, role: Role) -> UserRecord:
    if not can(actor, "user:change-role"):
        raise AppError("forbidden", "not-allowed", "Only an admin can change roles.")
    if user_id == actor.id and role != "admin":
        raise rule_broken("cannot-demote-self", "You can't remove your own admin role. Ask another admin.")
    user = await self._users.update_role(user_id, role)
    if user is None:
        raise not_found("User", user_id)
    await self._refresh_tokens.revoke_all_for_user(user_id)
    print({"event": "role-changed", "by": actor.id, "user": user_id, "role": role})
    return user
```

Three details that matter:

1. **The role is inside the access token**, from Authentication 2. So after Mama demotes a cook, his *current* token still says `staff` for up to 15 minutes. Revoking his refresh tokens means that when it expires, he can't get a new one with the old role; he has to log in again and gets a token with his new role. If even 15 minutes is too long for your business, check the role from the database on dangerous actions. Short tokens are a trade between speed and how quickly changes take effect.
2. **An admin can't demote themselves**, so Mama Put can never end up with zero admins by accident.
3. **Role changes are logged**, with who did it. Who changed permissions, and when, is exactly what you need to know after something goes wrong. In [[backend/frameworks/fastapi/08-production/075-observability-1|Observability 1]] it becomes a proper audit log.

How does the first admin get made? Once, by hand: `UPDATE users SET role = 'admin' WHERE email = 'mama@example.com'`, or a one-off script. Never a route that anyone can call "if there are no admins yet". That route will be found.

The admin router mounts legacy + `/v1` + `/v2` like every other feature, adding one operation per mount: the contract pin goes 57 → **60** (regenerate `openapi.json`, update the test consciously — API Docs 2's discipline, applied).

## Step 4: what each role sees
<!-- bite: 5d858c89-e1ef-498a-8c4e-587f01d129e7 -->

Authorization can also decide *which fields* someone sees. Customers don't need `portions_left` (Mama would rather they didn't know the pot is nearly empty; it makes people rush), but the kitchen does. And customers never need anyone's `customer_id` on an order — staff do, for finding the phone number's owner.

The presenters from Versioning 1 take the viewer into account. `portions_left` becomes optional on the output models (`int | None = None`), routes gain `response_model_exclude_none=True`, and the presenter decides:

```python
def present_dish_v2(dish: Dish, viewer: AuthUser | None = None) -> DishOutV2:
    return DishOutV2(
        id=dish.id,
        name=dish.name,
        price=MoneyOut(amount=dish.price_naira * 100, currency="NGN"),
        available=dish.available,
        portions_left=dish.portions_left if viewer is not None and can(viewer, "menu:write") else None,
    )
```

Same route, same data, different view per caller — with `response_model_exclude_none=True` on the route, a customer's dish simply has no `portions_left` key (not a `null`): the field is absent, exactly as if the presenter had never set it. It's the policy again, deciding at the edge what each actor may see. (If you did Versioning 2's kobo practice, this is `price_kobo` arithmetic instead — the viewer logic is untouched.)

## The Python in this lesson
<!-- bite: ce163d1b-075c-4078-ba4b-76f447f2d03b -->

1. **`async def get(self, actor: AuthUser, order_id: int)`**: A required positional parameter is Python's version of the demand: omitting it is an immediate `TypeError` at the call site. Weaker than a compiler refusal (Step 1 says so plainly), stronger than a convention nobody checks.
2. **`Resource(customer_id=order.customer_id)`**: Wrapping the loaded order into the policy's tiny resource shape, so `can()` never learns the `Order` model exists. Policy speaks `Resource`; services translate.
3. **`customer_id = None if can(...) else actor.id`**: The scoping decision in one expression: staff pass `None` (no filter), customers pass their own id (filter). The repository stays dumb and safe either way.
4. **`raise not_found(...)` for someone else's order**: `not_found` builds the same `AppError` whether the row is missing or merely not yours — the 404-leaks-nothing property is structural, not a special case in the route.
5. **`response_model_exclude_none=True`**: A route option telling FastAPI to omit `None` fields when serialising through the response model. That is what turns "presenter set it to `None` for this viewer" into "the key doesn't exist for this caller".

## Your project so far
<!-- bite: 5ed5dbe4-d9df-48a1-813e-64200ca27b8d -->

```text
mama-put/
├── openapi.json          ← regenerated: 60 operations (admin route × 3 mounts)
└── app/
    ├── factory.py        ← mounts /admin legacy + /v1 + /v2 (contract pin 57 -> 60)
    ├── auth/
    │   ├── policy.py · dependencies.py   (from Authorization 1)
    │   └── service.py · routes.py · tokens.py · ...
    ├── admin/
    │   ├── service.py        ← NEW: change_role (no self-demotion, revokes tokens, logs)
    │   └── routes.py         ← NEW: PATCH /admin/users/{user_id}/role
    ├── menu/
    │   ├── routes.py         ← write routes behind require_permission (Authorization 1)
    │   └── versions.py       ← presenters take the viewer; portions_left staff-only
    ├── orders/
    │   ├── service.py        ← every method takes the actor; lists scoped in the repository
    │   ├── pg_repository.py  ← list_oldest_first accepts a customer_id filter
    │   └── routes.py         ← passes the dependency user to the service;
    │                            summary behind require_permission("order:list-all")
    └── shared/               ← kitchen_only.py DELETED in Authorization 1
```

## Common mistakes
<!-- bite: 11140230-86af-4b06-8910-4e6635003501 -->

1. **Checking login but not ownership.** The number one API security bug. If a route takes an id, ask "whose is it?".
2. **Filtering lists in application code.** Scope the query. Don't load other people's data at all.
3. **403 for private things.** It confirms they exist. Use 404 when existence is secret.
4. **A "make me admin if none exists" route.** Bootstrap the first admin by hand.
5. **Forgetting tokens carry old roles.** After a role change, revoke refresh tokens, and know how long access tokens live.
6. **Claiming the actor parameter is a compile-time guarantee in Python.** It is a loud runtime `TypeError` plus the route-protection test. Say it straight, guard it with tests.

## Check your understanding
<!-- bite: 6c0776b4-0161-4199-98b6-b8f01b37bb2c -->

Try each one before you open the answer.

1. <!-- q: open id="200fa7ac" -->
   Why can't a dependency stop Ada from reading Bayo's order?

   <details><summary>Answer</summary>

   Dependencies run before the handler, and before the order is loaded. The dependency only sees the id `7`, not whose order that is. The check needs the order's `customer_id`, so it belongs where the order is loaded: the service.

   </details>

2. <!-- q: open id="1aa89d6c" -->
   What stops a future developer from adding a GraphQL query that returns any order without a check?

   <details><summary>Answer</summary>

   `orders_service.get` requires the actor as its first argument and runs the policy inside; calling it without an actor is an immediate `TypeError`. The GraphQL code has to call the service (it can't reach the repository directly without breaking the layering), so it has to pass an actor, and the check runs. (In Python the demand is runtime-loud rather than compile-time — the route-protection tests are the other half of the guard.)

   </details>

3. <!-- q: exact id="a8059e22" answer="403" -->
   A customer calls `DELETE /v2/menu/1`. The menu is public. What status should they get?

   <details><summary>Answer</summary>

   403. The dish's existence isn't a secret; the action is what's not allowed. 404 is for things the person shouldn't know exist.

   </details>

4. <!-- q: exact id="3aa50d09" answer="404" -->
   Ada (a customer) calls `GET /v2/orders/7`, which is Bayo's order. What status should she get?

   <details><summary>Answer</summary>

   404. Telling her 403 would confirm order 7 exists; to her, someone else's order doesn't exist at all.

   </details>

5. <!-- q: open id="397465ef" -->
   Mama demotes Tunde from staff to customer at 2:00 pm. Access tokens last 15 minutes. Until when can he still change the menu, and how could you make that "never"?

   <details><summary>Answer</summary>

   Until his current access token expires, at most about 2:15 pm. His refresh tokens were revoked, so he can't get another staff token. To make it immediate, check the role from the database for menu writes instead of trusting the token, or keep a list of revoked token ids for the rest of their 15 minutes.

   </details>

## Practice
<!-- bite: 329aea72-25f9-415f-a01a-aa71fbe75def -->

1. Add `order:cancel`: a customer may cancel **their own** order while it's still `pending`; staff may cancel any pending order. Write the rule in `RULES` (and extend the policy test so the gap guard covers it), the method in the service taking the actor, and `POST /orders/{order_id}/cancel`. Cancelling should give the portions back, in a transaction.
2. Write a test (with the in-memory repositories) that Ada gets `not_found` for Bayo's order and her own order works. Write another that Ada's `list` never contains anyone else's order.
3. Show `customer_id` only to staff in order responses, through an order presenter like the dish one.

**Done when** Ada can cancel her own pending order and gets 404 for Bayo's, a cancelled order's portions are back on the menu, a customer cancelling a ready order gets 422, and both tests pass.

## Before moving on
<!-- bite: e4a2b678-b761-4b78-bd92-5ede28780697 -->

Mama Put API now decides what everyone may do: a written policy, role checks on routes, ownership checks in services that demand the actor, lists scoped in the database, and refusals that leak nothing.

But all of that assumes requests come from our own app, politely, one at a time. Out on the internet, nobody is polite. Someone will try passwords against Ada's account until one works. A browser page on another website will try to call our API with a customer's credentials. Someone will upload a "photo" of jollof that's actually a program. That's security.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Security 1: Headers, CORS and Rate Limits]]. Security headers, what CORS is (and isn't), and rate limits that make password guessing hopeless.

## Related
<!-- bite: c819ff8d-716e-4778-9e85-70f0c34f1b60 -->

- [[backend/frameworks/fastapi/04-who-can-do-what/028-authorization-1|Previous: Authorization 1]]
- [[backend/07-auth/05-authorization-1/index|Authorization]] — the idea in any framework
- [[cybersecurity/index|Cybersecurity]] — the OWASP lists and the attacks behind them

## About this lesson
<!-- bite: dce26806-7742-47f7-8f89-2d715496e4bf -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/029-authorization-2|Authorization 2]] in FastAPI idiom, and not run. Two honesty points are taught in place: services demanding the actor first is a runtime `TypeError` in Python, not Express's compile-time refusal (the route-protection test carries the other half), and viewer-dependent presenter fields use optional output fields plus `response_model_exclude_none=True`. The admin mount moves the OpenAPI contract pin 57 → 60, regenerated in-lesson. Live-check risks: `response_model_exclude_none` propagation through the generic `Envelope`, presenter signature changes across all mounts, and scoped-list SQL in both repositories.
- **Level:** Intermediate → Advanced. Lesson 29, part 2 of 2 on authorization, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers object-level checks in services that require the actor, scoping lists in the database, broken object level authorization, choosing 401, 403 or 404, safe role changes (revocation, no self-demotion, logging, bootstrapping the first admin), and role-aware presenters.
