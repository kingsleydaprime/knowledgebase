---
id: 50eafdeb-2c21-4ca9-b88d-c85dfea0d5b8
---

# Service Boundaries 2: What Every Call Costs

**Every call between services costs a network round trip and adds a way to fail, so a good boundary is one that a request crosses rarely: screens that need many calls in a row are a sign the lines are in the wrong place, or shouldn't be there at all.**

## What a chatty boundary is
<!-- bite: 41981f1f-6ba3-4edf-b65a-7a355ddf29c4 -->

Inside one program, calling a function costs nanoseconds and never fails because the other function is down. Across services, the same call costs milliseconds and fails whenever the other service is slow, deploying or broken.

A boundary is **chatty** when ordinary requests cross it many times: one call per dish, one per item, one per customer. Mama Put's "my order" page needs the order, the names of its four dishes, its payment status and the customer's name, from four services. Built the obvious way, that's seven calls, one after another.

This lesson measures that page three ways: chatty, coarse and parallel, and coarse with a fallback for a service that's down. Then it asks the question the measurements raise: should these be separate services?

## Before you start
<!-- bite: 57af3874-a7ef-4288-b18a-253687a8340d -->

You should have finished [[backend/12-microservices/01-service-boundaries-1/index|Service Boundaries 1]].

After this lesson you will be able to:

1. Count the calls and the depth of calls a request makes, and turn them into time.
2. Cut both, by asking for many things in one call and making independent calls at once.
3. Let a page degrade when a service it only decorates with is down.
4. Work out how a request's availability falls with each service it needs, and use that to judge a boundary.

## Where we stopped
<!-- bite: 411627ca-f192-4e7b-840b-ffaddecc2dcb -->

`split.ts` asked the menu service once per dish. Today we add `fakes.ts`, four stand-in services (orders, menu, payments, customers) that each take 15 ms a call, and `page.ts`, which builds the "my order" page three ways.

## Think of it like this
<!-- bite: c9ae98c1-b201-4ce9-bb8d-cec72857f875 -->

A customer asks "what's in my order, and has it been paid for?" The counter boy runs to the order desk for the slip, then to the menu stall four times, once for each dish's name, then to the cashier, then to the customer desk. Seven trips, one after another.

The clever boy runs to the order desk, then sends three friends at once: one to the menu stall with the whole list, one to the cashier, one to the customer desk. Two trips' worth of time.

If the cashier has gone out, the clever boy doesn't refuse to answer. He says "here's your order; payment: not sure yet".

**Where the picture stops working.** The boys could have been saved the running if the order slip had carried the dish names in the first place. In software too, the best call is the one you never needed.

## Terms used in this lesson
<!-- bite: 0f24767a-5b79-46f8-a933-db5fbe2203d3 -->

1. **Round trip**: This is the time for a request to reach another service and its answer to come back.
2. **Chatty**: A boundary is chatty when common requests cross it many times.
3. **Call depth**: This is how many calls happen one after another in a request. It sets the request's time more than the number of calls does.
4. **Batch endpoint**: This is an endpoint that answers for many things at once, such as `GET /dishes?ids=1,2,3,4`.
5. **Graceful degradation**: This is a request still answering, with less, when a service it doesn't strictly need is down.
6. **Availability**: This is the share of time a service answers correctly, such as 99.9%.

## Step 1: four services
<!-- bite: 20168465-e65d-4e5d-9726-69e8890786c1 -->

Create `fakes.ts`:

```ts
import { createServer } from "node:http";
import type { AddressInfo } from "node:net";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A stand-in service: answers each request after `ms` (one network round trip plus its own work), counts its
// calls, and can be marked down. `routes` maps a path prefix to a function that builds the answer.
export async function fakeService(ms: number, routes: Record<string, (path: string, query: URLSearchParams) => unknown>) {
  const state = { down: false, calls: 0 };
  const server = createServer(async (req, res) => {
    state.calls++;
    await sleep(ms);
    const u = new URL(req.url!, "http://svc");
    const route = Object.keys(routes).find((p) => u.pathname.startsWith(p));
    if (state.down || !route) { res.statusCode = state.down ? 503 : 404; res.end("{}"); return; }
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify(routes[route](u.pathname, u.searchParams)));
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  return { url: `http://127.0.0.1:${(server.address() as AddressInfo).port}`, state, close: () => server.close() };
}

