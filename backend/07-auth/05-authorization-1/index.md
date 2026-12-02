---
id: 4a0a9a02-71a3-4c63-954d-64849094e21d
---

# Authorization 1: Roles and Ownership

**Authorization is deciding what someone may do once you know who they are; it takes two checks on every request, whether their role allows this kind of action and whether this particular record is theirs, and missing the second is the most common security bug in real APIs.**

## What authorization is
<!-- bite: ccc29c56-380b-4ee2-abd9-a0694774aeb9 -->

Authentication told the API that this request is from Bola. **Authorization** decides what Bola may do now. It's a separate question, and an API can get authentication perfectly right and still let Bola read every order in the database.

There are two parts to it. **What kind of thing** may Bola do: customers may read orders, kitchens may mark them ready, admins may refund them. And **to which record**: Bola may read orders, but only her own. Most APIs do the first. This lesson is about the second, which is where the leaks are.

## Before you start
<!-- bite: e1b2646b-4115-4e1d-ba78-6fab9dd0a9d9 -->

You should have finished [[backend/07-auth/04-authentication-4/index|Authentication 4]]. Every caller now has an identity: a customer id, a kitchen, or a partner.

After this lesson you will be able to:

1. Tell authentication from authorization, and 401 from 403 from 404.
2. Give roles their permissions, and check them on the server.
3. Find and fix an insecure direct object reference.
4. Filter lists by who's asking, so they can't leak.

## Where we stopped
<!-- bite: cf72afdd-67de-456b-b6f3-377b0d03d25c -->

`GET /orders/:id` checks that someone is logged in, then returns the order. Today we add `api/authz.ts` with that check done two ways.

## Think of it like this
<!-- bite: 205d7b27-f7b6-4217-a39c-702da1450a42 -->

At Mama Put's office there's a cabinet of order slips. The rule is "customers may look at order slips". So when Bola asks for slip number 1, the clerk checks: is Bola a customer? Yes. Here's slip 1. It's Ada's, with Ada's address on it.

The careful clerk asks a second question: is slip 1 *Bola's*? No, so the careful clerk says "there's no slip 1 for you", exactly what they'd say if slip 1 didn't exist. Bola learns nothing.

**Where the picture stops working.** A clerk might get suspicious when Bola asks for slips 1, 2, 3, 4 in a row. Code doesn't get suspicious; it answers all 50, in under a second.

## Terms used in this lesson
<!-- bite: 1c1538ce-6826-4a7e-b3d2-5de741b61fa8 -->

1. **Authorization**: This is deciding whether a known caller may do a particular thing to a particular record.
2. **Role**: This is a named group of callers, such as customer, kitchen or admin, that share permissions.
3. **Permission**: This is one action a role may take, such as `order:read`.
4. **RBAC (role-based access control)**: This is giving permissions to roles and roles to people, instead of permissions to each person.
5. **IDOR (insecure direct object reference)**: This is returning or changing a record because the caller sent its id, without checking it's theirs. On APIs it's also called BOLA (broken object level authorization).

## Roles and permissions
<!-- bite: 5ca53e8c-08f0-4b53-b868-22c593e86b51 -->

Mama Put has three kinds of caller. Instead of giving each person their own list of permissions, each **role** gets one, and each person gets a role:

1. **customer**: `order:read`.
2. **kitchen**: `order:read`, `order:mark-ready`.
3. **admin**: `order:read`, `order:mark-ready`, `order:refund`.

Adding a new cook means giving them the kitchen role, not listing permissions again. The role comes from the session or the token the server issued, never from the request: a body saying `"role": "admin"` is [[backend/08-cross-cutting/02-validation-and-dtos-2/index|mass assignment]], not a role.

A role says what *kind* of thing you may do. It doesn't say *which* orders. That's the gap.

## Step 1: two ways to fetch an order
<!-- bite: 29ea7115-bc0e-46d1-ab73-e13da088f502 -->

Create `api/authz.ts`:

