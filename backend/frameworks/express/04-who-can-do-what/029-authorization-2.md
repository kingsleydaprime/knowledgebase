---
id: b1c3f662-a76e-4f6e-bcf8-4c90a2d069db
---

# Authorization 2: Whose Order Is It?

**An ownership check decides by the thing itself, not just the role: "a customer may read an order *if it's theirs*".**

## Before you start
<!-- bite: f1c0fb1a-3335-45f3-b7fa-9359d8da7681 -->

You should have `policy.ts` and `requirePermission` from [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Authorization 1]].

After this lesson you will be able to:

1. Check permission on *this particular* order, inside the service, where the order is loaded.
2. Make it hard to forget a check, by making services demand to know who's asking.
3. Choose between 401, 403 and 404 for a refusal, and know why the choice matters.
4. Change someone's role safely.

## What an ownership check is
<!-- bite: 335ded38-6c10-48fb-885f-f7c4f7387bc3 -->

The policy checks roles at the door. But Ada and Bayo are both customers, and Ada still can read order 7, which is Bayo's. So where does "is this order *yours*?" get checked, and what should Ada hear when it isn't? An ownership check needs the loaded order, so it can't happen before the order is fetched.

This is part 2 of 2. We move the check into the services, scope lists in the database, pick the right refusal, and handle role changes and what each role sees.

## Where we stopped
<!-- bite: feb2dd7c-4995-4987-b4c5-2fd7aeb6d76f -->

Part 1 checks roles before a route runs, so a customer can't change the menu. But `GET /v2/orders/7` still works for any logged-in customer: the middleware only sees the id `7`, not whose order it is. That hole has a name, **broken object level authorization**, and it's the number one risk on OWASP's list of API security risks.

## Terms used in this lesson
<!-- bite: 434f55c2-fb40-4d3d-815d-fd50c2983fb1 -->

1. **Ownership check**: This is deciding by the thing itself: "a customer may read an order *if it's theirs*". Rules that look at the thing, not just the role, are sometimes called **attribute-based**.
2. **Actor**: This is the person (or program) doing something. Services will take the actor as their first argument.

## Step 1: object-level checks, in the service
<!-- bite: 41847419-a2da-4ba6-b341-8daa953d34eb -->

Now the harder hole: Ada and order 7. A middleware can't check it, because it runs *before* the order is loaded. It only knows the id in the URL, not whose order that is.

So the check goes where the order is loaded: the service. And here's the trick that makes it hard to forget: **every service method that touches protected data takes the actor as its first argument.**

```ts
// src/orders/orders.service.ts
import type { AuthUser } from "../auth/auth.types.ts";
import { can } from "../auth/policy.ts";
import { AppError, notFound, ruleBroken } from "../shared/errors.ts";

export function createOrdersService(deps: { ordersRepository: OrdersRepository; menuService: MenuService }) {
  const { ordersRepository, menuService } = deps;

  return {
    async get(actor: AuthUser, id: string): Promise<Order> {
      const order = await ordersRepository.findById(id);
      if (!order || !can(actor, "order:read", order)) throw notFound("Order", id);
      return order;
    },

    async list(actor: AuthUser, options: ListOrdersOptions) {
      const scope = can(actor, "order:list-all") ? {} : { customerId: actor.id };
      return ordersRepository.listOldestFirst({ ...options, ...scope });
    },

    async updateStatus(actor: AuthUser, id: string, status: OrderStatus) {
      if (!can(actor, "order:update-status")) {
        throw new AppError("forbidden", "not-allowed", "Only kitchen staff can change an order's status.");
      }
      const order = await ordersRepository.updateStatus(id, status);
      if (!order) throw conflict("bad-status-change", "That status change isn't allowed.");
      return order;
    },

    async place(actor: AuthUser, dishId: string, quantity: number): Promise<Order> {
      // ...the rules from Errors and Structured Responses 1 and Data with PostgreSQL 3, with customerId: actor.id
    },
  };
}
```

Look at what this buys:

1. **You can't call `ordersService.get(id)` any more.** TypeScript requires `get(actor, id)`. Every caller, today's REST route, the GraphQL API in GraphQL 1, a background job, has to say *who* is asking, and the check runs every time. You can forget to write `requirePermission` on a route; you can't forget an argument the compiler demands.
2. **Lists are scoped, not filtered afterwards.** A customer's list adds `customerId = actor.id` to the **database query** (`listOldestFirst` gains an optional `customerId` filter, using the same `add()` pattern from Pagination, Filtering, Searching, Sorting and Field Selection 1). We never load everyone's orders and then throw some away. A list that's filtered in JavaScript is one bug away from leaking.
3. **Ada gets 404 for Bayo's order, not 403.** More on that in a moment.

