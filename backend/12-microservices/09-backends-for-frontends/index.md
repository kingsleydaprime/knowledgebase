---
id: 9b6b1d63-948d-4add-aea7-6a32b8a00c17
---

# Backends for Frontends: One Backend per Client

**A backend for frontend (BFF) is a small server made for one kind of client, such as the phone app or the website; it builds each of that client's screens in one call by asking the services, and sends only what that screen shows.**

## What a backend for frontend is
<!-- bite: 4947e2b8-1550-4bdc-bd06-be01aa12791c -->

The gateway from the last lesson answers "my order" in one call. But the phone app and the website don't show the same "my order". Whose screen should that one call be shaped for?

The phone app shows each dish's name and photo; the website shows the customer, each dish's description and price, and the discount. One endpoint for both sends everything either might want, so the phone downloads descriptions it never shows, and every change to the app's screen waits on whoever owns the gateway.

A **backend for frontend** fixes both. Each client gets its own small server behind the gateway: `app-bff` for the phone, `web-bff` for the website, each built by the team that builds that client. The gateway still checks the login, limits rates and routes `/app/…` to one and `/web/…` to the other. Each BFF calls only the services its screens need and shapes the answer for its screen. What it never does is decide anything: totals, discounts and rules stay in the services that own them.

## Before you start
<!-- bite: 341f5d58-fc09-439b-8020-7dd1bc02a2d1 -->

You should have finished [[backend/12-microservices/08-api-gateways/index|API Gateways]]: this lesson sits behind the gateway it built and uses the same aggregation idea.

After this lesson you will be able to:

1. Say what a BFF is for, and how it differs from the gateway in front of it.
2. Build one BFF per client, each calling only what its screens need.
3. Keep rules such as totals and discounts in the services, not in a BFF.
4. Say when one gateway is enough and when a BFF per client pays.

## Where we stopped
<!-- bite: 0e48d2c5-a62d-4748-9a9c-48b2d3217f82 -->

`gateway.ts` checked logins, limited rates, routed by path and aggregated `/app/my-order/:id` for the phone. Today `app-screens.ts` and `web-screens.ts` hold one "my order" screen per client, `bff.ts` serves them, and `fakes.ts` gives the stand-in services a menu with descriptions, prices and photos, and an order with ₦500 off.

![app-bff makes 3 calls and sends 229 bytes; web-bff makes 4 calls and sends 463 bytes; both sit behind the shared gateway, and the services own the data and the rules](../../images/bm-bff.svg)

## Think of it like this
<!-- bite: 199a427f-f8ad-4327-bfd6-09a068a54ab6 -->

Mama Put's kitchen cooks one pot of jollof. The delivery rider's pack and the dine-in plate come out of that same pot, but they're served differently: the pack is sealed, light and has no garnish to spill; the plate has the plantain arranged nicely and a side of salad. A different person dishes each one, and each knows exactly how their customer wants it.

The pot is the services. The person dishing for delivery is `app-bff`; the person dishing for dine-in is `web-bff`. Neither one cooks, and neither changes the price.

**Where the picture stops working.** In a kitchen, one more person dishing costs a salary. In software, each BFF is another server to build, deploy, watch and keep up to date, so you only add one when a client really needs it.

## Terms used in this lesson
<!-- bite: 79ced98c-455a-4e49-9f83-c36c4c34075b -->

1. **Backend for frontend (BFF)**: This is a server made for one kind of client, owned by that client's team, that builds its screens from the services.
2. **Screen endpoint**: This is an endpoint shaped like one screen, such as `/my-order/512`, instead of like one piece of data.
3. **One-size endpoint**: This is one endpoint that every client shares, so it carries every field any of them might want.
4. **Payload**: This is the body of a response: here, the JSON the client downloads.
5. **Shaping**: This is choosing and renaming fields for a screen. A BFF shapes; it doesn't decide.

