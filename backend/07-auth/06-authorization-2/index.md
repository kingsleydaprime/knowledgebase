---
id: 6322b646-76c5-4214-8988-51b267b6e8a8
---

# Authorization 2: Policies in One Place

**A policy is one function that holds every rule about who may do what, looking at the caller, the record and the moment; routes name the action they need and one guard asks the policy, so a rule is written once, and a route that names nothing is refused instead of left open.**

## What a policy is
<!-- bite: bfa6159b-bfb3-49f6-ac63-ca25fd5e6598 -->

In [[backend/07-auth/05-authorization-1/index|Authorization 1]] each function did its own checks. That works for three endpoints. Mama Put now has forty, written by four people over a year, and each one has its own `if` at the top. Somewhere in the forty, one `if` is missing a condition, and nobody can see which by reading them.

A **policy** puts every rule in one place: `can(user, action, order, now)`. Routes don't check anything themselves; they say which action they are, and a **guard** that runs before every handler asks the policy. Then the rules can be read in one screen, and tested as a table.

## Before you start
<!-- bite: 65933e38-ae4b-4575-a38a-ea59af080104 -->

You should have finished [[backend/07-auth/05-authorization-1/index|Authorization 1]]: you have `api/authz.ts`, and you know the ownership check.

After this lesson you will be able to:

1. Write rules that depend on the record and the time, not only the role.
2. Keep every rule in one policy, and run one guard before every handler.
3. Make a forgotten rule refuse instead of allow.
4. Test who may do what as one table, and give each role no more than it needs.

## Where we stopped
<!-- bite: e248e555-da24-4fff-aed2-bfc7bd6d03f0 -->

`api/authz.ts` checks roles and ownership inside each function. Today we add `api/policy.ts`, with the same rules written two ways: scattered across handlers, and in one policy.

## Think of it like this
<!-- bite: 16209fae-f88d-4ac0-9e24-7ddc6954250a -->

Mama Put's office used to have a rule taped inside every drawer: "customers may cancel", "support may refund". Each was written by a different clerk, on a different day. One drawer's note forgot to say "their own order"; another forgot "up to ₦20,000". Nobody noticed, because nobody reads forty notes side by side.

So the manager takes all the notes down and writes one rulebook. Every clerk asks the rulebook before doing anything. And if a drawer has no rule in the rulebook at all, the answer is no until someone writes one.

**Where the picture stops working.** A clerk who finds no rule might use their judgement. Code with no rule does whatever the code below it does, which is usually "yes". That's why the default has to be written down as no.

## Terms used in this lesson
<!-- bite: a08d5628-7b1d-409a-8efd-acfdd27ea09e -->

1. **Policy**: This is one function, or one module, that decides every "may this caller do this action to this record now?".
2. **Guard**: This is code that runs before every handler and asks the policy, so handlers never decide for themselves. NestJS calls it a guard; other frameworks call it middleware or a policy check.
3. **ABAC (attribute-based access control)**: This is deciding from attributes of the caller, the record and the moment, such as the order's status or total, not only the caller's role.
4. **Deny by default**: This means anything not explicitly allowed is refused, including routes nobody wrote a rule for.
5. **Least privilege**: This means giving each role only what its job needs.

## Rules that need more than a role
<!-- bite: 3e7c20de-df63-4589-90fc-683e901e741a -->

Mama Put's real rules aren't "customers may cancel". They are:

1. **Cancel**: only your own order, only while it's still "placed", and only in the first 5 minutes.
2. **Mark ready**: only the kitchen cooking it, and only while it's "cooking".
3. **Refund**: support staff up to ₦20,000; admins any amount.

Each rule looks at the caller (role, id, kitchen), the order (owner, kitchen, status, total) and the time. That's **ABAC**. Roles still exist; they're one of the attributes.

## Step 1: two ways to write the rules
<!-- bite: 7fd0f36f-1c23-4fc0-a4c4-6e6bad2cf824 -->