// Mama Put split four ways. Order 512 has 4 dishes.
const DISHES: Record<number, string> = { 1: "jollof", 2: "egusi", 3: "suya", 4: "moi moi" };
export async function mamaPut(ms: number) {
  return {
    orders: await fakeService(ms, { "/orders/": () => ({ id: 512, customer: 7, dishes: [1, 2, 3, 4] }) }),
    menu: await fakeService(ms, {
      "/dishes/": (p) => ({ id: Number(p.split("/").pop()), name: DISHES[Number(p.split("/").pop())] }),
      "/dishes": (_, q) => q.get("ids")!.split(",").map((id) => ({ id: Number(id), name: DISHES[Number(id)] })),
    }),
    payments: await fakeService(ms, { "/payments/": () => ({ order: 512, status: "paid" }) }),
    customers: await fakeService(ms, { "/customers/": () => ({ id: 7, name: "Ada" }) }),
  };
}
```

The menu service has two endpoints: one dish at a time, and a batch.

**Done when** `fakes.ts` exists.

## Step 2: one page, three ways
<!-- bite: f6e05ad1-d939-4fee-970a-61fbed308d53 -->

Create `page.ts`:

```ts
// The "my order" page: the order, its dishes' names, its payment status and the customer's name, which now live
// in four services. Three ways to build it.
type Urls = { orders: string; menu: string; payments: string; customers: string };

async function get(url: string) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url} answered ${r.status}`);
  return r.json();
}

// Chatty: one call per thing, each waiting for the last. 1 + 4 + 1 + 1 = 7 calls in a row.
export async function pageChatty(u: Urls, id: number) {
  const order = await get(`${u.orders}/orders/${id}`);
  const dishes = [];
  for (const d of order.dishes) dishes.push(await get(`${u.menu}/dishes/${d}`));
  const payment = await get(`${u.payments}/payments/${id}`);
  const customer = await get(`${u.customers}/customers/${order.customer}`);
  return { order: id, customer: customer.name, dishes: dishes.map((d) => d.name), payment: payment.status };
}

// Coarse and parallel: the dishes in one call, and everything that only needs the order fetched at the same
// time. 4 calls, but only 2 one after the other.
export async function pageParallel(u: Urls, id: number) {
  const order = await get(`${u.orders}/orders/${id}`);
  const [dishes, payment, customer] = await Promise.all([
    get(`${u.menu}/dishes?ids=${order.dishes.join(",")}`),
    get(`${u.payments}/payments/${id}`),
    get(`${u.customers}/customers/${order.customer}`),
  ]);
  return { order: id, customer: customer.name, dishes: dishes.map((d: any) => d.name), payment: payment.status };
}

// The same, but a page that still works when a service it only decorates with is down: the payment status
// shows as unknown instead of the whole page failing. The order itself is still required.
export async function pageDegrading(u: Urls, id: number) {
  const order = await get(`${u.orders}/orders/${id}`);
  const optional = (p: Promise<any>) => p.catch(() => null);
  const [dishes, payment, customer] = await Promise.all([
    optional(get(`${u.menu}/dishes?ids=${order.dishes.join(",")}`)),
    optional(get(`${u.payments}/payments/${id}`)),
    optional(get(`${u.customers}/customers/${order.customer}`)),
  ]);
  return {
    order: id,
    customer: customer?.name ?? null,
    dishes: dishes?.map((d: any) => d.name) ?? order.dishes.map((d: number) => `dish ${d}`),
    payment: payment?.status ?? "unknown",
  };
}
```