## Step 1: the phone app's screen
<!-- bite: 7535e5b8-c0ed-4b1b-9751-b4b27a7c7495 -->

Create `app-screens.ts`:

```ts
export type Urls = { orders: string; menu: string; payments: string; customers: string };
export type Call = (url: string) => Promise<any>;
export type Screen = (call: Call, u: Urls, id: string) => Promise<unknown>;

// The phone app's "my order" screen: dish names and photos. No descriptions, no customer details.
export const appMyOrder: Screen = async (call, u, id) => {
  const order = await call(`${u.orders}/orders/${id}`);
  const [dishes, payment] = await Promise.all([
    call(`${u.menu}/dishes?ids=${order.dishes.join(",")}`),
    call(`${u.payments}/payments/${id}`),
  ]);
  return {
    order: order.id, status: payment.status, total: order.total,
    dishes: dishes.map((d: any) => ({ name: d.name, photo: d.photo })),
  };
};
```

A **screen** is a function that gets one way to call services (`call`), their addresses, and the id. The app's screen doesn't show the customer's name, so it never asks the customers service: 3 calls, not 4.

**Done when** `app-screens.ts` exists.

## Step 2: the website's screen
<!-- bite: 2e26ecb2-ba37-4d71-a106-ae4cd302aa7a -->

Create `web-screens.ts`:

```ts
import type { Screen } from "./app-screens.ts";

// The website's "my order" page: who it's for, each dish's description and price, and the discount.
export const webMyOrder: Screen = async (call, u, id) => {
  const order = await call(`${u.orders}/orders/${id}`);
  const [dishes, payment, customer] = await Promise.all([
    call(`${u.menu}/dishes?ids=${order.dishes.join(",")}`),
    call(`${u.payments}/payments/${id}`),
    call(`${u.customers}/customers/${order.customer}`),
  ]);
  return {
    order: order.id, customer: customer.name, status: payment.status, total: order.total, discount: order.discount,
    dishes: dishes.map((d: any) => ({ name: d.name, description: d.description, price: d.price })),
  };
};
```

Same pattern, different screen: the website shows the customer's name, so it makes the fourth call, and it keeps descriptions and prices but no photos.

**Done when** `web-screens.ts` exists.

## Step 3: one server per client
<!-- bite: 539177be-e8d6-4100-84a9-26e0180630df -->

Create `bff.ts`:

```ts
import { createServer } from "node:http";
import type { Call, Screen, Urls } from "./app-screens.ts";

// One BFF server per client, serving that client's screens. The gateway in front has already checked the
// login and set x-customer-id; the BFF passes it on to every service, so each service still decides what this
// customer may see. Totals, discounts and every other rule come from the services: a BFF only shapes.
export function bff(screens: Record<string, Screen>, u: Urls) {
  return createServer(async (req, res) => {
    const [, name, id] = req.url!.match(/^\/([a-z-]+)\/(\d+)$/) ?? [];
    const screen = screens[name];
    if (!screen) { res.statusCode = 404; return res.end("{}"); }
    const call: Call = async (url) => {
      const r = await fetch(url, { headers: { "x-customer-id": String(req.headers["x-customer-id"]) } });
      if (!r.ok) throw new Error(`${url} answered ${r.status}`);
      return r.json();
    };
    try {
      const body = JSON.stringify(await screen(call, u, id));
      res.setHeader("content-type", "application/json");
      res.end(body);
    } catch {
      res.statusCode = 502;
      res.end(JSON.stringify({ error: "a service failed" }));
    }
  });
}
```

`bff({ "my-order": appMyOrder }, urls)` is the app's BFF, and `bff({ "my-order": webMyOrder }, urls)` is the website's. A URL like `/my-order/512` picks the screen by name.

**Done when** `bff.ts` exists.

## Step 4: what each client gets
<!-- bite: ef8fd4f1-e5e4-4b0e-8156-f72008806a60 -->

