---
id: f9c4e752-2ee1-47ad-8f7d-4badbb1bbee3
---

# Hexagonal and Clean Architecture 1: Turning the Arrow Round

**Hexagonal architecture is a way of arranging a backend so the business rules depend on nothing outside them: the rules say what they need, and the database, the payment provider and the web framework are built to fit.**

## What hexagonal architecture is
<!-- bite: 8fa6b4e2-884e-4412-8df9-b8afb27e259e -->

You'll also hear it called **ports and adapters**, **onion architecture** or **clean architecture**. They're mostly the same idea, which [[backend/04-structuring-a-backend/10-hexagonal-and-clean-architecture-2/index|part 2]] untangles.

[[backend/04-structuring-a-backend/01-layers-1/index|Layers]] put the rules in a service. But the service still imports the repository, and the repository imports the database driver, so the rules still lean on PostgreSQL. This lesson turns that last arrow round, then builds the purest part of a hexagonal app: Mama Put's pricing rules, with no I/O at all.

## Before you start
<!-- bite: 611cbac2-6c27-4371-87df-638a35740a49 -->

You should have finished [[backend/04-structuring-a-backend/08-dependency-injection-2/index|Dependency Injection 2]]: hexagonal architecture is dependency injection with one extra rule about where the interfaces live.

After this lesson you will be able to:

1. Draw the hexagon and say which way every import points.
2. Say why *where the interface file lives* is the whole trick.
3. Write business rules as pure functions, and test them in milliseconds.

## Think of it like this
<!-- bite: ad2b33c4-5508-4bce-b85e-81d9f3246767 -->

A wall socket doesn't care what you plug into it: a lamp, a phone charger, a kettle. The socket was designed first, and every appliance is built to fit **it**. Nobody rewires the house for a new kettle.

**Hexagonal architecture makes your business rules the wall socket.** They say what shape of plug they accept, and databases, payment providers and web frameworks are the appliances built to fit.

**Where the analogy stops working.** Sockets are fixed by law, so they almost never change. Your ports *will* change as you learn what the business needs, and every adapter then changes with them. Ports are cheaper than rewiring, not free.

## Why this exists
<!-- bite: fcdfe9bf-daa3-4a57-9cff-eed0b9914185 -->

Look at the imports in plain layers. The orders service imports `PostgresOrdersRepository`, which imports the `pg` driver. So the rules depend on PostgreSQL through a chain, even though they never mention SQL.

![Plain layers: the orders service imports PostgresOrdersRepository, which imports the pg driver, so the arrows run outward to the database. Hexagonal: the orders service imports an OrderRepository port that lives in the domain, and PostgresOrdersRepository imports and implements that port, then imports the pg driver. The arrow between the rules and the database now points inward](../../images/bl-arrow-direction.svg)

In the hexagonal version, the domain declares "I need something that can save an order": a **port**, an interface it owns. PostgreSQL, or a list in memory, each provide an **adapter** that fits it. The rules don't know which is plugged in, and can't find out.

## Terms used in this lesson
<!-- bite: 8ecb2fb1-3172-4b87-90b8-c710530929a2 -->

1. **Domain**: This is the code that holds the business's things and rules: what an order is, what it costs, when it's valid. It knows nothing about databases or HTTP.
2. **Use case**: This is one thing a user can do, such as "place an order", written as a function that uses the domain's rules and its ports. It's also called an **application service**.
3. **Port**: This is an interface the domain or a use case *owns*, describing something it needs, such as "save an order" or "charge a customer".
4. **Adapter**: This is code that fulfils a port with a real technology: PostgreSQL, Paystack, a list in memory. Adapters import the domain; the domain never imports them.
5. **Driving adapter**: This is an adapter that *calls into* the app: an HTTP controller, a queue handler, a script. It's also called a **primary adapter**.
6. **Driven adapter**: This is an adapter the app *calls*: a repository, a payment client, an SMS sender. It's also called a **secondary adapter**.
7. **Dependency rule**: This is the rule that imports point only inward, toward the domain.
8. **Pure function**: This is a function whose result depends only on its arguments, and which reads or changes nothing outside itself: no database, no clock, no network.

## The hexagon
<!-- bite: 2d8a6f15-b0c4-4e79-93d1-7c5e2a0f8b46 -->

Put it all on one picture. The six sides mean nothing; it's just "many sides, many adapters":