```ts
export type Role = "customer" | "kitchen" | "admin";
export type User = { id: number; role: Role; kitchenId?: number };
export type Order = { id: number; customerId: number; kitchenId: number; address: string; status: "cooking" | "ready" };
export type Answer = { status: 200 | 401 | 403 | 404; body?: unknown };

// What each role may do. The role comes from the session, never from the request.
export const PERMISSIONS: Record<Role, string[]> = {
  customer: ["order:read"],
  kitchen: ["order:read", "order:mark-ready"],
  admin: ["order:read", "order:mark-ready", "order:refund"],
};
export const can = (u: User, permission: string) => PERMISSIONS[u.role].includes(permission);

// The first way: check the role, then fetch the order by the id in the URL. Any customer can read any order.
export function getOrderRoleOnly(user: User | null, orders: Order[], id: number): Answer {
  if (!user) return { status: 401 };
  if (!can(user, "order:read")) return { status: 403 };
  const o = orders.find((x) => x.id === id);
  return o ? { status: 200, body: o } : { status: 404 };
}

// Whose order is it to see? The customer who placed it, the kitchen cooking it, or an admin.
const mayRead = (u: User, o: Order) =>
  u.role === "admin" || (u.role === "customer" && o.customerId === u.id) || (u.role === "kitchen" && o.kitchenId === u.kitchenId);

// The careful way: the role, then this order. Someone else's order is 404, the same as one that doesn't exist.
export function getOrder(user: User | null, orders: Order[], id: number): Answer {
  if (!user) return { status: 401 };
  if (!can(user, "order:read")) return { status: 403 };
  const o = orders.find((x) => x.id === id);
  return o && mayRead(user, o) ? { status: 200, body: o } : { status: 404 };
}

// Changing an order: if you may see it but not do this, 403 (hiding an order you can see is pointless).
export function markReady(user: User | null, orders: Order[], id: number): Answer {
  if (!user) return { status: 401 };
  const o = orders.find((x) => x.id === id);
  if (!o || !mayRead(user, o)) return { status: 404 };
  if (!can(user, "order:mark-ready")) return { status: 403 };
  o.status = "ready";
  return { status: 200, body: o };
}

// A list is filtered by who's asking, as part of fetching it. In SQL: WHERE customer_id = $1.
export const listOrders = (user: User, orders: Order[]) => orders.filter((o) => mayRead(user, o));
```

The lab has 50 orders: customers 1 to 5 take turns placing them, and kitchens 1 and 2 take turns cooking them. Ada is customer 1, Bola is customer 2.

**Done when** `api/authz.ts` exists.

## Step 2: changing the number in the URL
<!-- bite: ec750f8b-e07e-40e3-b6dd-a395a704beb1 -->

Bola is logged in. She opens her own order, `GET /orders/2`, then changes the 2 to a 1. Call `getOrderRoleOnly(bola, orders, 1)`. Then let her count from 1 to 60. Predict how many orders she reads.

<details><summary>What you should see</summary>

200, with Ada's order and Ada's address in Ikeja. Counting from 1 to 60, Bola reads all 50 orders, 40 of them other people's. Every check that ran passed: Bola is logged in, and customers may read orders. The check that never ran was "is this order Bola's?".

This is the bug: an **insecure direct object reference**. It tops the OWASP API Security list year after year, because it doesn't show up in testing: each tester only ever opens their own orders.

</details>