Create `api/policy.ts`:

```ts
export type Role = "customer" | "kitchen" | "support" | "admin";
export type User = { name: string; id: number; role: Role; kitchenId?: number };
export type Order = {
  id: number; customerId: number; kitchenId: number;
  status: "placed" | "cooking" | "ready" | "delivered"; placedAt: number; totalKobo: number;
};
export type Action = "order.read" | "order.cancel" | "order.markReady" | "order.refund";
const MIN = 60_000;

// The scattered way: each handler wrote its own check, on a different day, by a different person.
export const scattered: Record<Action, (u: User, o: Order, now: number) => boolean> = {
  "order.read": (u, o) => u.role === "admin" || u.role === "support" || o.customerId === u.id || o.kitchenId === u.kitchenId,
  "order.cancel": (u, o) => u.role === "customer" && o.status === "placed",
  "order.markReady": (u, o) => u.role === "kitchen" && o.kitchenId === u.kitchenId && o.status === "cooking",
  "order.refund": (u) => u.role === "support" || u.role === "admin",
};

// The policy: every rule in one place. Each looks at the caller, the order and the time, not just the role.
export function can(u: User, action: Action, o: Order, now: number): boolean {
  const owns = u.role === "customer" && o.customerId === u.id;
  const cooks = u.role === "kitchen" && o.kitchenId === u.kitchenId;
  switch (action) {
    case "order.read": return owns || cooks || u.role === "support" || u.role === "admin";
    case "order.cancel": return owns && o.status === "placed" && now - o.placedAt <= 5 * MIN;
    case "order.markReady": return cooks && o.status === "cooking";
    case "order.refund": return u.role === "admin" || (u.role === "support" && o.totalKobo <= 2_000_000);
  }
}

// Every route names its action, and one guard runs before every handler.
// A route that names no action is refused for everyone, so forgetting fails closed.
export type Route = { method: string; path: string; action?: Action };

export function guard(route: Route, u: User | null, o: Order | undefined, now: number): 200 | 401 | 403 | 404 {
  if (!u) return 401;
  if (!route.action) return 403;
  if (!o || !can(u, "order.read", o, now)) return 404;
  return can(u, route.action, o, now) ? 200 : 403;
}

// Who may do what to one order, as a table a test can compare and a person can read.
export function matrix(check: (u: User, a: Action, o: Order, now: number) => boolean, users: User[], o: Order, now: number) {
  const actions: Action[] = ["order.read", "order.cancel", "order.markReady", "order.refund"];
  return Object.fromEntries(users.map((u) => [u.name, actions.filter((a) => check(u, a, o, now)).join(" ") || "-"]));
}
```

Read the four scattered checks slowly. Two of them are wrong. Can you find them before the test does?

**Done when** `api/policy.ts` exists.

## Step 2: the rules as a table
<!-- bite: 75ef1600-e805-4a61-8251-e08da80c5f66 -->

The test takes Ada's order (cooked by kitchen 1, placed 3 minutes ago, ₦35,000) and six callers, and prints what each may do, first by the scattered checks, then by the policy.

<details><summary>What you should see</summary>

Four rows are the same. Two differ: under the scattered checks, **Bola can cancel Ada's order** (the cancel check never asked whose order it is), and **support can refund ₦35,000** (the refund check forgot the limit). Neither is visible by reading one handler; both jump out of a table.

The policy's table is exactly what was meant: Ada may read and cancel; kitchen 1 and support may read; the admin may read and refund; Bola and kitchen 2 nothing. The test pins that table, so any later change to a rule shows up as a failing test with the row that changed.

</details>