**Done when** `page.ts` exists.

## Step 3: chatty against coarse and parallel
<!-- bite: 2219a92f-7ac5-413f-9c45-a5aa27f708e7 -->

Build the page both ways, counting calls and timing each. Before you run it, work out the times from 15 ms a call.

<details><summary>What you should see</summary>

Chatty: 7 calls, about 110 ms: 7 in a row at 15 ms. Coarse and parallel: 4 calls, about 32 ms: the order first, then the other three at the same time, so only 2 deep. Both pages are identical. The time follows the depth, not the count: four calls side by side cost one call's time.

</details>

![The "my order" page: chatty makes 7 calls in a row, about 110 ms; coarse and parallel makes 4 calls only 2 deep, about 32 ms](../../images/bm-call-depth.svg)

**Done when** the parallel page was more than 3 times faster.

## Step 4: a service is down
<!-- bite: c2e95121-72a1-4ea1-bbfb-1413d8fbdaeb -->

Mark payments as down and build the page with `pageParallel`, then with `pageDegrading`. Then mark orders as down.

<details><summary>What you should see</summary>

`pageParallel` fails: one missing decoration and the customer sees an error page. `pageDegrading` shows the order with "payment: unknown". With orders down, nothing can show the page; the order is the page. Deciding which parts are required and which are decoration is a product decision worth making per screen.

</details>

**Done when** the degrading page showed "unknown".

## Step 5: availability multiplies
<!-- bite: b924c3ad-e830-4193-a116-9d3abf281c4e -->

If each of the four services answers 99.9% of the time, and the page needs all four, the page works only when all four do: $0.999^4 \approx 0.996$, about 99.6%. That's about 3 hours a month of failures instead of about 43.

![A page that needs every service it calls: one at 99.9% gives about 43 minutes of failure a month; four give about 3 hours; ten about 7 hours](../../images/bm-availability.svg)

Degrading helps: if only orders is required, the page is as available as orders. So does copying, from [[backend/12-microservices/01-service-boundaries-1/index|lesson 01]]: dish names stored on the order item need no call at all.

**Done when** you can work out the availability of a page from its services'.

## Step 6: when not to split
<!-- bite: 9b13193f-3638-4b3c-88c5-03d09f7c0f91 -->

These measurements are the case against splitting too early. A boundary is worth its cost when the two sides change for different reasons, at different speeds, by different teams, or need to scale or fail separately: payments, with its own rules and auditors, is a good candidate. A boundary that every request crosses several times, in both directions, usually means one service has been cut in half.

