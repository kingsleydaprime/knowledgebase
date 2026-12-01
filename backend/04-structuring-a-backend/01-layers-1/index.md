---
id: ff543b63-afd9-40b6-813f-fd90b33468f0
---

# Layers 1: Controllers, Services and Repositories

**Layering a backend means splitting its code into three jobs: controllers that talk to the outside world, services that hold the business rules, and repositories that store and fetch the data.**

## What layering is
<!-- bite: 2b8f7e0c-6a1d-4f53-9a77-0e2c51d84a10 -->

Each of the three jobs gets its own layer, and each layer only talks to the one next to it. So you can change how orders arrive, or where they're stored, without touching the rules about what an order may be.

This lesson names the three layers and builds two of them for Mama Put: the service that decides whether an order can be placed, and the repository that keeps the pots and the orders. [[backend/04-structuring-a-backend/02-layers-2/index|Layers 2]] adds the controller, and a second way in that uses the same rules.

## Before you start
<!-- bite: 784de189-6a4d-4c1c-ab59-51007af083b3 -->

You should have finished [[backend/01-foundations/05-the-request-lifecycle-3/index|The Request Lifecycle 3]], which put a handler at stage 6 of every request. It helps to know what [[concepts/01-best-practices/06-coupling-and-cohesion/index|coupling and cohesion]] mean, but this lesson explains what it needs.

After this lesson you will be able to:

1. Say what each of the three layers knows about, and what it must not know about.
2. Write a service that throws errors named in the business's words, not HTTP's.
3. Test a business rule with plain function calls: no request, no server, no database.

## The kid version first
<!-- bite: ec467197-8ddd-427a-ac82-750f5fbe5157 -->

Think of Mama Put's own buka.

- The **waiter** takes your order. The waiter doesn't cook and doesn't go into the store room. The waiter turns "a customer at a table" into "an order for the kitchen".
- The **cook** decides what actually happens: whether there's enough jollof left for three plates, what to do when there isn't.
- The **store room** keeps the food. It doesn't know what's being cooked, or for whom.

Now Mama Put starts taking orders by phone. **Only the waiter changes.** The cook and the store room carry on as before. That's the whole case for layers: the part that talks to the outside world is the part most likely to change, so keep it apart.

**Where the analogy stops working.** A waiter and a cook are two people; they can't merge by accident. In code, nothing stops you writing the cooking inside the waiter. The layers only exist if you, or a lint rule, keep them apart.

## Why this exists
<!-- bite: 8300e814-be2f-48f1-840e-113a03ee4a15 -->

Mama Put's first order handler does everything in one function: it reads the request body, checks the pot with a SQL query, saves the order, texts the customer, and answers `409` if a dish is sold out. Forty lines, and it works.

Then two new ways in arrive. Customers can order through a WhatsApp bot, which sends a message to a queue. And every night a script imports the orders phoned in to the shop. Neither has a request or a response, so neither can call the handler. **The only way to reuse the rules is to copy them.**

![Two columns: on the left, the sold-out rule is copied into the HTTP handler, the bot and the import script; the rule changes to keep 2 plates for staff, but only one copy is changed, so two ways in still sell them. On the right, all three call service.place(), the rule changes once, and all three obey](../../images/bl-copies-drift.svg)

Three copies drift apart. Layering is the structure that stops it.

## Terms used in this lesson
<!-- bite: 534dc226-3999-43c4-82a0-9395b480abf4 -->

1. **Layer**: This is a group of code that does one kind of job and depends only on the layers inside it.
2. **Controller**: This is the layer that speaks HTTP. It turns a request into a function call, and the result back into a response. It's also called a **handler**, a **route**, or in Django a **view**.
3. **Service**: This is the layer that holds the business rules and decides which steps must succeed or fail together. It's also called the **use-case** or **application** layer.
4. **Repository**: This is the only code that knows how and where data is stored. It's also called the **data-access layer**.
5. **Domain error**: This is an error named in the business's words, such as `SoldOutError`, rather than HTTP's, such as `409 Conflict`.
6. **Entry point**: This is any way work arrives in the system: an HTTP request, a queue message, a scheduled job, a command typed in a terminal.
7. **Transaction**: This is a group of database operations that either all happen or none happen.