![Bola changes /orders/2 to /orders/1: with only a role check the API returns Ada's order with her address; with an ownership check it returns 404](../../images/bau-idor.svg)

**Done when** you can say which question the first version never asked.

## Step 3: the ownership check
<!-- bite: 7c50a8fb-5270-4b92-95d5-bc20f32a3f1d -->

Now call `getOrder` for Bola: Ada's order 1, an order 999 that doesn't exist, and her own order 2. Then count from 1 to 60 again.

<details><summary>What you should see</summary>

404, 404, 200. She reads 10 orders, all hers. Ada's order answers exactly like an order that doesn't exist, so Bola can't even learn that order 1 exists. And with nobody logged in, the answer is 401.

</details>

**Done when** Bola read exactly 10.

## Step 4: 401, 403 or 404
<!-- bite: a17e41d7-a0b5-4a7f-a462-f322912e78f0 -->

Call `markReady` four ways: nobody logged in, Ada on her own order, kitchen 1 on order 2 (cooked by kitchen 2), and kitchen 1 on order 1.

<details><summary>What you should see</summary>

401, 403, 404, 200. The three refusals each mean something different:

1. **401**: "I don't know who you are." Log in.
2. **403**: "I know who you are, and you can see this order, but you may not do this." Ada can see her order, so there's nothing to hide by saying 404.
3. **404**: "As far as you're concerned, this doesn't exist." Kitchen 1 has no business knowing about kitchen 2's orders.

</details>

![A decision path for one request: no identity gives 401; a record the caller may not see gives 404; a record they may see but an action they may not take gives 403; otherwise 200](../../images/bau-status-path.svg)

**Done when** you got 401, 403, 404, 200.

## Step 5: lists
<!-- bite: e0ab2040-1a28-4588-84ed-e9478bb11a98 -->

`GET /orders` returns many orders, so it can't check one id. List orders for Ada, for kitchen 1 and for an admin.

<details><summary>What you should see</summary>

10, 25 and 50. Every order in Ada's list is hers. In a real API this is the `WHERE customer_id = $1` in the query. Fetching everything and filtering afterwards in code is the same check, done in a place that's easy to forget; and a list endpoint that forgets it leaks every order at once, not one at a time.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py authorization-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** Ada's list held only her 10.

## Your turn
<!-- bite: da5d8a2e-33a4-4e26-9208-1276786c8585 -->

On your own, without the lab: Mama Put adds `GET /orders/:id/receipt`, `PATCH /orders/:id/address` and `GET /customers/:id/addresses`. For each, write who may call it, and the status code Bola gets when she uses Ada's id.

<details><summary>What you should see</summary>

The receipt: the customer who placed the order and admins; Bola gets 404 for Ada's order. Changing the address: only the customer who placed it, and only while it's being cooked; Bola gets 404 for Ada's, and Ada gets 403 for her own order once it's delivered, since she can see it but may no longer change it. Saved addresses: only that customer and admins; Bola gets 404 for `/customers/1/addresses`. Better still, give customers `GET /me/addresses`, with no id in the URL at all, so there's nothing to change.

</details>

**Done when** every one of your endpoints checks ownership, not just the role.

## Check your understanding
<!-- bite: b661fab7-8685-4600-99ff-151861c3647e -->

Try each one before you open the answer.

1. <!-- q: mcq id="3d6a0f91" -->
   A request comes with a valid session for Bola, and asks to read an order that belongs to Ada. Which check catches it?

   - [ ] authentication
   - [ ] the role check
   - [x] the ownership check on that order
   - [ ] input validation

   <details><summary>Answer</summary>

   Bola is who she says she is, and customers may read orders, so the first two pass. Only "is this order hers?" fails.

   </details>

2. <!-- q: exact id="9b2c7e40" answer="27" -->
   A food app has 30 orders, numbered 1 to 30. A customer owns orders 4, 11 and 19. The API checks only that the caller is logged in. The customer requests every number from 1 to 40. How many other people's orders do they read?

   <details><summary>Answer</summary>

   27. Every one of the 30 orders comes back; 3 are theirs, so 27 aren't. Numbers 31 to 40 don't exist.

   </details>

3. <!-- q: mcq id="c87f1d25" -->
   A kitchen account tries to mark another kitchen's order ready. Which answer gives the least away?

   - [ ] 401
   - [ ] 403, "you can't change this order"
   - [x] 404, the same as an order that doesn't exist
   - [ ] 200, but don't change it

   <details><summary>Answer</summary>

   403 admits the order exists. 404 tells them nothing they didn't know.

   </details>

4. <!-- q: gap id="1e4b8a63" answers="401;403" -->
   No session at all should get ___. A valid session asking to do something its role isn't allowed to, on a record it can see, should get ___.

   <details><summary>Answer</summary>

   401 means "who are you?"; 403 means "I know who you are, and no".

   </details>

5. <!-- q: open id="74f0c2a9" -->
   The front end only shows Bola a link to her own orders, so a teammate says the API doesn't need an ownership check. Explain why that's wrong.

   <details><summary>Answer</summary>

   The front end is a convenience for honest users; the API is reachable by anyone with an HTTP client. Bola can copy the request from her browser's network tab, change the id, and send it with curl, with her own valid session. Hiding a link stops nobody. Every authorization check has to be on the server, on every request.

   </details>

## Before moving on
<!-- bite: 77b7a320-81ad-4e90-99b2-f106b29452c3 -->

Each function here does its own checks. With three endpoints that's fine; with forty, one of them will forget. [[backend/07-auth/06-authorization-2/index|Authorization 2]] puts every rule in one place, and adds rules that depend on more than a role.

## Related
<!-- bite: 9bbaa3cd-acd9-451b-b855-09e35da6e9a9 -->

- [[cybersecurity/14-api-security/03-authorization-and-bola|Authorization and BOLA]]: the attacker's side, and the rest of OWASP's authorization family.
- [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|Testing a Backend 2]]: the three cases every endpoint's tests need: yours, someone else's, nobody's.
- [[backend/07-auth/index|07. Auth]]: the whole section.

## Seen in the wild
<!-- bite: ccb9104b-6728-4af3-8959-e5d6ebd5dd51 -->

- gees-arise: Postgres row-level security, authorization enforced at the data layer.
- [[concepts/interview/01-apis-auth-and-practices|Interview: Q5]]: RBAC, ABAC, ReBAC and the IDOR trap.

## About this lesson
<!-- bite: d3277c4e-c8e4-49d6-9014-1bea0b471eef -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 07, the first of two lessons on authorization.
- **Checked (once run):** the lab asserts: with the role-only check Bola reads Ada's order 1 and 50 of 60 numbers; with the ownership check Ada's order and a missing one are both 404, her own is 200, she reads 10, and nobody logged in gets 401; `markReady` gives 401, 403, 404, 200 for the four callers; lists hold 10 for Ada, 25 for kitchen 1 and 50 for an admin. The OWASP ranking is from the OWASP API Security Top 10, not from the lab.
- **History:** written on 2026-12-01. The old note "Authorization" (August 2026) kept its id here; its attribute rules, guards and least privilege moved to Authorization 2.