The route just passes `req.user` along:

```ts
router.get("/:id", requireUser, async (req, res) => {
  const { id } = validate(OrderIdSchema, req.params, "params");
  res.json({ data: await ordersService.get(req.user!, id) });
});

router.get("/", requireUser, async (req, res) => {
  const query = validate(ListOrdersQuerySchema, req.query, "query");
  const page = await ordersService.list(req.user!, { ...query, after: query.cursor ? decodeCursor(query.cursor) : undefined });
  res.json({ data: page.items, meta: { limit: query.limit, nextCursor: page.next ? encodeCursor(page.next) : null } });
});
```

The same `GET /orders` route now serves two people. The kitchen screen gets every pending order; Ada's phone gets Ada's orders. One route, one policy, scoped in the database.

## Step 2: 401, 403 or 404?
<!-- bite: f0082d06-c3f3-4d23-967a-3c92e7444fc6 -->

Three different "no"s, and clients treat them differently:

1. **401 Unauthorized**: "I don't know who you are." No token, or a bad one. The app should send the user to log in.
2. **403 Forbidden**: "I know who you are, and you're not allowed." A customer trying to change the menu. The app should say "you can't do that", not ask them to log in again.
3. **404 Not Found**: "There's no such thing, as far as you're concerned."

For Ada and Bayo's order, we use **404**, on purpose. A 403 would say "order 7 exists, but it's not yours", which tells Ada that order 7 is real, and lets an attacker count how many orders Mama Put gets a day by probing ids. A 404 tells her nothing she didn't know.

The rule of thumb: **if the person shouldn't even know the thing exists, answer 404. If the existence isn't secret, but the action is not allowed, answer 403.** The menu is public, so a customer trying to delete a dish gets 403. Orders are private, so other people's orders are 404.

(Ids that count up, 1, 2, 3, make probing easy even with 404s. Many APIs use random ids, like UUIDs, for private things, so there's nothing to count. That's defence in depth: the policy is what keeps Ada out; random ids just give attackers less to work with.)

## Seeing which refusal
<!-- bite: fc7058cc-dd15-41c2-abae-473e4bdb2110 -->

The three questions, in the order the API asks them.

![Choosing the refusal: not logged in is 401; logged in but not allowed is 403 when the thing is public, like a customer deleting a dish, and 404 when its existence is private, like Ada asking for Bayo's order 7](../../../images/ex-which-refusal.svg)

## Step 3: changing roles, safely
<!-- bite: e5602420-f73a-44f0-91c5-ed729a416dc5 -->

Mama needs to make new cooks into staff without touching `psql`. Add an admin route:

```ts
// src/admin/admin.routes.ts
router.patch("/users/:id/role", requirePermission("user:change-role"), async (req, res) => {
  const { id } = validate(UserIdSchema, req.params, "params");
  const { role } = validate(z.object({ role: z.enum(["customer", "staff", "admin"]) }), req.body, "body");
  res.json({ data: await adminService.changeRole(req.user!, id, role) });
});
```

And in `adminService.changeRole`:

```ts
async changeRole(actor: AuthUser, userId: string, role: Role) {
  if (!can(actor, "user:change-role")) throw new AppError("forbidden", "not-allowed", "Only an admin can change roles.");
  if (userId === actor.id && role !== "admin") {
    throw ruleBroken("cannot-demote-self", "You can't remove your own admin role. Ask another admin.");
  }
  const user = await users.updateRole(userId, role);
  if (!user) throw notFound("User", userId);
  await refreshTokens.revokeAllForUser(userId);
  console.info({ event: "role-changed", by: actor.id, user: userId, role });
  return user;
}
```

Three details that matter:

1. **The role is inside the access token**, from Authentication 2. So after Mama demotes a cook, his *current* token still says `staff` for up to 15 minutes. Revoking his refresh tokens means that when it expires, he can't get a new one with the old role; he has to log in again and gets a token with his new role. If even 15 minutes is too long for your business, check the role from the database on dangerous actions. Short tokens are a trade between speed and how quickly changes take effect.
2. **An admin can't demote themselves**, so Mama Put can never end up with zero admins by accident.
3. **Role changes are logged**, with who did it. Who changed permissions, and when, is exactly what you need to know after something goes wrong. In [[backend/frameworks/express/08-production/075-observability-1|Observability 1]] it becomes a proper audit log.

How does the first admin get made? Once, by hand: `UPDATE users SET role = 'admin' WHERE email = 'mama@example.com'`, or a one-off script. Never a route that anyone can call "if there are no admins yet". That route will be found.

## Step 4: what each role sees
<!-- bite: e039d25a-f3f3-4804-84e8-427122d1fd06 -->

Authorization can also decide *which fields* someone sees. Customers don't need `portionsLeft` (Mama would rather they didn't know the pot is nearly empty; it makes people rush), but the kitchen does.