## The three layers
<!-- bite: 747f390a-398a-420b-9baa-bdf180a2a66a -->

Each layer has one subject it knows about, and things it must never know:

![A table: the controller, the waiter, knows HTTP: routes, status codes and request shapes, and must not know the business rules. The service, the cook, knows the rules and what succeeds or fails together, and must not know HTTP or SQL. The repository, the store room, knows the database: queries and turning rows into objects, and must not know the business rules](../../images/bl-what-each-knows.svg)

Here is the rule as a test you can apply to any code:

> **The controller is the API. The service is the product. The repository is the storage.**

If a service returns a 404, or a controller has an `if` about the pot, or a repository decides whether an order is allowed, the layering has failed.

## Every arrow points inward
<!-- bite: 5a0e3f61-2c4b-4d8e-bb1a-7f9e2d6c0b35 -->

Put the three ways in on the left of a picture and the database on the right:

![The HTTP request, the WhatsApp bot and the nightly import each reach their own thin entry layer: a controller, a queue handler, a script. All three call the one orders service, which calls the one orders repository, which talks to the database](../../images/bl-three-layers.svg)

The controller knows about the service; the service never knows about the controller. The service knows the repository can give it plates and store orders, but not whether there's PostgreSQL behind it. **Knowledge flows one way, toward the business rules.** That's what lets three entry points share one service.

## Step 1: the domain errors and the repository
<!-- bite: 3c7d9a12-58e4-4f0b-a6c1-9d2e7b4f8a63 -->

Create `api/orders.ts`. The first part names the two ways an order can fail, in the business's words, and says what the service needs from storage:

```ts
// The service and the repository for Mama Put's orders. Nothing in this file knows what HTTP is.
export type Line = { dish: string; plates: number };
export type Order = { id: number; customer: string; lines: Line[] };

// ---- domain errors: the business's words, not HTTP's ----
export class EmptyOrderError extends Error {}
export class SoldOutError extends Error {
  dish: string;
  constructor(dish: string) {
    super(`sold out: ${dish}`);
    this.dish = dish;
  }
}

// ---- repository: the only code that knows where orders and pots are kept ----
export interface OrdersRepository {
  platesLeft(dish: string): number;
  take(dish: string, plates: number): void;
  create(customer: string, lines: Line[]): Order;
}

export function inMemoryRepository(pots: Record<string, number>): OrdersRepository {
  const orders: Order[] = [];
  return {
    platesLeft: (dish) => pots[dish] ?? 0,
    take: (dish, plates) => {
      pots[dish] -= plates;
    },
    create: (customer, lines) => {
      const order = { id: orders.length + 1, customer, lines };
      orders.push(order);
      return order;
    },
  };
}

// ---- service: the business rules ----
export type OrdersService = ReturnType<typeof makeOrdersService>;

export function makeOrdersService(repo: OrdersRepository) {
  return {
    place(customer: string, lines: Line[]): Order {
      if (lines.length === 0) throw new EmptyOrderError("an order needs at least one dish");
      for (const line of lines) {
        if (repo.platesLeft(line.dish) < line.plates) throw new SoldOutError(line.dish);
      }
      for (const line of lines) repo.take(line.dish, line.plates);
      return repo.create(customer, lines);
    },
  };
}
```

`OrdersRepository` is an **interface**: a list of what storage must be able to do, with no word about how. `inMemoryRepository` is one way to do it, with a plain object for the pots. A PostgreSQL version would have the same three functions and run SQL inside them. (`dish` is declared on its own line because Node runs TypeScript by deleting the types, and that can't handle the shortcut that declares a field in the constructor's brackets.)

**Done when** `api/orders.ts` exists. The service at the bottom is Step 2.

## Step 2: the service
<!-- bite: 7e1b4c90-2f3a-4d65-8c08-6a5f1e9d2b47 -->

Look at `place` again, at the bottom of the file. It does three things, in order:

1. Refuses an empty order with `EmptyOrderError`.
2. Checks **every** line against the pot, and throws `SoldOutError` at the first dish that's short.
3. Only then takes the plates, and creates the order.

It throws domain errors, never HTTP ones. If it threw a "409 Conflict" instead, it could only ever be called from HTTP: the WhatsApp bot would have to understand status codes, and every test would need a fake request.

Why two loops, not one? Ada orders 1 jollof and 5 egusi. The pot has 3 jollof and 2 egusi.

![On the left, taking as you check: jollof is checked and 1 plate taken, then egusi is short and the order refused, but the jollof pot now says 2. On the right, checking every line first: egusi is short, the order is refused, and the pots still hold 3 jollof and 2 egusi](../../images/bl-check-then-take.svg)

With a real database, both loops would also run inside one transaction in the service, so a crash between them can't leave half an order taken. **The service owns the transaction**, because only it knows which steps belong together; the repository sees one query at a time.

**Done when** you can say why `place` checks every line before taking any.

## Step 3: test the rules with plain calls
<!-- bite: 4f8d2a6b-91c3-4e70-b5d2-0c7a3e8f1b96 -->

`api/orders.test.ts` tests the service without a server, a request or a database. Each test builds a pot, calls `place`, and looks at what happened:

1. `{ jollof: 1 }`, 2 plates of jollof: `SoldOutError`.
2. `{ jollof: 3 }`, 2 plates: order 1, and the pot says 1.
3. No lines at all: `EmptyOrderError`.
4. `{ jollof: 3, egusi: 2 }`, 1 jollof and 5 egusi: `SoldOutError`, and the pots are untouched.

<details><summary>What you should see</summary>

```text
  # order 1, jollof left: 1
  # after the refused order: jollof 3, egusi 2
ℹ tests 4
ℹ pass 4
ℹ fail 0
```

</details>

None of the four tests builds a request. That's the biggest payoff of layers, shown rather than claimed.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py layers-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all four tests pass.

## Why bother: the arguments that hold
<!-- bite: 77aad988-fffb-43fc-840b-2217c9dbcaec -->

Most defences of layering are vague: "separation of concerns". These four have teeth:

1. **Testing.** A service with no HTTP and no SQL in it is tested with plain calls and a fake repository, as Step 3 just did. Fast, and no framework.
2. **One set of rules for every way in.** The app, the bot and the nightly script all call `place()`. Nothing is copied, so nothing drifts.
3. **A change touches one layer.** The API's shape changes most often, because clients ask for things. The rules change less. Storage changes least.
4. **A shared map.** A new engineer who knows the pattern knows where to look for the sold-out rule.

## Coupling and cohesion, seen through layers
<!-- bite: 16659bec-cae8-43f8-b069-8839a8a3518b -->

**Cohesion** means everything in one place is about one thing. Each layer is cohesive: everything in the controller is about HTTP, everything in the repository is about storage.

**Coupling** means how much one part needs to know about another. The layers are loosely coupled: the service knows the repository only through the three functions it calls, so a test can hand it a fake.

The moment a service imports an HTTP type, coupling goes up. Now the service can't be used without HTTP, and the WhatsApp bot is stuck again. → [[concepts/01-best-practices/06-coupling-and-cohesion/index|Coupling and cohesion]]

## Check your understanding
<!-- bite: 882261fd-6825-44ee-8e2c-bf866ad99e17 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5d1e8a3c" -->
   Mama Put's service throws `ConflictException`, an HTTP error class, when jollof runs out. Which new way in has the most trouble using it?

   - [ ] the HTTP controller
   - [x] the WhatsApp bot's queue handler
   - [ ] the repository
   - [ ] the database

   <details><summary>Answer</summary>

   The queue handler has no request and no response; it must now understand HTTP status codes to know what went wrong. A `SoldOutError` would let it decide for itself (retry later).

   </details>

2. <!-- q: exact id="a07c4e92" answer="service" accept="the service|service layer|orders service" -->
   An order of rice and stew must either take both dishes from the pot or neither. Which layer owns that transaction?

   <details><summary>Answer</summary>

   The service. Only it knows that the two takes belong together; the repository sees one query at a time.

   </details>