![Driving adapters, the HTTP controller, the WhatsApp bot handler and the nightly import script, call into the application's use cases, such as placeOrder. The application uses the domain, which holds Order, the pricing rules and the ports OrderRepository and PaymentGateway, and imports nothing. Driven adapters, PostgresOrders, PaystackPayments and InMemoryOrders for tests, each implement a port in the domain](../../images/bl-hexagon.svg)

**Every arrow points in.** The driving adapters are the same three entry points from [[backend/04-structuring-a-backend/02-layers-2/index|Layers 2]]. What's new is the bottom half: the database and Paystack now point *at* the domain, not the other way round.

## The trick: where the interface lives
<!-- bite: 9e10c100-d357-4fd6-b23f-532ccca6059b -->

Here is the inversion in code (a fragment, not a lab):

```ts
// ── domain: owns the interface, imports nothing ──────────────
export interface OrderRepository {          // the PORT, written by the domain
  save(order: Order): Promise<void>;
}

// ── adapters: implements it, imports the domain ────────
import { OrderRepository } from "../domain/order";   // ← the arrow points INWARD
export class PostgresOrderRepository implements OrderRepository {
  async save(order: Order) { /* SQL */ }
}
```

The detail that makes it work is **which folder the interface file is in**:

![If the interface sits next to the Postgres code, in adapters/, then the domain imports from adapters and nothing is inverted, just more files. If it sits in the domain, the adapters import from domain/ and the domain imports nothing](../../images/bl-where-port-lives.svg)

*Who owns the interface* is the whole game.

## What you actually get
<!-- bite: d257ae48-34a1-4faf-be45-15864d9811dc -->

1. **The rules are testable with nothing running.** No database, no HTTP, no network. Tests take milliseconds and never fail because a server was slow. This is the real prize, and Steps 1 and 2 collect it.
2. **Many entry points for free.** HTTP, the bot and the nightly script are three driving adapters over one use case.
3. **Infrastructure choices can wait, and be changed.** Start with an in-memory repository and add PostgreSQL when you know how the data is read. Moving from Paystack to Flutterwave is one new adapter.
4. **The rules are findable.** "What are the rules for pricing an order?" has one answer: one file.

## Step 1: the pricing rules, pure
<!-- bite: 6f3b9d02-7e1a-4c85-a4f0-2b8d5c9e1a73 -->

The cheapest way to get the prize is to pull the tricky rules into pure functions. Create `api/domain/pricing.ts`:

```ts
// Mama Put's pricing rules, kept pure: no database, no HTTP, no clock, no network.
// Money is in kobo (₦1 = 100 kobo), so every amount is a whole number.
export const MENU: Record<string, number> = { jollof: 150_000, egusi: 200_000, "puff-puff": 30_000 };
export const DELIVERY_KOBO = 50_000;
export const FREE_DELIVERY_FROM = 500_000;

export type Line = { dish: string; plates: number };
export type Bill = { subtotal: number; discount: number; delivery: number; total: number };

export class UnknownDishError extends Error {}

export function subtotal(lines: Line[]): number {
  let sum = 0;
  for (const line of lines) {
    const price = MENU[line.dish];
    if (price === undefined) throw new UnknownDishError(`not on the menu: ${line.dish}`);
    sum += price * line.plates;
  }
  return sum;
}

// MAMA10 takes 10% off, rounded down to a whole kobo. Any other code takes nothing off.
export function discount(amount: number, code: string | null): number {
  return code === "MAMA10" ? Math.floor(amount / 10) : 0;
}

// Delivery is free when the food, after any discount, comes to ₦5,000 or more.
export function delivery(foodAfterDiscount: number): number {
  return foodAfterDiscount >= FREE_DELIVERY_FROM ? 0 : DELIVERY_KOBO;
}

export function bill(lines: Line[], code: string | null = null): Bill {
  const sub = subtotal(lines);
  const off = discount(sub, code);
  const fee = delivery(sub - off);
  return { subtotal: sub, discount: off, delivery: fee, total: sub - off + fee };
}
```

Money is in **kobo**, whole numbers, because fractions of a naira in floating point drift: `0.1 + 0.2` isn't `0.3` in JavaScript.

**Done when** `api/domain/pricing.ts` exists and imports nothing.

## Step 2: test the rules
<!-- bite: 0c6e4a28-91d3-4b57-8f1e-d3a5b7c90e14 -->

Before you look, work out the third row: 2 jollof and 1 egusi, with the code MAMA10.

![A table of three orders. 2 jollof: food ₦3,000, no discount, delivery ₦500, total ₦3,500. 2 jollof and 1 egusi: food ₦5,000, no discount, free delivery, total ₦5,000. The same with MAMA10: food ₦5,000, discount ₦500, so the food comes to ₦4,500, under ₦5,000, and the ₦500 delivery comes back: total ₦5,000](../../images/bl-pricing-cases.svg)

The discount saves ₦500, and the delivery fee it brings back costs ₦500. **The customer pays the same.** That's a business question for Mama Put, not a coding one: should delivery be judged before or after the discount? A pure function makes the rule easy to see, test and change.

`api/domain/pricing.test.ts` checks those three orders, the rounding of 10% (123,457 kobo gives 12,345 off), an unknown code (nothing off), and a dish that isn't on the menu (refused).

<details><summary>What you should see</summary>

```text
  # 2 jollof: ₦3,500
  # with MAMA10: food ₦4,500, delivery ₦500, total ₦5,000
ℹ tests 5
ℹ pass 5
ℹ fail 0
```

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py hexagonal-and-clean-architecture-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all five tests pass.

## Check your understanding
<!-- bite: 67fc4a31-6245-4442-998c-2466b5f30d16 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8f3a6c20" -->
   In plain layers, the orders service never imports the `pg` driver. Why does it still depend on PostgreSQL?

   - [ ] it doesn't
   - [x] through a chain: the service imports the repository, and the repository imports the driver
   - [ ] because the service runs SQL
   - [ ] because the controller imports the driver

   <details><summary>Answer</summary>

   Imports are followed through chains. The arrow points outward, service to repository to driver, so changing the database can reach the rules.

   </details>

2. <!-- q: mcq id="d42e9b17" -->
   Which of these is a driven adapter?

   - [ ] the HTTP controller
   - [ ] the WhatsApp bot's queue handler
   - [x] the Paystack payment client
   - [ ] the nightly import script

   <details><summary>Answer</summary>

   The app calls Paystack, so it's driven. The other three call into the app: they're driving adapters.

   </details>

3. <!-- q: exact id="3b7f0e85" answer="5400" accept="₦5,400|5,400|₦5400" -->
   Using Step 1's rules, what does 3 plates of egusi cost with the code MAMA10, in naira?

   <details><summary>Answer</summary>

   ₦5,400. Food is 3 × ₦2,000 = ₦6,000; MAMA10 takes ₦600 off, leaving ₦5,400, which is ₦5,000 or more, so delivery is free. ₦6,000 − ₦600 + ₦0 = ₦5,400.

   </details>

4. <!-- q: gap id="b06d1c39" answers="domain|application|domain layer" -->
   For the dependency to be inverted, the `OrderRepository` interface must live in the ___, not next to the PostgreSQL code.

   <details><summary>Answer</summary>

   The domain (or the application layer that uses it). If it lives with the PostgreSQL code, the domain has to import from the adapters, and nothing has been inverted.

   </details>

5. <!-- q: open id="6e15a8f2" -->
   A teammate wants `bill()` to read today's date, to add a Sunday surcharge. Why should the date come in as an argument instead?

   <details><summary>Answer</summary>

   Reading the clock inside makes `bill()` impure: its answer changes with the day you run it, so a test for the Sunday rule only passes on Sundays. Passed in as an argument, `bill(lines, code, today)`, a test can hand it any date. Reading the real clock is an adapter's job, at the edge.

   </details>

## Your turn
<!-- bite: 4a9c7e31-08d2-4f6b-b5e9-e1f3a2d70c86 -->

On your own, without the lab: Mama Put decides delivery should be judged **before** the discount, so a ₦5,000 order with MAMA10 still gets free delivery. Change the rule in one place, and change the one test whose answer changes.

<details><summary>What you should see</summary>

In `bill`, use `delivery(sub)` instead of `delivery(sub - off)`. The MAMA10 test now expects `{ subtotal: 500_000, discount: 50_000, delivery: 0, total: 450_000 }`: the customer pays ₦4,500. The other four tests are untouched, because nothing else uses that line. Nothing outside `pricing.ts` changed: no controller, no database.

</details>

**Done when** the changed test passes and the other four still do.

## Before moving on
<!-- bite: dad104e2-4c41-42ab-a55b-a11b76210211 -->

You can draw the hexagon with every arrow pointing in, say where a port must live, and keep the trickiest rules pure.

Pure rules are the inside. [[backend/04-structuring-a-backend/10-hexagonal-and-clean-architecture-2/index|Hexagonal and Clean Architecture 2]] builds the rest of the hexagon around a checkout: two ports, two adapters, a use case and a check that the domain imports nothing. Then it's honest about what all this costs.

## Related
<!-- bite: 87c84127-5927-465c-a5f1-7e45ae23d459 -->

- [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/in-other-languages|Hexagonal architecture in other languages]]: how each language's build enforces the dependency rule.
- [[concepts/01-best-practices/07-solid-principles/index|SOLID]]: the D is dependency inversion.
- [[concepts/02-design-patterns/02-structural-patterns/index|Structural patterns]]: the adapter pattern itself.

## About this lesson
<!-- bite: e2b755fb-bdd2-4444-ad74-c3ff5c8057a3 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". It's new; the old note's verified checkout lab is part 2's.
- **Level:** intermediate to advanced. Backend section 04, part 1 of 2 on hexagonal and clean architecture.
- **Checked (once run):** the lab asserts 2 jollof cost 350,000 kobo with delivery; 2 jollof and 1 egusi, 500,000 with free delivery; the same with MAMA10, a 50,000 discount, 50,000 delivery back, 500,000 total; 123,457 kobo gives 12,345 off; an unknown code gives 0; and pizza is refused. The picture script works out the same three bills and asserts them.
- **History:** split on 2026-12-01 from the August 2026 lesson "Hexagonal & Clean Architecture", which kept its id here; its sections 1 to 3 became this part, with a new pricing lab, and its worked example, costs, names and middle ground became part 2.