The presenter from Versioning 1 takes the viewer into account:

```ts
presentDish: (dish, viewer?: AuthUser) => ({
  id: dish.id,
  name: dish.name,
  price: { amount: dish.priceKobo, currency: "NGN" },
  available: dish.available,
  ...(viewer && can(viewer, "menu:write") ? { portionsLeft: dish.portionsLeft } : {}),
}),
```

Same route, same data, different view. It's the policy again, deciding at the edge what each actor may see.

## The TypeScript in this lesson
<!-- bite: da2c88d4-f94b-4e56-ad8a-93ab6774d39c -->

1. **`resource?.customerId != null`**: `!=` (with one `=`) is the one place we use loose comparison on purpose: `x != null` is true when `x` is neither `null` nor `undefined`. It's a common, safe idiom for "has a value".
2. **`async get(actor: AuthUser, id: string)`**: Making `actor` a required first parameter is the whole "can't forget" design. TypeScript won't let anyone call `get` without it.
3. **`{ ...options, ...scope }`**: Spread both objects into one. If `scope` is `{ customerId: "1" }`, the result is the options plus that filter. If `scope` is `{}`, the options are unchanged.
4. **`...(condition ? { portionsLeft: ... } : {})`**: Spread an object that is either one field or nothing. It's a neat way to include a field only sometimes.
5. **`req.user!`**: The non-null assertion from Authentication 3, safe because `requireUser` or `requirePermission` already ran.

## Your project so far
<!-- bite: 4498343a-2d39-4cca-bedf-1808f79ab35d -->

```text
mama-put-api/
├── .env · .env.example · .gitignore · package.json · tsconfig.json
├── migrations/   001 … 010
├── openapi/      v1.json · v2.json (403s and 404s documented per route)
└── src/
    ├── server.ts · app.ts
    ├── api.ts                    ← mounts /admin too
    ├── types/express.d.ts
    ├── auth/
    │   ├── policy.ts             ← NEW: Action, RULES (the table), can()
    │   ├── require-permission.ts ← NEW: route-level checks
    │   └── auth.types.ts · auth.schemas.ts · auth.repositories.ts · users.pg-repository.ts
    │       refresh-tokens.pg-repository.ts · password.ts · tokens.ts · refresh-tokens.ts
    │       auth.service.ts · authenticate.ts · auth.routes.ts
    ├── admin/
    │   ├── admin.service.ts      ← NEW: changeRole (no self-demotion, revokes tokens, logs)
    │   └── admin.routes.ts       ← NEW: PATCH /admin/users/:id/role
    ├── menu/
    │   ├── menu.routes.ts        ← requirePermission("menu:write") replaces kitchenOnly
    │   └── menu.versions.ts      ← presenters take the viewer; portionsLeft for staff only
    ├── orders/
    │   ├── orders.service.ts     ← every method takes the actor; lists scoped; others' orders are 404
    │   ├── orders.pg-repository.ts ← listOldestFirst accepts a customerId filter
    │   └── orders.routes.ts      ← passes req.user to the service
    ├── docs/  db/
    └── shared/                   ← kitchen-only.ts DELETED
```

## Common mistakes
<!-- bite: 8afcea7b-de33-44dd-97ed-2e583e790d1f -->

1. **Checking login but not ownership.** The number one API security bug. If a route takes an id, ask "whose is it?".
2. **Filtering lists in JavaScript.** Scope the query. Don't load other people's data at all.
3. **403 for private things.** It confirms they exist. Use 404 when existence is secret.
4. **A "make me admin if none exists" route.** Bootstrap the first admin by hand.
5. **Forgetting tokens carry old roles.** After a role change, revoke refresh tokens, and know how long access tokens live.