3. <!-- q: mcq id="3b9f60d7" -->
   The pot holds 4 egusi and 1 moi moi. Bola orders 2 egusi and 3 moi moi from the service in Step 1. What's in the pot afterwards?

   - [ ] 2 egusi, 1 moi moi
   - [x] 4 egusi, 1 moi moi
   - [ ] 2 egusi, 0 moi moi
   - [ ] 4 egusi, 0 moi moi

   <details><summary>Answer</summary>

   `place` checks every line first. Moi moi is short (1 < 3), so it throws `SoldOutError` before taking anything. The pot is unchanged.

   </details>

4. <!-- q: gap id="e64d2b18" answers="controller;service;repository" -->
   The ___ is the API, the ___ is the product, and the ___ is the storage.

   <details><summary>Answer</summary>

   Controller; service; repository.

   </details>

5. <!-- q: open id="c2f87a41" -->
   A repository function is called `placeOrderIfInStock`. It checks the pot and refuses if a dish is short. What's wrong with that, and where should the check go?

   <details><summary>Answer</summary>

   The repository is deciding whether an order is allowed, which is a business rule. It should only fetch and store: `platesLeft`, `take`, `create`. The check belongs in the service, where every entry point shares it and a test can reach it with a fake repository.

   </details>

## Your turn
<!-- bite: 6a3c1d84-0f2e-4b97-8e51-d93a7c2b6f05 -->

On your own, without the lab: Mama Put keeps 2 plates of every dish for her staff. Add that rule so an order can never take a pot below 2. Decide which layer it goes in, and write one test that shows a pot of 5 jollof sells 3 plates but refuses 4.

<details><summary>What you should see</summary>

The rule goes in the service: change the check to `repo.platesLeft(line.dish) - 2 < line.plates`. Nothing in the repository changes; it still only says how many plates there are. With a pot of 5, `place("ada", [{ dish: "jollof", plates: 3 }])` succeeds and leaves 2; 4 plates throws `SoldOutError`. Better still, give the 2 a name, `STAFF_PLATES`, so the next reader knows why it's there.

</details>

**Done when** your test passes and neither the repository nor its interface changed.

## Before moving on
<!-- bite: 1d443cd1-e4e9-4f21-8687-2e2895612061 -->

You can say what each layer may and may not know, write a service that throws domain errors, and test the rules with plain calls.

The service throws `SoldOutError`, but the app still needs a `409`, and the bot needs to know to try again later. [[backend/04-structuring-a-backend/02-layers-2/index|Layers 2]] builds the controller that makes that translation, adds the bot's way in beside it, and looks honestly at where layers go wrong.

## Related
<!-- bite: 215e112c-a3f1-401c-b2f7-743f4675024d -->

- [[backend/04-structuring-a-backend/01-layers-1/in-other-languages|Layers in other languages]]: each framework's names for the three layers, and how each language represents a domain error.
- [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle 1]]: the nine stages; the layers live inside stage 6.
- [[concepts/02-design-patterns/index|Design Patterns]]: the repository pattern, and its relatives.

## About this lesson
<!-- bite: 77867bc6-55cf-4f6b-b348-40c27e65b4b7 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". Its code is the earlier, run lab's, moved to Mama Put's pots and split across this lesson and the next.
- **Level:** beginner to intermediate. Backend section 04, part 1 of 2 on layers.
- **Checked (once run):** the lab asserts a 2-plate order on a pot of 1 throws `SoldOutError`; a 2-plate order on a pot of 3 is order 1 and leaves 1; an empty order throws `EmptyOrderError`; and a refused order of 1 jollof and 5 egusi leaves the pots at 3 and 2. The picture script asserts the same pot arithmetic.
- **Same three jobs, other names:** Spring calls them `@RestController`, `@Service` and `@Repository`; NestJS controller, service and repository; Django views, services and managers; Rails controllers, services and models.
- **History:** split on 2026-12-01 from the August 2026 lesson "Layers — Controllers, Services, Repositories", which kept its id here; part 2 took its sections on the controller, the caveats and where layers grow.