For most teams the better first step is a **modular monolith**: one deployable program with the same lines drawn inside it, as in [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services]]. Modules call each other as functions, share one database with separate tables per module, and can be moved out later, one at a time, once a reason appears.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py service-boundaries-2/typescript` runs the checks and checks this page still shows the same code. It needs no services.

**Done when** you can give one reason for and one against splitting payments out of Mama Put.

## Step 7: your turn
<!-- bite: 43e4edfa-ca76-4f70-91c5-e41856f589ed -->

On your own, without the lab: Mama Put's kitchen screen calls the orders service, then for each of 20 open orders calls the menu service for each of its dishes (about 3 each), and the customers service for the name. Count the calls and the depth as written, then redesign it to be at most 2 deep, and say what you'd copy so it needs fewer calls still.

<details><summary>What you should see</summary>

As written: 1 + 20 × (3 + 1) = 81 calls, and if done one after another, 81 deep, about 1.2 seconds at 15 ms. Redesigned: one call for the open orders, then in parallel one batch call to menu with every dish id and one batch call to customers with every customer id: 3 calls, 2 deep, about 30 ms. Better still, store the dish names and the customer's name on the order when it's placed (they're facts about the order at that time), and the kitchen screen is one call to the orders service.

</details>

**Done when** your design is 2 calls deep or fewer.

## Check your understanding
<!-- bite: 61020406-4639-4524-9cb4-693e6513dcb8 -->

Try each one before you open the answer.

1. <!-- q: exact id="7c3d2ee6" answer="60" -->
   A request makes 8 calls of 20 ms each: first 1, then 4 at the same time, then 3 at the same time. How many milliseconds do the calls take?

   <details><summary>Answer</summary>

   Three steps deep, each taking one call's time: 3 × 20 = 60 ms. The number of calls, 8, doesn't set the time; the depth does.

   </details>

2. <!-- q: mcq id="5e1ae6de" -->
   A page needs 5 services, each available 99.9% of the time, and fails if any fails. About how available is the page?

   - [ ] 99.9%
   - [x] about 99.5%
   - [ ] 95%
   - [ ] 99.99%

   <details><summary>Answer</summary>

   $0.999^5 \approx 0.995$. Each required service multiplies in its chance of failing.

   </details>

3. <!-- q: mcq id="8892b868" -->
   Which change cuts the "my order" page's time the most?

   - [ ] making each service's database faster
   - [x] fetching the dishes in one batch call and the independent calls at the same time
   - [ ] adding a cache in front of the orders service only
   - [ ] using HTTP/2

   <details><summary>Answer</summary>

   The page was 7 calls deep; batching and parallel calls make it 2 deep. Faster services help each call a little; removing depth removes whole round trips.

   </details>

4. <!-- q: mcq id="48e48a2f" -->
   Two services call each other in almost every request, in both directions, and are always changed and deployed together. What does that suggest?

   - [ ] they need a faster network
   - [x] the boundary is in the wrong place: they're probably one service cut in two
   - [ ] they should share a database
   - [ ] they need an API gateway

   <details><summary>Answer</summary>

   A good boundary is crossed rarely and lets each side change on its own. Two services that change together and talk constantly pay the costs of a network and get none of the benefits.

   </details>

5. <!-- q: open id="ea119c4b" -->
   Mama Put is 3 developers with one backend. A new hire proposes splitting it into 6 microservices "so it can scale". Respond, using what this lesson measured.

   <details><summary>Answer</summary>

   Scaling, as section 11 showed, is done by running more copies of the one backend behind a load balancer; splitting isn't needed for that. Splitting would add a network round trip and a new way to fail to every request that crosses a line, make pages that need several services less available than any one service, and replace joins and foreign keys with calls, copies and events that 3 people would have to build and watch. What splitting buys is independence between teams and parts that change or fail differently, and with 3 developers, there's one team. Draw the lines inside the code instead, as a modular monolith, keep each module's tables separate, and move a module out when there's a concrete reason, such as payments needing its own audits or a part that has to scale on different hardware.

   </details>

## Before moving on
<!-- bite: b5e5b18d-2a4c-406f-b11d-924e58d921dd -->

Once services are split, a change often has to reach more than one: an order saved here must become an event that the kitchen and payments hear about. Saving the order and publishing the event are two steps, and a crash between them loses one. [[backend/12-microservices/03-the-outbox-1/index|The Outbox 1]] measures how often, and makes them one step.

## Related
<!-- bite: 4ff45aa0-eb3f-4c72-95ed-9403adaf51c1 -->

- [[backend/12-microservices/01-service-boundaries-1/index|Service Boundaries 1]]: asking against copying.
- [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services]]: the lines inside one program.
- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: putting one screen's calls together in one place.

## About this lesson
<!-- bite: 5bd88f0b-5c96-44bc-90f0-ef0862c8ed6a -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on service boundaries, backend section 12.
- **Checked (once run):** the lab runs four stand-in services in the test process at 15 ms a call and asserts: the chatty page makes 7 calls and takes at least 105 ms; the coarse and parallel page makes 4 calls, takes under 55 ms and is identical; with payments down the parallel page fails and the degrading page shows "unknown" with all four dish names; with orders down every version fails. "About 110 and 32 ms" and the availability figures are worked out, not measured. Step 7 is the learner's own and isn't in the lab.