## Check your understanding
<!-- bite: b480c731-0214-4f35-bfe1-f06b72dc5641 -->

Try each one before you open the answer.

1. <!-- q: open id="8c87fc29" -->
   Why can't a middleware stop Ada from reading Bayo's order?

   <details><summary>Answer</summary>

   The middleware runs before the order is loaded. It only sees the id `7`, not whose order that is. The check needs the order's `customerId`, so it belongs where the order is loaded: the service.

   </details>

2. <!-- q: open id="fc66e251" -->
   What stops a future developer from adding a GraphQL query that returns any order without a check?

   <details><summary>Answer</summary>

   `ordersService.get` requires the actor as its first argument and runs the policy inside. The GraphQL code has to call the service (it can't reach the repository directly), so it has to pass an actor, and the check runs.

   </details>

3. <!-- q: exact id="8b9e7743" answer="403" -->
   A customer calls `DELETE /v2/menu/1`. The menu is public. What status should they get?

   <details><summary>Answer</summary>

   403. The dish's existence isn't a secret; the action is what's not allowed. 404 is for things the person shouldn't know exist.

   </details>

4. <!-- q: exact id="89bab190" answer="404" -->
   Ada (a customer) calls `GET /v2/orders/7`, which is Bayo's order. What status should she get?

   <details><summary>Answer</summary>

   404. Telling her 403 would confirm order 7 exists; to her, someone else's order doesn't exist at all.

   </details>

5. <!-- q: open id="34525f63" -->
   Mama demotes Tunde from staff to customer at 2:00 pm. Access tokens last 15 minutes. Until when can he still change the menu, and how could you make that "never"?

   <details><summary>Answer</summary>

   Until his current access token expires, at most about 2:15 pm. His refresh tokens were revoked, so he can't get another staff token. To make it immediate, check the role from the database for menu writes instead of trusting the token, or keep a list of revoked token ids for the rest of their 15 minutes.

   </details>

## Practice
<!-- bite: 156c94b9-7e81-48d5-87e9-fe32ae9b94f3 -->

1. Add `order:cancel`: a customer may cancel **their own** order while it's still `pending`; staff may cancel any pending order. Write the rule in `RULES`, the method in the service, and `POST /orders/:id/cancel`. Cancelling should give the portions back, in a transaction.
2. Write a test (with the in-memory repositories) that Ada gets `notFound` for Bayo's order and her own order works. Write another that Ada's `list` never contains anyone else's order.
3. Show `customerId` only to staff in order responses, through an order presenter like the dish one.

**Done when** Ada can cancel her own pending order and gets 404 for Bayo's, a cancelled order's portions are back on the menu, a customer cancelling a ready order gets 422, and both tests pass.

## Before moving on
<!-- bite: 81ccf22b-ee20-43d5-b994-acdac9d4dc93 -->

Mama Put API now decides what everyone may do: a written policy, role checks on routes, ownership checks in services that can't be skipped, lists scoped in the database, and refusals that leak nothing.

But all of that assumes requests come from our own app, politely, one at a time. Out on the internet, nobody is polite. Someone will try 10,000 passwords against Ada's account. A browser page on another website will try to call our API with a customer's credentials. Someone will upload a "photo" of jollof that's actually a program. That's security.

**Next:** [[backend/frameworks/express/04-who-can-do-what/030-security-1|Security 1]]. Security headers, what CORS is (and isn't), and rate limits that make password guessing hopeless.

## Related
<!-- bite: 1c842e75-3982-448f-bbfe-3b036d796819 -->

- [[backend/frameworks/express/04-who-can-do-what/028-authorization-1|Previous: Authorization 1]]
- [[backend/07-auth/05-authorization-1/index|Authorization]] — the idea in any framework
- [[cybersecurity/index|Cybersecurity]] — the OWASP lists and the attacks behind them

## About this lesson
<!-- bite: 4cb313d4-a48d-413f-a622-3215ad3e3dca -->

**Level:** Intermediate → Advanced. Lesson 29, part 2 of 2 on authorization, in [[backend/frameworks/express/index|Express]]. Covers object-level checks in services that require the actor, scoping lists in the database, broken object level authorization, choosing 401, 403 or 404, safe role changes (revocation, no self-demotion, logging, bootstrapping the first admin), and role-aware presenters. Split from the single "Authorization" lesson on 2026-12-09.
