---
id: f2f6754f-5239-424c-8b29-09af324e5a53
---

# Service Boundaries 1: Each Service Owns Its Data

**A microservice owns its data: only its code reads and writes its database, and every other service gets that data by asking it or by keeping a copy it updates from the owner's events; the joins and foreign keys between their tables are gone.**

## What a service boundary is
<!-- bite: afd24e0b-7949-4c08-981f-952ebc43ea46 -->

A **microservice** is a part of the backend that runs, deploys and fails on its own: Mama Put's menu service, orders service and payments service. The line between two of them is a **service boundary**. What makes it real is the data: each service has its own database, and no other service connects to it.

That rule is what lets the menu team change their tables, or the orders service be down, without breaking anyone else. It also takes things away. The orders service can't `JOIN dishes` any more, and a foreign key can't check that a dish exists, because the dishes are in a database it can't see.

So whenever orders needs menu data, it chooses between two ways. **Ask**: call the menu service every time, and get the current answer, if it's up. **Copy**: keep its own small copy of the menu data it needs, updated from the menu service's events, which is fast and always there, but only as fresh as the last event. This lesson splits Mama Put's database in two and measures both.

## Before you start
<!-- bite: 45ea4d69-59ae-477b-9605-3e63885e7517 -->

You should have finished [[backend/11-system-design/index|section 11, System Design]], especially [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]], and read [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services]].

After this lesson you will be able to:

1. Say what a service owning its data means, and what it takes away.
2. Get another service's data by asking it, and measure what each call costs.
3. Keep a local copy of another service's data from its events.
4. Choose between asking and copying for a given piece of data.

## Where we stopped
<!-- bite: 41f16710-7a92-413f-8032-a4a34560b0ba -->

Section 11 left Mama Put as copies of one server and one database. Today we start `services/` with `split.sql`, which creates the menu database and the orders database separately, and `split.ts`, with a menu service, two ways of placing an order, and the handler that keeps the orders service's copy of prices.

## Think of it like this
<!-- bite: c39095ec-ff1f-48dd-af9a-bd2d9568854a -->

Mama Put has split the business. The menu stall decides what's cooked and what it costs; the order counter takes orders. The order counter can't walk into the menu stall's office and read its price book any more.

When a customer orders, the counter can send a boy across to the menu stall to ask the price of jollof. That's always right, takes a minute each time, and if the stall is closed for lunch, no orders can be taken.

Or the counter can keep its own price list, and the menu stall shouts across whenever a price changes. That's instant and works while the stall is at lunch, but if the shout is late, a customer pays yesterday's price.

**Where the picture stops working.** A shout can be lost, or come twice, or come late. Event-Driven Architecture 2's rules apply to every copy.

## Terms used in this lesson
<!-- bite: 719ef88c-cf70-4d18-b97e-c1eb9485d4ae -->

1. **Microservice**: This is a part of a backend that's built, deployed and run on its own, and owns its own data.
2. **Service boundary**: This is the line between two services: what each owns and how they talk.
3. **Database per service**: This is the rule that only a service's own code reads and writes its database.
4. **Local copy**: This is data a service keeps from another service, updated from that service's events, sometimes called a replica or a cache of reference data.
5. **Source of truth**: This is the one service whose copy of a fact is the real one. The menu service is the source of truth for prices.

## Step 1: two databases
<!-- bite: 91cf77d9-ff9d-45a6-9ed7-e701a63462a6 -->

Create `split.sql`. The lab runs the part above `-- @orders` in the `menu` database and the rest in the `orders` database:

```sql
-- menu database: owned by the menu service. Nobody else connects to it.
CREATE TABLE dishes (id int PRIMARY KEY, name text NOT NULL, price_kobo int NOT NULL);
INSERT INTO dishes VALUES (1, 'jollof', 1500), (2, 'egusi', 2000), (3, 'suya', 2500);

-- orders database: owned by the orders service. order_items.dish_id points at a dish in another database,
-- so there's no foreign key: PostgreSQL can't check a row it can't see.
-- @orders
CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, total_kobo int NOT NULL);
CREATE TABLE order_items (order_id bigint NOT NULL REFERENCES orders, dish_id int NOT NULL, portions int NOT NULL);
-- The orders service's own copy of what it needs from the menu: just the price, kept up to date by events.
CREATE TABLE dish_prices (dish_id int PRIMARY KEY, price_kobo int NOT NULL, changed_at timestamptz NOT NULL);
```

**Done when** `split.sql` exists.

## Step 2: the menu service and two ways to order
<!-- bite: 09d4509c-9f42-4fcd-a9d7-f49874e44a30 -->

Create `split.ts`:

```ts
import { createServer } from "node:http";
import type pg from "pg";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// The menu service: the only code that reads the menu database. GET /dishes/:id answers with the price after
// `ms`, the time a real call takes on a network. `down` makes it answer 503, as during a deploy or an outage.
export function menuService(menu: pg.Pool, ms: number) {
  const state = { down: false };
  const server = createServer(async (req, res) => {
    await sleep(ms);
    const id = Number(req.url!.split("/").pop());
    const { rows } = state.down ? { rows: [] } : await menu.query("SELECT price_kobo FROM dishes WHERE id = $1", [id]);
    res.statusCode = state.down ? 503 : rows.length ? 200 : 404;
    res.end(JSON.stringify(rows[0] ?? {}));
  });
  return { server, state };
}

export type Item = { dishId: number; portions: number };

async function saveOrder(orders: pg.Pool, phone: string, items: Item[], prices: number[]) {
  const total = items.reduce((t, it, i) => t + it.portions * prices[i], 0);
  const { rows: [o] } = await orders.query("INSERT INTO orders (phone, total_kobo) VALUES ($1, $2) RETURNING id", [phone, total]);
  for (const it of items) await orders.query("INSERT INTO order_items VALUES ($1, $2, $3)", [o.id, it.dishId, it.portions]);
  return { id: Number(o.id), total };
}

// Way 1: ask the menu service for each dish's price, every order. Always the current price; as slow as the
// calls, and impossible while the menu service is down.
export async function placeOrderAsking(orders: pg.Pool, menuUrl: string, phone: string, items: Item[]) {
  const prices = [];
  for (const it of items) {
    const r = await fetch(`${menuUrl}/dishes/${it.dishId}`);
    if (r.status === 404) throw new Error(`no dish ${it.dishId}`);
    if (!r.ok) throw new Error("menu service unavailable");
    prices.push((await r.json()).price_kobo);
  }
  return saveOrder(orders, phone, items, prices);
}

// Way 2: read the orders service's own copy of the prices. Fast, and works with the menu service down;
// as old as the last `dish_changed` event applied.
export async function placeOrderFromCopy(orders: pg.Pool, phone: string, items: Item[]) {
  const prices = [];
  for (const it of items) {
    const { rows } = await orders.query("SELECT price_kobo FROM dish_prices WHERE dish_id = $1", [it.dishId]);
    if (!rows.length) throw new Error(`no dish ${it.dishId}`);
    prices.push(rows[0].price_kobo);
  }
  return saveOrder(orders, phone, items, prices);
}

// The menu service announces every change to a dish; the orders service applies it to its copy. The `WHERE`
// keeps an older event, arriving late, from overwriting a newer price (Event-Driven Architecture 2).
export async function applyDishChanged(orders: pg.Pool, e: { dishId: number; priceKobo: number; at: string }) {
  await orders.query(`
    INSERT INTO dish_prices VALUES ($1, $2, $3)
    ON CONFLICT (dish_id) DO UPDATE SET price_kobo = EXCLUDED.price_kobo, changed_at = EXCLUDED.changed_at
    WHERE dish_prices.changed_at < EXCLUDED.changed_at`, [e.dishId, e.priceKobo, e.at]);
}
```