Ask each BFF for `/my-order/512`, and a third server that answers with one-size "my order" for everyone. Count the service calls and the bytes in each answer.

<details><summary>What you should see</summary>

`app-bff`: 3 calls, 229 bytes. `web-bff`: 4 calls, 463 bytes. One size for everyone: 4 calls, 569 bytes. The phone gets less than half of the one-size answer, and the customers service is never called for it. With four dishes the bytes are small; with a 40-dish order, or a menu screen with 200 dishes, the difference is what a customer on a slow network feels.

</details>

!["My order" for order 512: one endpoint for every client sends 569 bytes, web-bff 463 bytes, app-bff 229 bytes](../../images/bm-bff-bytes.svg)

**Done when** you've compared the three.

## Step 5: rules stay in the services
<!-- bite: 69b8c24d-8073-4b68-949f-327cdf270203 -->

Order 512's dishes add up to ₦5,600, but the orders service took ₦500 off. Compare the total each BFF shows with what you get by adding up the menu prices yourself, as a BFF might be tempted to.

<details><summary>What you should see</summary>

Both BFFs show ₦5,100, the total the orders service worked out. Adding up the menu prices gives ₦5,600: wrong, because the discount lives in orders. A BFF that works out totals itself will disagree with the other BFF the day a rule changes, and the phone and the website will show the same customer two different prices.

</details>

![The total for order 512: ₦5,100 from the orders service with ₦500 off applied, against ₦5,600 from adding up menu prices in a BFF](../../images/bm-bff-total.svg)

**Done when** both screens showed ₦5,100.

## Step 6: passing the customer on, and failing cleanly
<!-- bite: 9f74b5ff-c005-40c4-8c84-d1b078acd65a -->

Ask `web-bff` for order 512 as customer 7 and look at which customer each service was told. Then ask `app-bff` for `/receipt/512`, a screen it doesn't have, and for `/my-order/512` with the payments service stopped.

<details><summary>What you should see</summary>

