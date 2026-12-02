---
id: 94f69661-27d2-4e0d-bd52-2006a3cfabad
---

# Hexagonal and Clean Architecture 2: A Checkout With Ports, and What It Costs

**A port is an interface the domain writes for something it needs, such as charging a customer, and an adapter is the code that fulfils it with a real tool, such as Paystack, or with a fake for tests.**

## What this lesson builds
<!-- bite: 73c2606b-1a55-472f-9610-10f98540d3be -->

In [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|part 1]] the arrow turned round and the pricing rules became pure. This part builds a whole small hexagon around Mama Put's checkout: a domain with two ports, a use case, two adapters, and a test that plays the composition root. Then it checks the dependency rule with one command.

The second half is the honest part: what this structure costs, the four names it goes by, and the cheap middle ground most teams should take instead.

## Before you start
<!-- bite: 80e3e100-9672-44c0-b562-d7bdc6096cd6 -->

You should have finished [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|Hexagonal and Clean Architecture 1]].

After this lesson you will be able to:

1. Define a port in the domain, fulfil it in an adapter, and test a use case with in-memory adapters.
2. Check that the domain imports nothing from the adapters.
3. Decide whether a service deserves this structure, or plain layers.

## Think of it like this
<!-- bite: fbd95f5e-c8e5-44f3-af8a-a48f909c161d -->

Mama Put's kitchen has a hatch in the wall marked "payments". The kitchen doesn't care who's behind it: today it's a Paystack terminal, in training it's a cashier with a notebook who says yes to everything under ₦10,000. The kitchen hands an amount through the hatch and gets back "paid" or "declined".

The hatch is a **port**. The terminal and the notebook are **adapters**.

**Where the analogy stops working.** A hatch costs one hole in a wall. In code, every port is an interface, an adapter, sometimes a mapper and a test, and that adds up. The second half of this lesson counts it.

## Terms used in this lesson
<!-- bite: d2395e0e-456f-439e-9625-fd4894f023dc -->

1. **Entity**: This is a domain object with an identity that lasts, such as an order with id `o1`, whatever happens to its status.
2. **Use case**: This is one thing a user can do, here `placeOrder`, written as a function that uses the domain and its ports.
3. **In-memory adapter**: This is an adapter that keeps everything in a plain list or object, used in tests and early development.
4. **Mapper**: This is code that converts between a domain object and another shape: a database row, or a DTO that crosses the API.
5. **Invariant**: This is a rule that must always be true, such as "an order's total is a whole number of kobo above 0".

## Step 1: the domain and its two ports
<!-- bite: 4007c39b-d9d9-4610-8346-20a599e71a0b -->

**Before you read on, predict:** in the folder tree below, which files may import from `adapters/`?

```text
hex/
├── place-order.test.ts
└── src/
    ├── domain/order.ts              entity, rules, and the two ports
    ├── application/place-order.ts   the use case
    └── adapters/in-memory.ts        driven adapters (a real app adds postgres.ts, paystack.ts)
```

```ts
// src/domain/order.ts — entities, rules and ports. Imports nothing outside domain/.
export type Order = { id: string; customerId: string; totalKobo: number; status: "pending" | "paid" };

export class InvalidTotalError extends Error {}
export class PaymentDeclinedError extends Error {}

export function newOrder(id: string, customerId: string, totalKobo: number): Order {
  if (!Number.isInteger(totalKobo) || totalKobo <= 0) throw new InvalidTotalError(`bad total: ${totalKobo}`);
  return { id, customerId, totalKobo, status: "pending" };
}

// Ports: the domain says what it needs, in its own words.
export interface OrderRepository {
  save(order: Order): Promise<void>;
}
export interface PaymentGateway {
  charge(customerId: string, amountKobo: number): Promise<{ ok: true; reference: string } | { ok: false }>;
}
```

`newOrder` keeps the invariant: a total that isn't a whole number of kobo above 0 never becomes an order. The two interfaces at the bottom are the ports, in the domain's own words: `charge`, not `POST /transaction/initialize`.

**Done when** `src/domain/order.ts` exists and imports nothing.

## Step 2: the use case
<!-- bite: 5dfc77cf-4472-4341-acac-889d87b11caa -->