1. **`menuService`** is the menu database's only reader. Other services see it only through `GET /dishes/:id`.
2. **`placeOrderAsking`** calls it once per dish.
3. **`placeOrderFromCopy`** reads `dish_prices`, the orders service's copy.
4. **`applyDishChanged`** keeps the copy, ignoring an event older than what's already there.

**Done when** `split.ts` exists.

## Step 3: what the foreign key used to do
<!-- bite: bb84593b-e711-4256-a3f1-d10dcea3e67e -->

Insert an order item for dish 99 into the orders database.

<details><summary>What you should see</summary>

It's accepted. In one database, `REFERENCES dishes` would have refused it. Across two, PostgreSQL can't check a row it can't see, so the orders service has to check itself, by asking or from its copy, and both are now application code that can have bugs.

</details>

![One database becomes two: the menu service owns dishes, the orders service owns orders and items, and the foreign key between them is gone](../../images/bm-split.svg)

**Done when** you've seen the item for a missing dish accepted.

## Step 4: asking against copying
<!-- bite: e2395b8c-9683-49fb-a609-8926220c1645 -->

Place a 2-dish order each way and time them. Then mark the menu service as down and try each again.

<details><summary>What you should see</summary>

Asking: about 45 ms, two calls of about 20 ms. From the copy: about 1 ms. With the menu down, asking fails ("menu service unavailable") and the copy still charges ₦30 for 2 jollof. Each call made in a request adds its time to the request and its failures to the request's failures.

</details>