![The permission table for Ada's order: six callers down the side, four actions across. Under the scattered checks Bola may cancel and support may refund, both marked red; under the policy those two cells are refused](../../images/bau-matrix.svg)

**Done when** you found the two wrong checks.

## Step 3: time, status and amount
<!-- bite: 682f01de-f3ff-4432-857a-7d9c1b712d8a -->

Now check the rules that need more than a role: Ada cancelling at 3 and at 6 minutes, kitchen 1 marking ready while "placed" and while "cooking", and support refunding ₦35,000 and ₦15,000.

<details><summary>What you should see</summary>

Allowed, refused; refused, allowed; refused, allowed. Each pair differs only in one attribute of the order or the clock. A role table can't say any of this; the policy says it in one line per action.

</details>

**Done when** all six answers matched.

## One guard for every route
<!-- bite: 65f1acc2-8a9f-40f5-8e74-9a59c592d22e -->

Handlers no longer decide. Each route says which action it is, and `guard` runs before every handler. It answers 401 with nobody logged in, 404 for an order the caller can't see, and 403 for an order they can see but an action they can't take, the same answers as Authorization 1, now in one place.

The important line is `if (!route.action) return 403`. A route someone added without naming an action is refused for everyone, even admins. Forgetting fails **closed**. The scattered way fails **open**: a handler with no check lets everyone in.

![Every request passes one guard before its handler: the guard reads the route's action and asks the policy; a route with no action is refused; only an allowed request reaches the handler](../../images/bau-guard.svg)

## Step 4: a route nobody wrote a rule for
<!-- bite: d107b61d-9f80-40da-9bef-2f8826e820b5 -->

Run the guard for: nobody cancelling, Bola cancelling Ada's order, Ada cancelling her own, and an admin calling `POST /orders/:id/reassign`, a route added last week with no action.

<details><summary>What you should see</summary>

401, 404, 200, 403. The admin is refused on the new route until someone decides who may reassign orders and writes it in the policy. That's annoying for a day, and much better than finding out later that customers could reassign orders too.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py authorization-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the admin got 403 on the new route.

## Least privilege
<!-- bite: 7da93940-58bb-4229-ac1a-f339dd11a441 -->

Support staff refund up to ₦20,000, not any amount. Support can read any order, but can't cancel one. Each role gets what its job needs and no more. When a support account is phished, or a support agent makes a mistake, the damage stops at ₦20,000.

Roles grow over time: someone needs one more thing, it's quicker to add it to a role than to make a new one. Read the permission table every few months and remove what nobody uses.

The same idea goes one level down. With Postgres **row-level security**, the database itself refuses to return rows the caller may not see, so even a query with a forgotten `WHERE` can't leak. It's a second line behind the policy, not a replacement.

## Your turn
<!-- bite: 85338300-5dc9-41b6-bdd4-9f9895ff7c7d -->

On your own, without the lab: Mama Put adds riders. A rider may read an order assigned to them, mark it "delivered" only when it's "ready" and only within 200 metres of the delivery address, and may never see the customer's phone number after delivery. Write the new rules in `can`, and the new rows of the permission table.

<details><summary>What you should see</summary>

A `rider` role with `riderId`, an `assignedRiderId` on the order, and the rider's position passed in with the request. `order.read`: `u.role === "rider" && o.assignedRiderId === u.id`. A new action `order.markDelivered`: assigned, `o.status === "ready"`, and the distance from the rider to the address at most 200 m. Phone numbers after delivery aren't a yes/no on the whole order, they're about a field: the policy says `order.readPhone` is allowed for the rider only while the status isn't "delivered", and the view leaves the phone out unless that's allowed. New table rows: the rider can read and deliver their assigned order and nothing else; other riders get "-".

</details>

**Done when** your rider can't read an order assigned to another rider.

## Check your understanding
<!-- bite: 57810ba2-2a4c-4cb0-a795-38166f24532c -->

Try each one before you open the answer.

1. <!-- q: mcq id="6a1f3c08" -->
   What does "deny by default" mean for a route that nobody wrote a rule for?

   - [ ] it's allowed for admins only
   - [ ] it's allowed until someone adds a rule
   - [x] it's refused for everyone until someone adds a rule
   - [ ] it returns 404

   <details><summary>Answer</summary>

   Forgetting a rule should make something stop working, which someone notices quickly, rather than make it open, which nobody notices.

   </details>

2. <!-- q: mcq id="d37b9e52" -->
   "Customers may cancel their own order only in the first 5 minutes." Why can't plain role-based access control express this?

   - [ ] roles can't hold the word "cancel"
   - [x] it depends on the order's owner and the time, not only the caller's role
   - [ ] five minutes is too short
   - [ ] customers don't have roles

   <details><summary>Answer</summary>

   A role says what kind of thing you may do. "Your own" is about the record and "5 minutes" is about the moment; both are attributes, which is ABAC.

   </details>

3. <!-- q: exact id="85e2c4a1" answer="2" -->
   A policy says support staff may refund orders up to ₦20,000, and admins any amount. Support agent Chidi tries to refund three orders: ₦12,500, ₦20,000 and ₦20,500. How many are allowed?

   <details><summary>Answer</summary>

   2. ₦12,500 and ₦20,000 are within the limit ("up to" includes ₦20,000); ₦20,500 isn't.

   </details>

4. <!-- q: mcq id="0b7d6f39" -->
   Why test authorization as one table of callers and actions, rather than one test per endpoint?

   - [x] a whole table shows a wrong cell that no single test was written to look for
   - [ ] tables run faster
   - [ ] endpoints can't be tested one by one
   - [ ] the table replaces the policy

   <details><summary>Answer</summary>

   A test per endpoint checks what its author thought of. A table checks every caller against every action, including Bola cancelling Ada's order, which nobody thought to test.

   </details>

5. <!-- q: open id="f490a2d6" -->
   A teammate adds `DELETE /orders/:id/notes` and forgets to give it an action. Describe what happens under the scattered way and under the guard, and which is better.

   <details><summary>Answer</summary>

   Scattered: the handler has no check, so anyone logged in, or anyone at all if the login check was also in the handler, can delete any order's notes, and nothing tells anyone. Guard: the route has no action, so the guard refuses everyone with 403; the teammate notices at once when even admins can't use it, and adds the rule. The guard is better because the mistake is loud and safe instead of silent and open.

   </details>

## Before moving on
<!-- bite: a8e69680-2113-4914-a539-5167aa63f555 -->

Mama Put's own logins and rules are done. But many customers would rather tap "Continue with Google" than make another password. [[backend/07-auth/07-oauth-1/index|OAuth 1]] lets someone else check who they are.

## Related
<!-- bite: 4e9c3c7e-b778-47a2-aeb1-d774ad2f2004 -->

- [[backend/07-auth/05-authorization-1/index|Authorization 1]]: roles, ownership and 401, 403 and 404.
- [[backend/frameworks/express/04-who-can-do-what/028-authorization-2|Express: authorization]] and [[backend/frameworks/net-http/04-who-can-do-what/028-authorization-1|net/http: authorization]]: the same guard in a framework.
- [[backend/05-database-internals/index|05. Database Internals]]: Postgres, where row-level security lives.

## About this lesson
<!-- bite: 8f78c756-4259-46e2-a768-4272cdd7ebec -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 07, the second of two lessons on authorization.
- **Checked (once run):** the lab asserts: under the scattered checks Bola may cancel Ada's order and support may refund ₦35,000; the policy's table for Ada's order is exactly ada "read cancel", bola "-", kitchen1 "read", kitchen2 "-", support "read", admin "read refund", and only bola and support differ; the six attribute cases give allowed, refused, refused, allowed, refused, allowed; the guard gives 401, 404, 200, and 403 for the route with no action.
- **History:** written on 2026-12-01 from the "ABAC", "Guards and policies" and "The principle of least privilege" parts of the August 2026 note "Authorization".
