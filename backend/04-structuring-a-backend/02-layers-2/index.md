---
id: 958b0553-7427-4236-a639-bee9a20adea5
---

# Layers 2: The Controller, a Second Way In, and Where Layers Go Wrong

**The controller is the thin layer that turns an HTTP request into one call to the service, and the service's answer, or its error, back into an HTTP response.**

## What this lesson adds
<!-- bite: 36e2e4bb-1150-44a0-a739-a47b29bae157 -->

In [[backend/04-structuring-a-backend/01-layers-1/index|Layers 1]] the service learned to refuse an order with `SoldOutError` or `EmptyOrderError`, in the business's words. Nobody outside the service understands those words yet. This lesson adds two translators: the controller, for the app, and a handler for the WhatsApp bot's queue. Then it adds a rule once and watches both obey it.

The second half is the honest part: the three ways layers go wrong in real codebases, and what grows around them in a big one.

## Before you start
<!-- bite: 6578bbbd-c12d-420c-8519-9a9ac1e1a116 -->

You should have finished [[backend/04-structuring-a-backend/01-layers-1/index|Layers 1]], and have its `api/orders.ts`.

After this lesson you will be able to:

1. Write a controller that maps each domain error to one status code, in one place.
2. Add a second entry point that calls the same service and answers in its own way.
3. Spot the anaemic pass-through, the leaky ORM and the "swappable database" promise.

## The kid version first
<!-- bite: df2ab3ef-c1b8-44bc-8410-c74ceb35985f -->

The cook shouts "No more egusi!" into the dining room.

The waiter turns that into something a customer understands: "Sorry, egusi is finished. Would you like jollof?" The phone-taker, who handles orders by phone, hears the same shout and does something different: "I'll call you back in twenty minutes when the new pot is ready."

**One fact from the kitchen, two ways of answering it.** The cook doesn't need to know who's listening. That's the controller and the queue handler.

**Where the analogy stops working.** A waiter can improvise. A controller must answer the same error the same way every time, or the app can't rely on it: sold out is always `409`, never sometimes `400`.

## Why this exists
<!-- bite: f1933af5-94d4-4ac8-87c0-17839156fa77 -->

The app's checkout screen needs a status code: `201` means show the receipt, `409` means show "sold out". The bot needs something else: whether to take the message off the queue, try it again later, or put it aside for a human.

If the service chose the status code, the bot would be stuck reading HTTP. If each way in checked the pot itself, the rule would be copied. So the service says **what happened**, and each entry point decides **what that means** for whoever it talks to.

## Terms used in this lesson
<!-- bite: b1839338-194d-49a7-81b8-50e4494732f4 -->

1. **Status code**: This is the three-digit number at the start of an HTTP response that says how it went: `201` created, `400` bad request, `409` conflict, `422` well-formed but not acceptable, `500` the server broke.
2. **Queue**: This is a list of messages waiting to be handled, one at a time, by a worker. → [[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]]
3. **Ack**: This is short for acknowledge. The handler tells the queue the message is done, and the queue deletes it.
4. **Dead-letter**: This is putting aside a message that can never succeed, so a human can look at it, instead of retrying it for ever.
5. **Anaemic**: This describes a layer that holds data or forwards calls but has no logic of its own.
6. **ORM**: This is short for object-relational mapper, a library that turns database rows into objects, such as Prisma, TypeORM, Django's models or Hibernate.

## Step 1: the controller
<!-- bite: 86e27b88-cd89-4a6d-8e64-7dbd196b3456 -->

Create `api/http.ts`:

```ts
// The controller: HTTP in, HTTP out. It calls the service and turns domain errors into status codes.
import { EmptyOrderError, SoldOutError, TooManyPlatesError, type Line, type OrdersService } from "./orders.ts";

export type HttpRequest = { customer: string; body: { lines?: Line[] } };
export type HttpResponse = { status: number; body: unknown };

export function makeOrdersController(service: OrdersService) {
  return {
    create(req: HttpRequest): HttpResponse {
      try {
        const order = service.place(req.customer, req.body.lines ?? []);
        return { status: 201, body: { id: order.id } };
      } catch (err) {
        if (err instanceof EmptyOrderError) return { status: 400, body: { error: err.message } };
        if (err instanceof TooManyPlatesError) return { status: 422, body: { error: err.message } };
        if (err instanceof SoldOutError) return { status: 409, body: { error: err.message, dish: err.dish } };
        throw err; // anything else is a bug: let the framework turn it into a 500
      }
    },
  };
}
```

