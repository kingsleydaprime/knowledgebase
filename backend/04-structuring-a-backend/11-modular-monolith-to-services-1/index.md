---
id: 3ccc37cd-2a98-4b01-ac2c-10371b182524
---

# Modular Monolith to Services 1: Find the Walls First

**A modular monolith is one backend program split into modules that each own their data and meet only through a published interface; services are separate programs, each running one of those modules, that talk over the network.**

## What this choice is
<!-- bite: 4c350278-7f23-4e98-b3e4-e91fee678388 -->

Choosing between the two, and when to move from one to the other, is easy to get wrong, and the mistake usually takes a year to show. This lesson makes the case for building the modular monolith first, sets out its rules, and says when, and how, to pull one module out into a service.

[[backend/04-structuring-a-backend/12-modular-monolith-to-services-2/index|Part 2]] is what changes the moment a call crosses the network, including a ₦5,000 payment credited twice.

## Before you start
<!-- bite: 778f38c9-cdf2-44b5-868b-46c084c0543b -->

You should have finished [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|Organising by Layer vs by Feature 1]], because a modular monolith is feature folders with the boundaries enforced, and ideally [[backend/04-structuring-a-backend/10-hexagonal-and-clean-architecture-2/index|Hexagonal and Clean Architecture 2]].

After this lesson you will be able to:

1. Say what microservices buy and what they cost.
2. Explain why "start with a monolith" is an argument about information, not caution.
3. State the four rules of a modular monolith, and which one decides whether a module can ever be pulled out.
4. Name a real reason to extract a service, and move customers over a few at a time.

## The kid version first
<!-- bite: 2822cdbc-bc49-42eb-a560-bc14a1e338ad -->

You're arranging a big house.

- **One room with everything in it**, the *big ball of mud*: quick to start, impossible to find anything later.
- **Separate buildings across town**, *microservices*: each is tidy, but every conversation is a phone call that might not connect, and moving furniture between them is a lorry job.
- **One house with walls and doors**, the *modular monolith*: the rooms are separate, but walking between them is free.

Most people who jump to separate buildings do it **before they know where the walls should go**. A wall in the wrong place is a renovation; a building in the wrong place is a demolition.

**Where the analogy stops working.** Walls in a house stay up. Walls in code get walked through the moment there's a deadline: a quick database join, a direct import. A modular monolith's walls only exist if a tool enforces them.

## Why this exists
<!-- bite: ccfcee10-467b-4bfd-b609-d21befcba97e -->

A startup splits its first app into eight services on day one. Six months later, placing an order calls four of them, one after the other. A slow inventory service makes checkout time out. A customer is charged but has no order, because two services can't share a database transaction. Half the team's week goes on keeping eight deploy pipelines green.

None of the eight needed to scale on its own. **They paid for a distributed system and got nothing they needed from it**, and the boundaries were in the wrong places anyway, because nobody knew the business yet.

## Terms used in this lesson
<!-- bite: 39ec3e35-cef8-4f61-bd27-89ce68a48357 -->

1. **Monolith**: This is an application deployed as one unit: one program (or several identical copies), one codebase, usually one database.
2. **Big ball of mud**: This is a monolith with no internal boundaries, where any code can call or query anything.
3. **Modular monolith**: This is a monolith split into modules with enforced boundaries: each owns its data and is reached only through its published interface or its events.
4. **Microservices**: This is an architecture where each module is deployed separately and talks to the others over the network.
5. **Event**: This is a message saying something has happened, such as `PaymentSucceeded`, that other modules can react to without being called directly.
6. **Strangler fig**: This is a way of moving part of a system to a new home gradually, sending traffic to the new path bit by bit while the old one still works. It's named after a vine that grows round a tree until it can stand alone.
7. **Feature flag**: This is a setting the team can change without a deploy, which switches behaviour on, off or for a percentage of customers.

## What you buy, and what you pay
<!-- bite: 0b4bd8ce-9867-430d-9665-19f6b91a867b -->

Microservices trade **complexity inside one program for complexity between programs.** That's the whole trade:

![A table. You buy independent deployment, and pay with network calls that fail, retry and time out. You buy independent scaling, and pay with no transactions across services: sagas and eventual consistency. You buy a different language per service, and pay with distributed tracing, or debugging blind. You buy team autonomy, the real reason, and pay with a pipeline, a deploy and a version per service. You buy fault isolation, if designed for, and pay with a function call becoming a contract you can't change in one commit](../../images/bl-buy-pay.svg)

**The honest version:** microservices are mainly a solution to a problem about **people**. They let teams deploy without waiting for each other. If you don't have that problem, you pay the cost for a benefit you don't need.

## Start with a monolith: it's about information
<!-- bite: d31b351e-3f09-4dec-b16f-72094d07ced9 -->

Not caution: information. **Service boundaries are the hardest thing to get right, and you know least about them on day one.**

![The same wrong boundary found a year later. Between two services it's a migration: two deployables and two databases, an API contract both sides use, backfilling data and releasing together, weeks, and worse while it happens. Inside a monolith it's a refactor: move some files, change some imports, the compiler finds every caller, an afternoon](../../images/bl-wrong-boundary.svg)

So **discover the boundaries where getting them wrong is cheap, then extract.** After a year of building Mama Put, you'll know where the seams really are, and they're usually not where you'd have guessed.

## The modular monolith
<!-- bite: 8077c517-7486-4723-804a-57c17a3c94b2 -->

One deployable, one codebase, one database, with **enforced internal boundaries**:

![Two modules in one program. orders has api, the only door, then internal with its service and repository, then its own tables. payments has the same shape. Orders' internals call payments' api. Payments publishes PaymentSucceeded to an event bus, which delivers it to orders. A JOIN from orders straight into payments' tables is forbidden](../../images/bl-modular-monolith.svg)

The four rules that make it real:

1. **Modules talk only through their published interface**: `payments/api`, never `payments/internal/…`.
2. **No shared tables.** Each module owns its tables; another reads them through the owner's API, not with a join. **This is the most important rule**: it decides whether a module can ever be pulled out, and everyone breaks it first, because a join is *right there*.
3. **Prefer events between modules.** Payments publishes `PaymentSucceeded`; orders reacts. An in-process bus now, a message broker later, with no change where it's called.
4. **Enforce it with a tool**, as in [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|part 1 of Organising]]: rules kept by discipline don't survive a deadline.

You keep transactions, one deploy and one place to debug, while you learn where the walls go.

## When to pull a module out
<!-- bite: 7918482b-0b87-4bf6-a38f-64c9895312d1 -->

Extract a service for a **named reason**, not a feeling:

1. **Scaling on its own**: one part needs very different resources, such as resizing dish photos next to plain create-and-read.
2. **Team autonomy**: a team is stuck waiting for another team's releases. The most legitimate reason, and the original one.
3. **Fault isolation**: one part must not take the rest down with it.
4. **Different technology**: it really needs Rust, or a GPU.
5. **Compliance**: the law needs a hard boundary round some data.
6. **Its own release pace**: it deploys twenty times a day while the rest deploys weekly.

**Not reasons:** the codebase feels big; microservices are modern; you want clean architecture; a conference talk.

## How to pull it out: the strangler fig
<!-- bite: 5b2c8e17-d4a6-4f90-81e3-a7c0f9d6b542 -->

Mama Put's payments team wants to release on its own. Here's the safe path, reversible at every step:

![Six steps. 1, make payments a clean module. 2, put one facade in front of it. 3, give it its own tables, with no joins in. These three are reversible, and stopping after step 3 leaves a well-kept modular monolith, a fine place to stop. 4, move it out with the same interface, now over the network. 5, switch customers over a few at a time. 6, delete the old path once it's quiet](../../images/bl-strangler-steps.svg)

Steps 1 to 3 give most of the benefit. Step 3, separating the data, is the hardest, and where most extractions stall. Doing steps 1 to 3 sometimes shows you don't need to extract at all.

Step 5 is the one you can build now.

## Step 1: a router with a setting
<!-- bite: 8e4f1a63-2c7d-4b59-9a08-d6b3e5c7f210 -->

Create `api/strangler.ts`. It decides, for each customer, whether their payment goes to the old code in the monolith or the new payments service:

```ts
// Moving Mama Put's payments out of the monolith a little at a time: the strangler fig.
// A setting says what percentage of customers go to the new payments service; the rest stay on the old path.
export type Route = "monolith" | "payments-service";

// Every customer gets a fixed bucket from 0 to 99, so the same customer always takes the same path.
export function bucket(customerId: string): number {
  let h = 0;
  for (const ch of customerId) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return h % 100;
}

export function routePayment(customerId: string, percentOnNew: number): Route {
  return bucket(customerId) < percentOnNew ? "payments-service" : "monolith";
}
```

`bucket` turns a customer id into a number from 0 to 99 that never changes for that customer. (`>>> 0` keeps the running number a whole number that fits in 32 bits.) A customer goes to the new service if their bucket is below the setting.

Why not pick at random on each payment? Then Ada's first payment goes to the new service, her refund to the old one, and neither has the whole story.

**Done when** `api/strangler.ts` exists and you can say which path Ada (bucket 14) takes at a setting of 10, and at 25.

## Step 2: roll out, and roll back
<!-- bite: 1c7a5e94-3f08-4d2b-b6e1-90f8a2d4c357 -->

`api/strangler.test.ts` sends 1,000 customers, `c0` to `c999`, through the router at each setting:

![Bars for the customers sent to the new payments service at each setting: 0 of 1,000 at 0%, 99 at 10%, 258 at 25%, 508 at 50%, and 1,000 at 100%. Each customer has a fixed bucket from 0 to 99, so raising the setting only ever adds customers](../../images/bl-strangler-rollout.svg)

It also checks that a customer always takes the same path, that raising the setting from 10 to 25 never moves anyone back to the monolith, and that rolling back is just setting it to 0.

<details><summary>What you should see</summary>

```text
  # 10%: 99, 25%: 258, 50%: 508 of 1,000
  # buckets: ada 14, bola 34, chidi 53
ℹ tests 4
ℹ pass 4
ℹ fail 0
```

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py modular-monolith-to-services-1/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all four tests pass.

## Check your understanding
<!-- bite: acb36056-b761-497c-be55-225e544b200e -->

Try each one before you open the answer.

1. <!-- q: mcq id="47c2a9e1" -->
   What's the main thing microservices are a solution to?

   - [ ] code that runs too slowly
   - [x] teams that can't deploy without waiting for each other
   - [ ] a codebase that has too many files
   - [ ] databases that are too big

   <details><summary>Answer</summary>

   They let teams deploy independently. Scaling and fault isolation are real benefits too, but only when designed for; a big codebase isn't a reason at all.

   </details>

2. <!-- q: mcq id="b8e5f031" -->
   Which modular-monolith rule decides whether payments can ever be pulled out into its own service?

   - [ ] modules use events
   - [ ] modules are in separate folders
   - [x] no shared tables: other modules reach payments' data only through its API
   - [ ] the monolith has one deploy pipeline

   <details><summary>Answer</summary>

   If orders joins straight into payments' tables, the two modules' storage is tied together, and they can't live in separate databases until every join is unpicked. That's why step 3 of the strangler fig is the one where extractions stall.

   </details>

3. <!-- q: exact id="0d93e6a4" answer="new" accept="payments-service|the new service|payments service" -->
   With the router from Step 1, Chidi's bucket is 53. At a setting of 60%, does his payment go to "monolith" or the "new" payments service?

   <details><summary>Answer</summary>

   The new service: 53 is below 60. At 50% he'd still be on the monolith.

   </details>

4. <!-- q: exact id="e7a1c5b8" answer="159" -->
   With 1,000 customers, the router sends 99 to the new service at 10% and 258 at 25%. How many customers move to the new service when the setting goes from 10% to 25%?

   <details><summary>Answer</summary>

   159: 258 − 99. Nobody moves the other way, because every customer on the new service at 10% has a bucket below 10, which is also below 25.

   </details>

5. <!-- q: open id="5f28d0c3" -->
   A teammate says Mama Put's code is getting big, so it's time to split it into services. Answer them, using what this lesson says about reasons and about information.

   <details><summary>Answer</summary>

   A big codebase isn't a reason to extract; a named need is: a team blocked on releases, a part that must scale or fail on its own, a technology or compliance need. Without one, splitting pays network failures, lost transactions and N pipelines for nothing. And the boundaries are cheapest to get right inside a monolith: make the modules clean and stop sharing tables first, which may show that no split is needed.

   </details>

## Your turn
<!-- bite: 2f6d0a85-b9c3-4e71-8a52-c4e7f1d03b96 -->

On your own, without the lab: the new payments service has a bad afternoon, and the team wants the router to fall back automatically. Write `routeWithFallback(customerId, percentOnNew, newServiceHealthy)` that sends everyone to the monolith while `newServiceHealthy` is `false`, and otherwise behaves like `routePayment`. Test it with Bola (bucket 34) at 50%.

<details><summary>What you should see</summary>

`return newServiceHealthy ? routePayment(customerId, percentOnNew) : "monolith"`. Bola at 50% goes to the new service when it's healthy, and to the monolith when it isn't. The setting itself doesn't change, so when the service recovers, the same customers go back to it: nobody's path is reshuffled.

</details>

**Done when** both cases pass, and the four old tests still do.

## Before moving on
<!-- bite: c78a7fe9-e150-4764-bd59-fceca842544b -->

You can argue for a monolith first, with reasons; state the four rules of a modular monolith; name real reasons to extract; and move customers to a new service a few at a time, with a way back.

Step 4 of the strangler fig put a network between two modules. [[backend/04-structuring-a-backend/12-modular-monolith-to-services-2/index|Part 2]] shows what that changes, starting with a broker that delivers every event twice.

## Related
<!-- bite: 33425a21-8fc7-46d6-a97c-dd5c4aa1417d -->

- [[architecture/03-architectural-patterns/01-monolith-microservices-serverless/index|Monolith, microservices and serverless]]: the system-design view.
- [[backend/12-microservices/01-service-boundaries-1/index|Service Boundaries 1]]: where to draw the lines, in depth.
- [[architecture/interview/01-system-design-round|System design interview]]: "when would you *not* use microservices?"

## About this lesson
<!-- bite: 87fbf224-6b24-4ef6-8f9c-4e47d69e92ad -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". It's new; the old note's verified event-bus lab is part 2's. The counts (99, 258, 508 of 1,000) and the three buckets were worked out with the same hash in the picture script, which asserts them.
- **Level:** intermediate to advanced. Backend section 04, part 1 of 2 on the modular monolith and services.
- **Checked (once run):** the lab asserts 0 and 1,000 customers on the new service at 0% and 100%; 99, 258 and 508 at 10%, 25% and 50%; the same path every time for one customer; nobody moved back when the setting rises; and Bola back on the monolith at 0%.
- **History:** split on 2026-12-01 from the August 2026 lesson "Modular Monolith → Services", which kept its id here; its sections 1 to 5 became this part, with a new strangler-fig lab, and its network section and worked example became part 2.