All four services saw customer `7`: the BFF passes on the identity the gateway set, so each service still checks what this customer may see. A BFF must sit on the private network behind the gateway for this to be safe, like the services. `/receipt/512` is a `404`, and with payments down the screen is a `502` with a short error instead of a crash.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py backends-for-frontends/typescript` runs the checks and checks this page still shows the same code. It needs no services.

**Done when** each service saw customer 7, and both failures gave a clear status.

## Step 7: when one gateway is enough
<!-- bite: 01eb8438-0013-40e6-a026-dc70b591e7ad -->

BFFs cost something: another server per client to build, deploy and watch, and some fan-out code repeated in each. So don't start with them. One gateway with a few aggregated endpoints is enough while:

1. one team builds all the clients;
2. the clients show nearly the same screens;
3. the payloads are small enough that the extra fields don't matter.

Add a BFF per client when separate teams build them and keep waiting on each other, or when one client, usually the phone, needs very different, much smaller answers. Mama Put Web, built with Next.js, gets its BFF almost for free: its server code, in [[frontend/frameworks/next/07-where-the-page-gets-built/045-server-actions-and-route-handlers|Server Actions and Route Handlers]], already runs next to the page and calls the API for it.

**Done when** you can give one reason to add a BFF and one reason not to.

## Step 8: your turn
<!-- bite: 12afd093-c11b-49e7-b903-cb6812c3b799 -->

On your own, without the lab: Mama Put's kitchen gets a screen on the Till, the shop's desktop app, showing each paid order's dishes in big letters, with how long ago it was paid. Write the screen function for a `till-bff`: which services does it call, which fields does it send, and what must it not work out itself?

<details><summary>What you should see</summary>

It calls orders (the dishes and when the order was placed), menu (the dish names) and payments (the status and when it was paid): 3 calls, not customers, since the kitchen doesn't need the name. It sends the order id, the dish names and the paid time, and nothing about prices or descriptions. It must not decide which orders count as paid or late: if the kitchen wants "late" marked, the rule for late belongs in the orders or payments service, and the BFF only passes it on.

</details>

**Done when** you've written the function and listed the services it calls.

## Check your understanding
<!-- bite: 3cd0cfaf-7a89-47ae-a074-90fea2109d25 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e4a17c92" -->
   What does a BFF do that the gateway in front of it doesn't?

   - [ ] checks the login token
   - [ ] limits how fast each customer may call
   - [x] builds one client's screens from the services, sending only what those screens show
   - [ ] stores the orders

   <details><summary>Answer</summary>

   The gateway does what every request needs: login, rate limits, routing. A BFF shapes answers for one kind of client.

   </details>

2. <!-- q: exact id="3b8d6f15" answer="140" -->
   A one-size "my order" endpoint sends 200 bytes for each dish, and the phone app only shows 60 of them. How many bytes does an app BFF save on each dish?

   <details><summary>Answer</summary>

   200 − 60 = **140 bytes** per dish. Across a 200-dish menu screen that's 28,000 bytes the phone no longer downloads.

   </details>

3. <!-- q: mcq id="7c2e5a08" -->
   The website's BFF adds up dish prices to show the total, and the orders service applies a ₦300 discount. What happens?

   - [ ] Nothing: the BFF has the same prices
   - [x] The website shows ₦300 more than the order really costs, and disagrees with the app
   - [ ] The orders service corrects the BFF
   - [ ] The gateway rejects the request

   <details><summary>Answer</summary>

   The discount is a rule the orders service owns. A BFF that works out totals itself misses it, so the website shows the wrong price. A BFF shows `order.total` as the service gave it.

   </details>

4. <!-- q: mcq id="91d4b6e3" -->
   A small team of three builds both the Mama Put website and the phone app, and both show almost the same screens. Should they add a BFF per client?

   - [ ] Yes: every client should have its own BFF
   - [x] Not yet: one gateway with a few aggregated endpoints is enough
   - [ ] Yes, but only for the website
   - [ ] No: BFFs only work with GraphQL

   <details><summary>Answer</summary>

   BFFs pay when separate teams build the clients or the screens are very different. One team with similar screens would only get two more servers to run.

   </details>

## Before moving on
<!-- bite: e2bad67d-23fc-474e-9068-5139d709bd63 -->

That completes the section: services that own their data, calls kept few and shallow, events published reliably through an outbox, changes across services done as sagas, one front door, and a backend shaped for each client behind it. All of these services now need building, shipping and running somewhere. Section 13, Cloud and Infrastructure, puts Mama Put in containers, on Kubernetes, with its infrastructure written as code.

**Next:** [[backend/13-cloud-and-infrastructure/01-containers-1/index|Containers 1]].

## Related
<!-- bite: 8db5e616-30ee-441f-8e36-358a3d73e793 -->

- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: the front door the BFFs sit behind.
- [[architecture/03-architectural-patterns/04-microservices-patterns|Microservices Patterns]]: BFFs alongside gateways and sidecars.
- [[frontend/frameworks/next/07-where-the-page-gets-built/045-server-actions-and-route-handlers|Server Actions and Route Handlers]]: Mama Put Web's server code, a BFF for the website.

## About this lesson
<!-- bite: 3083b58d-09a2-4579-9b72-f227c7ee2071 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 12.
- **Checked (once run):** the lab runs four stand-in services and three BFFs in the test process, and asserts: `app-bff` makes 3 service calls and sends 229 bytes, `web-bff` 4 calls and 463 bytes, the one-size endpoint 569 bytes; both screens show the total 5,100 while the menu prices add up to 5,600; all four services see customer 7; an unknown screen is a `404` and a stopped payments service a `502`. The byte counts and totals are also worked out and asserted by `scripts/diagrams/backend_services.py`. Step 8 is the learner's own and isn't in the lab.