Its whole job: pull the input out of the request, call **one** service function, and shape the answer. (`TooManyPlatesError` arrives in Step 3; leave it in now.) If a controller function grows past about ten lines, a rule has leaked into it.

The last line matters. An error the controller doesn't recognise is a bug, not a customer mistake, so it's thrown on, and the framework answers `500`. Turning every unknown error into a `400` would blame the customer for your bug.

**Done when** `api/http.ts` exists.

## Step 2: a second way in
<!-- bite: 54d2b1a8-b2b1-4461-8231-f3673da7360e -->

Create `api/queue.ts`, for the bot's messages:

```ts
// A second way in: the WhatsApp bot's messages, from a queue. Same service, its own way of answering.
import { EmptyOrderError, SoldOutError, TooManyPlatesError, type Line, type OrdersService } from "./orders.ts";

export type BotMessage = { phone: string; lines: Line[] };
export type Outcome = "ack" | "retry" | "dead-letter";

export function makeBotHandler(service: OrdersService) {
  return (message: BotMessage): Outcome => {
    try {
      service.place(message.phone, message.lines);
      return "ack"; // done: remove the message from the queue
    } catch (err) {
      if (err instanceof SoldOutError) return "retry"; // a new pot may be cooked soon
      if (err instanceof EmptyOrderError || err instanceof TooManyPlatesError) return "dead-letter"; // retrying won't help
      throw err;
    }
  };
}
```

Not one line of `orders.ts` changed to make this work. Sold out means `409` to the app and "retry" to the bot, because a new pot may be ready by then; an empty order will never succeed, so the bot puts it aside.

**Done when** `api/queue.ts` exists and `api/orders.ts` is unchanged by this step.

## One result, two answers
<!-- bite: 67ac4323-00b1-451f-abf2-634f6bdd26bb -->

Here are four orders, what the service says about each, and what each entry point does with it:

![A table of four orders. An empty order: the service says EmptyOrderError, the controller answers 400, the queue handler dead-letters it. 5 jollof from a pot of 1: SoldOutError, 409, retry. 1 jollof from a pot of 1: ok, 201, ack. 11 jollof from a pot of 20: TooManyPlatesError, 422, dead-letter](../../images/bl-one-error-many-answers.svg)

The middle column is the service's, and it's the same for both. The last two columns belong to the entry points.

## Step 3: one new rule, written once
<!-- bite: 4151d1f9-f274-464f-9f4d-68851272b015 -->

Mama Put won't sell more than 10 plates of one dish in one order. Where does the rule go? It's about orders, not HTTP or storage, so the service. Add to `api/orders.ts`:

```ts
export class TooManyPlatesError extends Error {}
// …
export const MAX_PLATES = 10;
// inside place(), after the empty-order check:
for (const line of lines) {
  if (line.plates > MAX_PLATES) throw new TooManyPlatesError(`at most ${MAX_PLATES} plates of one dish`);
}
```

The test `layers.test.ts` checks it from both sides: 11 plates of jollof from a pot of 20 is `422` through the controller and "dead-letter" through the bot. The rule was written once; both ways in obey it.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py layers-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

<details><summary>What you should see</summary>

```text
  # empty 400, sold out 409, fine 201
  # dead-letter, retry, ack
ℹ tests 4
ℹ pass 4
ℹ fail 0
```

The fourth test hands the controller a service that throws a `TypeError`, and checks it's thrown on, not turned into a `400`.

</details>

**Done when** all four tests pass.

## Where layers go wrong 1: the anaemic pass-through
<!-- bite: 2fec00d4-2d58-4143-84c6-4e836d262326 -->