```ts
// src/application/place-order.ts — one use case. Depends only on the domain.
import { newOrder, PaymentDeclinedError, type Order, type OrderRepository, type PaymentGateway } from "../domain/order.ts";

export function makePlaceOrder(deps: { orders: OrderRepository; payments: PaymentGateway; nextId: () => string }) {
  return async function placeOrder(customerId: string, totalKobo: number): Promise<Order> {
    const order = newOrder(deps.nextId(), customerId, totalKobo);
    const result = await deps.payments.charge(customerId, order.totalKobo);
    if (!result.ok) throw new PaymentDeclinedError(order.id);
    const paid: Order = { ...order, status: "paid" };
    await deps.orders.save(paid);
    return paid;
  };
}
```

![placeOrder for customer c1 and 250,000 kobo: newOrder checks the total is a whole number above 0; if not, as with 99.5, InvalidTotalError, nothing charged, nothing saved. If so, payments.charge; declined gives PaymentDeclinedError and nothing saved; ok saves the order with status paid](../../images/bl-place-order-flow.svg)

The use case only knows the two ports. It decides the order of things: check, then charge, then save, so a declined card never leaves an order behind.

**Done when** `src/application/place-order.ts` exists and imports only from `../domain/`.

## Step 3: two in-memory adapters
<!-- bite: 5087da7d-4d2f-4903-a5bc-b32f3cbeef3d -->

```ts
// src/adapters/in-memory.ts — driven adapters. They import the domain; never the reverse.
import type { Order, OrderRepository, PaymentGateway } from "../domain/order.ts";

export class InMemoryOrders implements OrderRepository {
  saved: Order[] = [];
  async save(order: Order) {
    this.saved.push(order);
  }
}

export class FakePayments implements PaymentGateway {
  declineAbove: number;
  constructor(declineAbove: number) {
    this.declineAbove = declineAbove;
  }
  async charge(_customerId: string, amountKobo: number) {
    return amountKobo > this.declineAbove ? { ok: false as const } : { ok: true as const, reference: "ref_1" };
  }
}
```

**Done when** `src/adapters/in-memory.ts` exists and imports only types from the domain.

## Step 4: the test, which wires it all
<!-- bite: 37dc8f54-3995-4ae9-a314-549ea76b5dde -->

The test plays the composition root: it builds the two in-memory adapters and hands them to the use case.

```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { makePlaceOrder } from "./src/application/place-order.ts";
import { FakePayments, InMemoryOrders } from "./src/adapters/in-memory.ts";
import { InvalidTotalError, PaymentDeclinedError } from "./src/domain/order.ts";

function setup(declineAbove = 1_000_000) {
  const orders = new InMemoryOrders();
  const placeOrder = makePlaceOrder({ orders, payments: new FakePayments(declineAbove), nextId: () => "o1" });
  return { orders, placeOrder };
}

test("a paid order is saved with status paid", async () => {
  const { orders, placeOrder } = setup();
  await placeOrder("c1", 250_000);
  assert.deepEqual(orders.saved, [{ id: "o1", customerId: "c1", totalKobo: 250_000, status: "paid" }]);
});

test("a declined payment saves nothing", async () => {
  const { orders, placeOrder } = setup(100);
  await assert.rejects(placeOrder("c1", 250_000), PaymentDeclinedError);
  assert.equal(orders.saved.length, 0);
});

test("the domain rejects a fractional total before any payment is attempted", async () => {
  const { orders, placeOrder } = setup();
  await assert.rejects(placeOrder("c1", 99.5), InvalidTotalError);
  assert.equal(orders.saved.length, 0);
});
```