![A 2-dish order: asking the menu service takes about 45 ms and fails while it's down; reading the local copy takes about 1 ms and keeps working](../../images/bm-ask-vs-copy.svg)

**Done when** you've seen the copy work while the menu service was down.

## Step 5: how old the copy is
<!-- bite: 66b83300-3772-4939-82a0-4fbf5926afde -->

Raise jollof to ₦18 in the menu database. Place an order from the copy and one by asking. Then apply the `dish_changed` event and order from the copy again. Finally apply an older event, late.

<details><summary>What you should see</summary>

From the copy before the event, ₦30 (the old ₦15 a plate); asking, ₦36; from the copy after the event, ₦36; after the late old event, still ₦36. Between the change and its event, the copy is wrong, and for a price that matters. Usually that's acceptable if it's seconds: decide by asking the business how long a price change may take to reach orders.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py service-boundaries-1/typescript` starts a throwaway PostgreSQL with one database per service, runs the checks, and checks this page still shows the same code.

**Done when** you've seen an order at the old price and one at the new.

## Step 6: your turn
<!-- bite: c25ad5b3-b012-41d9-b973-f0d9e85a8fa2 -->

On your own, without the lab: for each piece of data the orders service needs, decide whether it should ask or copy, and say why: a dish's price, whether a dish is sold out right now, a customer's delivery address, and whether a card payment succeeded.

<details><summary>What you should see</summary>

A reasonable split: **price**: copy, since it changes rarely and every order needs it, but record the price charged on the order so it never depends on the copy later. **Sold out**: copy, updated by events within seconds; overselling one plate is acceptable, and the kitchen can cancel. **Address**: copy at order time onto the order, because the order must keep the address it was delivered to even if the customer changes theirs. **Payment succeeded**: ask (or wait for the payments service's event), because acting on a stale "yes" means cooking food nobody paid for. The rule: copy what changes rarely and can be slightly old; ask, or wait for the owner, when acting on an old answer costs money or trust.

</details>

**Done when** each has a choice and a reason.

## Check your understanding
<!-- bite: 73da06ac-5164-498b-8760-0b34331dcd4b -->

Try each one before you open the answer.

1. <!-- q: mcq id="d45a3858" -->
   The menu and orders services each have their own database. Why can't `order_items.dish_id` have a foreign key to `dishes`?

   - [ ] foreign keys are slow
   - [x] the dishes table is in another database, which PostgreSQL can't check against
   - [ ] microservices don't allow constraints
   - [ ] dish ids change

   <details><summary>Answer</summary>

   A foreign key is checked inside one database. Across databases, the orders service has to check the dish itself.

   </details>

2. <!-- q: exact id="ded96c47" answer="75" -->
   An order of 3 dishes asks the menu service for each price, one after another, and each call takes 25 ms. How many milliseconds do the calls add to the order?

   <details><summary>Answer</summary>

   3 × 25 = 75 ms. Asking for all three in one call, or in parallel, cuts that; the next lesson is about exactly this.

   </details>

3. <!-- q: mcq id="4d75bf86" -->
   The orders service keeps a copy of prices. The menu service raises a price, and the event takes 5 seconds to arrive. What happens to an order placed 2 seconds after the change?

   - [ ] it fails
   - [x] it's charged the old price
   - [ ] it's charged the new price
   - [ ] it waits for the event

   <details><summary>Answer</summary>

   The copy still has the old price for those 5 seconds. Whether that's acceptable is a business decision, not a technical one.

   </details>

4. <!-- q: mcq id="63df0f34" -->
   A teammate gives the orders service a read-only login to the menu database "just for the price lookup". What's the problem?

   - [ ] read-only logins are insecure
   - [x] the menu team can no longer change their tables without breaking orders, so the two services are back to sharing a database
   - [ ] PostgreSQL won't allow two services to connect
   - [ ] it's slower than calling the service

   <details><summary>Answer</summary>

   Reading another service's tables makes those tables a shared contract nobody wrote down. Every rename or split in the menu database can now break orders. The point of owning data is that the only way in is the service's API or its events.

   </details>

5. <!-- q: open id="8838c9ca" -->
   Mama Put's orders page shows each order with the dish names. After the split, the names live in the menu service. Describe two ways to show them, and which you'd choose.

   <details><summary>Answer</summary>

   Ask: for each page, call the menu service for the names of the dishes on it, ideally in one call for all of them; current names, but every page view now depends on the menu service's speed and uptime. Copy: keep `dish_names` in the orders service from `dish_changed` events, or better, store the dish name on each order item when the order is placed. For order history, storing it on the order is right: an order from March should show what the customer bought in March, even if the dish was renamed since. That's the general lesson: data about a past event belongs on the event's record, not looked up later.

   </details>

## Before moving on
<!-- bite: b9474a4f-1561-47ca-bdea-2f50de684ae2 -->

Each call between services costs time and can fail, and the price lookup was one call per dish. [[backend/12-microservices/02-service-boundaries-2/index|Service Boundaries 2]] builds a screen that needs data from three services, measures what chatty boundaries cost, and asks when a boundary shouldn't be there at all.

## Related
<!-- bite: 623b89d4-2810-4992-963d-09c7b12ea1b4 -->

- [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services]]: drawing the lines inside one codebase first.
- [[backend/11-system-design/09-event-driven-architecture-2/index|Event-Driven Architecture 2]]: keeping a copy right when events come late or twice.
- [[architecture/03-architectural-patterns/01-monolith-microservices-serverless/index|Monolith, Microservices, Serverless]]: when splitting is worth it.

## About this lesson
<!-- bite: 9faf7881-2b43-4996-96cd-65b79a68ee1d -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on service boundaries, backend section 12.
- **Checked (once run):** the lab creates a `menu` and an `orders` database in a throwaway PostgreSQL with `pg` 8.23.1, runs a menu service in the test process with 20 ms per call, and asserts: an order item for a dish that doesn't exist is accepted; a 2-dish order asking the service takes at least 40 ms and from the copy under a quarter of that; with the service down, asking fails and the copy charges 3,000 kobo for 2 jollof; after a price rise, the copy charges 3,000 before the event and 3,600 after it and after a late older event, and asking charges 3,600. "About 45 ms" and "about 1 ms" are worked out, not measured. Step 6 is the learner's own and isn't in the lab.