Layering is a default, not a law. The first way it goes wrong is a service that adds nothing:

![Two pictures. Ceremony: the controller's getOrder calls a service whose only line is return repo.findById(id), which calls the repository. Until a real rule appears: the controller calls the repository directly](../../images/bl-anaemic.svg)

Three files doing one file's work. **If a service adds nothing, it's ceremony, not architecture.** Let the controller call the repository, and add the service when a real rule appears. (Some teams keep the empty service anyway, so every feature looks the same. That's a fair choice, as long as everyone knows it's for consistency, not because it does anything.)

## Where layers go wrong 2: the swappable database
<!-- bite: d65aeacd-e252-42a4-843f-c2e31fe0b82a -->

People say a repository lets you swap PostgreSQL for MongoDB by changing one layer. **You almost never will.** The two store data so differently that the service's transactions and queries would change too.

The repository's real value is **testing**, as in Layers 1, and **one place where the queries live**. Promising a swap sets an expectation the layer can't meet. Worse, teams avoid useful PostgreSQL features (a JSON column, a full-text search) to keep an option they'll never use.

## Where layers go wrong 3: the leaky ORM
<!-- bite: 70b0621a-e9e7-4a5b-9b00-8786ef981263 -->

If the repository returns ORM objects that load related rows lazily, the service can run a query just by reading a property, without ever calling the repository:

![On the left, the repository returns lazy ORM objects: 1 query for the 20 orders, then reading order.customer runs 1 more query per order, 21 queries for one page. On the right, the repository returns plain objects joined with their customers: the service reads fields only, 1 query for one page](../../images/bl-leaky-orm.svg)

The storage boundary is just decoration now. This is exactly how the **N+1 query** problem appears: 1 query for the list, plus N, one per item. → [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]]. The fix: the repository returns plain objects, with what's needed already loaded.

## Where layers go wrong 4: no rule about direction
<!-- bite: 9b155ecd-df82-4356-9e42-9da970003241 -->

Layers name the three parts. They don't stop the service from importing a real `PostgresOrdersRepository` class instead of the `OrdersRepository` interface. Once it does, the test's fake repository can't be swapped in, and the rules are welded to the database.

Making the direction a rule, one the build checks, is what [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|hexagonal architecture]] adds.

## Where the layers grow
<!-- bite: c6bd03a5-5427-4706-8c84-626e9bb388b6 -->

A real backend adds a few more pieces around the three. Know their names, because every framework uses them:

![The request passes middleware (logging, auth, limits), becomes a request DTO, the shape that crosses the API, reaches the controller, goes through a mapper between DTO, domain and row, reaches the service, which uses the domain model, where an Order keeps its own rules, and the repository](../../images/bl-layers-grow.svg)

1. **DTOs**: the shapes that cross the API, kept apart from your own objects so an internal rename doesn't break the app. → [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs 1]]
2. **Mappers**: the code that converts between a DTO, a domain object and a database row.
3. **Domain model**: objects that keep their own rules, such as an `Order` that refuses a line with 0 plates, instead of a service changing plain data bags.
4. **Middleware**: the work before and after the controller on every request. → [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle 1]]

## Check your understanding
<!-- bite: 55eb90b5-46ab-4f99-b4a4-9cebbb17f185 -->

Try each one before you open the answer.

1. <!-- q: mcq id="91c4b7e2" -->
   The pot has 2 plates of ofada rice. A bot message orders 3. What does the queue handler from Step 2 return?

   - [ ] "ack"
   - [x] "retry"
   - [ ] "dead-letter"
   - [ ] it throws

   <details><summary>Answer</summary>

   The service throws `SoldOutError` (2 < 3), and the handler turns that into "retry": a new pot may be ready by the time the message comes round again.

   </details>

2. <!-- q: exact id="6e2a08d5" answer="422" -->
   Through the controller from Step 1, with the 10-plate rule in the service, what status code does an order for 12 plates of amala from a pot of 30 get?

   <details><summary>Answer</summary>

   `422`. The service throws `TooManyPlatesError` (12 > 10) before it even looks at the pot, and the controller maps that error to `422`.

   </details>