**Lab:** these files are in [`backend/04-structuring-a-backend/10-hexagonal-and-clean-architecture-2/labs/typescript/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/backend/04-structuring-a-backend/10-hexagonal-and-clean-architecture-2/labs/typescript). From the vault root, `python3 labs/run.py hexagonal-and-clean-architecture-2/typescript` runs them and checks this page still shows the same code.

**Run it.** From the `hex/` folder: `node --test`. Node 23.6 or later runs these `.ts` files directly; checked with Node 26. Expected:

```text
ℹ tests 3
ℹ pass 3
ℹ fail 0
```

**Done when** all three tests pass.

## Checking the dependency rule
<!-- bite: be2e55bc-fa62-44b1-ab1f-ef711e0af4e4 -->

The answer to the prediction: **none of the `src/` code imports `adapters/`** — only the test, which plays the role of the composition root. You can check the dependency rule from the `hex/` folder with:

```bash
grep -rn 'from "\.\./adapters' src/domain src/application || echo "no violations"
```

which prints `no violations`. In a real project, make it a lint failure with ESLint's `import/no-restricted-paths` (zone: target `./src/domain`, from `./src/adapters`), as shown in [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|layer vs feature]].

## Two details from the lab
<!-- bite: 4b9fd12b-621e-4ba6-bf65-a561f059d930 -->

**Why `FakePayments` has a plain field instead of `constructor(private readonly …)`.** Node's built-in TypeScript support only strips types; parameter properties generate code, so it rejects them. The fragment in part 1 uses them because a normal `tsc` build supports them.

**What a real Paystack adapter changes.** One new file implementing `PaymentGateway` by calling the provider's API, and one line in the composition root. `place-order.ts` and `order.ts` don't change — and their tests keep running in milliseconds without a network.

![The lab's four files and their imports. place-order.test.ts, which plays the composition root, imports the use case, the adapters and the domain. The use case imports the domain. The adapters import the domain and implement its ports. Nothing in src imports adapters](../../images/bl-hex-files.svg)

## The honest cost
<!-- bite: c0c35f74-c2e8-46f8-bc63-cf79e9b37272 -->

This is where most write-ups stop, and they shouldn't. Hexagonal architecture is **genuinely expensive** and frequently misapplied:

- **More files, more indirection.** A simple create-read-update-delete resource becomes an entity, a port, an adapter, a use case, a DTO, and two mappers. For a CRUD screen, that's a poor trade — you've paid an abstraction tax for flexibility you'll never spend.
- **Mapping fatigue.** Domain objects ≠ ORM entities ≠ DTOs means writing and maintaining mapping code between all three. Real, ongoing, boring cost.
- **You give up your ORM's conveniences.** Lazy loading, change tracking, and query builders all want to reach across the boundary you just drew.
- **Team cost.** Everyone has to understand it or they'll route around it, and a half-applied hexagonal architecture is worse than plain layering — you get the file count without the guarantee.

**Where it's worth it:** complex, long-lived domains with real business rules — payments, logistics, insurance, scheduling, anything with invariants that matter and a long life ahead of it.

**Where it isn't:** CRUD services, thin API gateways, most internal tools, and anything where the "business logic" is genuinely `INSERT` and `SELECT`. Use [[backend/04-structuring-a-backend/01-layers-1/index|plain layering]] there and don't apologise for it.

![One plain create-and-read screen. Hexagonal takes 7 files: entity, port, adapter, use case, DTO, a DTO-to-domain mapper and a domain-to-row mapper, for logic that is INSERT and SELECT. Plain layers take 3: controller, service, repository, with domain errors and no HTTP in the service, one place for the queries, enough until real rules arrive](../../images/bl-hex-cost.svg)

## One idea, four names
<!-- bite: c74aa14e-4910-4a88-9eee-6072eef30e4c -->

![A table. Hexagonal, or Ports and Adapters: Alistair Cockburn, 2005, the original, and the six sides mean nothing. Onion Architecture: Jeffrey Palermo, 2008, the same rule drawn as rings. Clean Architecture: Robert C. Martin, 2012, named rings and dependencies point only inward. DDD layered architecture: Eric Evans, 2003, words for the inside: aggregates, value objects and domain events](../../images/bl-four-names.svg)

Treat them as one idea with four vocabularies. Knowing that saves you reading four books to learn one rule: **imports point only inward**.

## A cheap middle ground
<!-- bite: debd2f2c-1ff2-4c24-8170-3022253a3a5b -->

Most teams should not go all-in. What you can adopt cheaply and get most of the value:

- **Keep HTTP out of services.** Domain errors, not status codes. (Free, huge payoff.)
- **Define the interface where it's consumed**, not where it's implemented — even without a full domain layer.
- **Push one thing behind a port: the one most likely to change.** Usually a third-party API (payments, email, storage), not the database.

## Check your understanding
<!-- bite: 1d6e8f40-3a7c-4b92-9e05-c8a1b3f7d264 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c7e20b94" -->
   In the lab, which file plays the composition root, the one place that builds real adapters and hands them to the use case?

   - [ ] `src/domain/order.ts`
   - [ ] `src/application/place-order.ts`
   - [ ] `src/adapters/in-memory.ts`
   - [x] `place-order.test.ts`

   <details><summary>Answer</summary>

   The test builds `InMemoryOrders` and `FakePayments` and passes them to `makePlaceOrder`. In a running app, `main.ts` would do the same with the PostgreSQL and Paystack adapters.

   </details>

2. <!-- q: exact id="0f9d4a57" answer="0" accept="zero|none" -->
   `FakePayments` is built with `declineAbove` set to 200,000. Ada places an order of 250,000 kobo. How many orders does `InMemoryOrders` hold afterwards?

   <details><summary>Answer</summary>

   0. The charge is above 200,000, so `FakePayments` declines, `placeOrder` throws `PaymentDeclinedError` before `save`, and nothing is stored.

   </details>

3. <!-- q: mcq id="5a81e3c6" -->
   Mama Put moves from Paystack to Flutterwave. In a hexagonal app, what changes?

   - [ ] `order.ts` and `place-order.ts`
   - [x] one new adapter implementing `PaymentGateway`, and one line in the composition root
   - [ ] every test
   - [ ] the `PaymentGateway` port and every use case that uses it

   <details><summary>Answer</summary>

   The port stays: the domain still needs "charge this customer this much". Only a new adapter is written, and the composition root hands it in instead of the Paystack one. The domain's tests don't change.

   </details>

4. <!-- q: mcq id="e2b65f08" -->
   Which service most deserves full hexagonal architecture?

   - [ ] an admin screen that lists and edits menu items
   - [ ] a thin gateway that forwards requests to other services
   - [x] the delivery scheduler, with rules about riders, zones, time windows and refunds
   - [ ] an internal tool that exports orders to a spreadsheet

   <details><summary>Answer</summary>

   It pays where the rules are the hard part and will live a long time. The other three are mostly `INSERT` and `SELECT`; plain layers suit them.

   </details>

5. <!-- q: open id="9c3f7d21" -->
   In a by-the-book create-and-read service, the business logic is `INSERT` and `SELECT`. Which piece of the cheap middle ground would you adopt first, and why?

   <details><summary>Answer</summary>

   "Keep HTTP out of services": throw domain errors, not status codes. It costs nothing and gives most of the testability, and every entry point can use the service. After that, put the one third-party API most likely to change, such as payments, behind a port.

   </details>

## Your turn
<!-- bite: eb3b35db-e0cd-47a1-a139-7f789d6b0710 -->

On your own, without the lab: add a driving adapter and a second driven adapter to the checkout.

1. Write `http.ts`, a function taking `{ customerId, totalKobo }` and returning `{ status, body }`: `201` on success, `402` on `PaymentDeclinedError`, `400` on `InvalidTotalError`.
2. Write a `RecordingPayments` adapter that never declines and records every charge, and test that a 250,000-kobo order charges exactly once.
3. Add a check that fails if anything in `src/domain` imports from `src/adapters` or `src/application`.

<details><summary>What you should see</summary>

`http.ts` imports the use case and the two error classes, and nothing in `src/` imports it. `RecordingPayments` has a `charges: number[]` field, and after one order it's `[250000]`. The check is the `grep` above, widened to `src/application`; deliberately adding `import "../adapters/in-memory.ts"` to `order.ts` makes it print the offending line.

</details>

**Done when** `place-order.ts` and `order.ts` are unchanged, all tests pass, and the planted import makes your check fail.

## Before moving on
<!-- bite: 773422e9-a804-4bef-a74a-ed17886a868f -->

You can build a use case against ports, test it with in-memory adapters, check the dependency rule, and argue whether a codebase should pay for it.

**Layering organises code; hexagonal architecture turns a dependency round.** The rules declare what they need, and everything else fits them. That's worth a lot when the rules are the hard part. When the rules are `INSERT INTO orders`, it's scaffolding around an empty room.

The section's last question is the biggest: when should one feature become a separate service? [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services 1]].

## Related
<!-- bite: 2a0259db-75c2-49d9-84e2-33b8933700e7 -->

- [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/in-other-languages|Hexagonal architecture in other languages]]: ports per language, and making the build enforce the rule.
- [[architecture/03-architectural-patterns/index|Architectural patterns]]: the same idea at the scale of a whole system.

## About this lesson
<!-- bite: 8720e49c-b48b-42f6-ba66-5601811b9e7b -->

- **Level:** intermediate to advanced. Backend section 04, part 2 of 2 on hexagonal and clean architecture.
- **Checked:** the lab was run with Node 26: a paid order is saved with status paid; a declined payment saves nothing; a total of 99.5 is refused before any charge. The `grep` for the dependency rule printed `no violations`.
- **History:** split on 2026-12-01 from the August 2026 lesson "Hexagonal & Clean Architecture": its worked example (kept word for word so the run lab still matches), its costs, its four names, its middle ground and its practice task.