3. <!-- q: mcq id="d8f35a1c" -->
   A service function is only `return this.repo.findById(id)`. What's the best reading of it?

   - [ ] a bug: services must never call repositories
   - [x] an anaemic pass-through: ceremony until a real rule appears
   - [ ] a leaky ORM
   - [ ] the swappable-database pattern working as intended

   <details><summary>Answer</summary>

   It adds nothing between the controller and the repository. Call the repository directly, or keep the service for consistency knowing it does nothing yet.

   </details>

4. <!-- q: exact id="4b7d1f90" answer="51" accept="fifty-one" -->
   A page lists 50 orders. The repository returns lazy ORM objects, and the service reads each order's `customer`. How many database queries does one page cost?

   <details><summary>Answer</summary>

   51: 1 for the list of orders, then 1 per order for its customer, 50 more. That's N+1 with N = 50.

   </details>

5. <!-- q: open id="f30c6e27" -->
   A teammate makes the controller catch every error and answer `400 Bad Request`, "so the app never sees a 500". What goes wrong?

   <details><summary>Answer</summary>

   A real bug, such as a `TypeError` from a broken repository, now looks like the customer's mistake. The app tells customers to fix their order when nothing is wrong with it, the error never reaches the 500 alerts, and nobody finds the bug. Only known domain errors should become `4xx` codes; anything else should be thrown on and become a `500`.

   </details>

## Your turn
<!-- bite: 941bb901-c99d-4cd8-9c5e-c0681570eaf9 -->

On your own, without the lab: add a third way in, a nightly import script. Write `importLine(text)`, which takes a line such as `"0803,jollof,2"` (phone, dish, plates), places the order through the same service, and returns `"imported"`, `"skipped: sold out"` or `"rejected: <message>"` for the other two domain errors.

<details><summary>What you should see</summary>

Split the line on commas, turn the plates into a number, and call `service.place(phone, [{ dish, plates }])` inside a `try`. Map `SoldOutError` to `"skipped: sold out"`, and `EmptyOrderError` and `TooManyPlatesError` to `"rejected: " + err.message`; throw anything else on. A malformed line, such as `"0803,jollof"`, gives `NaN` plates: check for that before calling the service, because reading a CSV line is the script's job, not the service's.

</details>

**Done when** three test lines give the three answers and `api/orders.ts` is unchanged.

## Before moving on
<!-- bite: 0c444ca9-0055-42c3-bac2-69cfe3466793 -->

You can write a controller that maps domain errors in one place, add an entry point without touching the service, and name the three ways layers go wrong.

Layers say what the files *do*. They don't say which **folders** to put them in: one folder per layer, or one folder per feature. That argument decides how many folders one change touches, and it's [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature 1]].

## Related
<!-- bite: 211cfed6-aa88-41b3-9df0-a3a36941fd56 -->

- [[backend/04-structuring-a-backend/01-layers-1/in-other-languages|Layers in other languages]]: how Python, Go, Java, Rust, C, C++ and C# represent a domain error (exceptions, error values, `Result`, return codes), and map it to a status code.
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]]: one error table for the whole API.
- [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|Dead-Letter Queues 1]]: what happens to a dead-lettered message next.

## About this lesson
<!-- bite: 70e7e8d6-0620-4579-a8bf-338d151e4bad -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". The controller and the error mapping are the earlier, run lab's, on Mama Put's data; the queue handler and the 10-plate rule were its practice task.
- **Level:** beginner to intermediate. Backend section 04, part 2 of 2 on layers.
- **Checked (once run):** the lab asserts 400, 409 with the dish, and 201 for an empty, a sold-out and a good order; "dead-letter", "retry" and "ack" for the same three through the bot; 422 and "dead-letter" for 11 plates; and an unknown `TypeError` thrown on, not mapped. The picture script works out the same four orders with the same rules, and asserts 1 + 20 = 21 queries.
- **History:** split on 2026-12-01 from the August 2026 lesson "Layers — Controllers, Services, Repositories": its worked example's controller, its practice task, its caveats and "Where the layers grow".
