---
id: 89c46404-4649-48aa-b56d-beec0d45b573
---

# Sharding 1: Customers Split Across Four Databases

**Sharding is splitting your data across several database servers, each holding some of the rows, with a key such as the customer's phone deciding which server holds which.**

## What sharding is
<!-- bite: 64918a5e-dc20-4646-8f25-c128c7047221 -->

Replicas copy all the data to more servers, so they help with reads. Writes still all go to one primary, and every server still has to hold everything. When Mama Put becomes a chain taking orders across the country, there's a point where one primary can't take the writes, or one disk can't hold the data.

**Sharding** splits the rows themselves. Each **shard** is a separate database holding some customers and their orders. A **shard key**, here the customer's phone number, decides which shard: a hash of it, divided by the number of shards. Everything about one customer is on one shard, so "Ada's orders" asks one server. Anything not about one customer asks all of them. This lesson spreads 2,000 customers over four databases, counts which queries ask one shard and which ask four, and meets the customer who makes one shard much busier than the rest.

## Before you start
<!-- bite: 45ab0c02-9082-45ed-b287-1702f71f3d48 -->

You should have finished [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]]: you've routed queries between servers in code.

After this lesson you will be able to:

1. Choose a shard key and route each customer to a shard with a hash.
2. Write queries that go to one shard, and see which ones must go to all.
3. Combine answers from several shards, including the newest rows overall.
4. Spot a hot key that loads one shard more than the others.

## Where we stopped
<!-- bite: 97679c2d-a104-4323-b4a0-af77bb04c59e -->

So far `store/model/` has had one database, with replicas copying it. Today it gets four databases with the same tables, `shard_0` to `shard_3`, and a `Shards` class that decides which one each query goes to. In the lab, all four live in one throwaway PostgreSQL. In production each would be its own server, usually with its own replicas.

## Think of it like this
<!-- bite: 70d1effe-17dd-4d97-af5d-0052cc31967c -->

Mama Put's order books got too heavy for one shelf, so she split her customers across four books. Which book? She adds up the digits of the customer's phone number in a special way and keeps the remainder after dividing by 4: 0, 1, 2 or 3. Ada always gets book 0, so all of Ada's orders are in book 0.

"Show me Ada's orders" means opening one book. But "how many plates of jollof did we sell?" means opening all four, counting in each, and adding the counts up.

**Where the picture stops working.** One customer, a big office that orders lunch for 200 people every day, has more orders than hundreds of ordinary customers put together. Their book gets fat while the others stay thin, and no recipe of digits can fix that, because all of one customer's orders have to stay in one book.

## Terms used in sharding
<!-- bite: cd5ab9b1-91a4-4096-805a-56e226247f75 -->

1. **Shard**: This is one database holding part of the data: some customers and everything about them.
2. **Shard key**: This is the column that decides which shard a row lives on. Here, the customer's phone.
3. **Hash**: This is a function that turns a value into a number that looks random, the same number every time. Here, `crc32`.
4. **Routing**: This is working out which shard a query should go to, from its shard key.
5. **Fan-out** (or **scatter-gather**): This is sending a query to every shard and combining the answers.
6. **Hot key**: This is one shard key with far more rows or traffic than the rest, which overloads its shard.

## Step 1: four shards
<!-- bite: fea331f5-538c-4810-a328-5473c53eba42 -->

Every shard has the same tables. In `store/model/`, create `shard.sql`:

```sql
-- Every shard has the same tables. Each holds only its own customers and their orders.
CREATE TABLE customers (
  phone text PRIMARY KEY,
  name  text NOT NULL
);
CREATE TABLE orders (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  phone      text NOT NULL REFERENCES customers,
  dish       text NOT NULL,
  created_at timestamptz NOT NULL
);
CREATE INDEX ON orders (phone);
CREATE INDEX ON orders (created_at);
```

## Step 1: making the four databases
<!-- bite: 05dd4b36-f75c-4905-81c6-5e73483f4803 -->

Make four databases and run it in each:

```sql
CREATE DATABASE shard_0;  -- and shard_1, shard_2, shard_3
```

Then `psql -d shard_0 -f shard.sql`, and the same for the others. The foreign key from `orders` to `customers` still works, because a customer and their orders are always on the same shard.

## Step 2: routing by phone
<!-- bite: dd0470dc-a744-4b73-95a6-95d109dbbd6d -->

Create `shards.ts`:

```ts
import pg from "pg";
import { crc32 } from "node:zlib";

// Which shard a customer lives on: a hash of their phone number, divided by the number of shards.
// The same phone always gives the same shard, and different phones spread evenly.
export function shardFor(phone: string, shards: number): number {
  return crc32(phone) % shards;
}

export class Shards {
  pools: pg.Pool[];
  queries: number[];                // how many queries each shard has been sent

  constructor(pools: pg.Pool[]) {
    this.pools = pools;
    this.queries = pools.map(() => 0);
  }

  async on(shard: number, sql: string, params: unknown[] = []) {
    this.queries[shard]++;
    return (await this.pools[shard].query(sql, params)).rows;
  }

  // Everything about one customer is on one shard: one query.
  async addCustomer(phone: string, name: string) {
    await this.on(shardFor(phone, this.pools.length), "INSERT INTO customers VALUES ($1, $2)", [phone, name]);
  }
  async addOrder(phone: string, dish: string, at: string) {
    await this.on(shardFor(phone, this.pools.length),
      "INSERT INTO orders (phone, dish, created_at) VALUES ($1, $2, $3)", [phone, dish, at]);
  }
  async ordersOf(phone: string) {
    return this.on(shardFor(phone, this.pools.length),
      "SELECT phone, dish, created_at FROM orders WHERE phone = $1 ORDER BY created_at", [phone]);
  }

  // A question that isn't about one customer has to ask every shard and combine the answers.
  async everywhere(sql: string, params: unknown[] = []) {
    const parts = await Promise.all(this.pools.map((_, s) => this.on(s, sql, params)));
    return parts.flat();
  }

  // The newest orders overall: each shard's newest `limit`, merged, then the newest `limit` of those.
  async latest(limit: number) {
    const rows = await this.everywhere(
      "SELECT phone, dish, created_at FROM orders ORDER BY created_at DESC LIMIT $1", [limit]);
    return rows.sort((a, b) => b.created_at - a.created_at).slice(0, limit);
  }
}
```

## Step 2: what each piece does
<!-- bite: d3b916a3-f71b-4a6d-be97-055dffe13e35 -->

1. **`shardFor`** hashes the phone with `crc32`, built into Node's `zlib`, and takes the remainder after dividing by the number of shards. The same phone always gets the same shard.
2. **`on`** sends a query to one shard and counts it, so the lab can check how many shards each operation asked.
3. **`addCustomer`, `addOrder` and `ordersOf`** route by phone: one query, one shard.
4. **`everywhere`** sends the same query to every shard at once, with `Promise.all`, and joins the rows.
5. **`latest`** asks each shard for its newest `limit` orders, then sorts those together and keeps the newest `limit`.

## Step 3: where 2,000 customers go
<!-- bite: b7f25b1d-8715-4a5c-a672-2b315757f1d9 -->

Make one `pg.Pool` per shard (`new pg.Pool({ database: "shard_0" })` and so on), add 2,000 customers with `addCustomer`, then count each shard's customers. Predict first: how even is it?

<details><summary>What you should see</summary>

500 on each of the 4 shards. Ada, 08000000042, is on shard 0; her neighbour 08000000043 is on shard 2. A hash spreads neighbouring keys far apart, which is what keeps the shards even.

</details>

## Routing, drawn
<!-- bite: f5de8e0f-050b-4452-a579-5246b4308f99 -->

![Sharding by phone: a hash of the phone number picks one of 4 databases, so all of a customer's rows live together](../../images/bm-shard-routing.svg)

Exactly 500 each is luckier than usual: with these phone numbers, `crc32` happens to divide perfectly. Real keys give a spread like 487, 509, 496, 508, close enough not to matter.

**Done when** each shard has about 500 customers.

## Step 4: one customer, one shard
<!-- bite: 3f1d8205-3481-44a1-a997-02a8f02db4b6 -->

Load 20,000 orders, 10 for each customer (the lab sends each shard one bulk `INSERT`; `addOrder` one at a time works too, just more slowly). Then:

```ts
const db = new Shards(pools);
console.log((await db.ordersOf("08000000042")).length, db.queries);
```

<details><summary>What you should see</summary>

10 orders, and `queries` is `[1, 0, 0, 0]`: one query, to shard 0. The other three servers never heard about it.

</details>

This is what sharding buys. Each shard holds a quarter of the data and takes a quarter of the customer-shaped queries. Four shards, roughly four times the room, as long as most queries are about one customer.

**Done when** Ada's orders came from one shard.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py sharding-1/typescript` starts a throwaway PostgreSQL with four databases, runs the checks, and checks this page still shows the same code.

## Step 5: questions that ask every shard
<!-- bite: d1666d5f-f3a7-4e33-ba5b-e7f5c024b635 -->

The kitchen asks how many jollof orders there have been. Jollof isn't a shard key, so any shard could have some:

```ts
const parts = await db.everywhere("SELECT count(*)::int AS n FROM orders WHERE dish = 'jollof'");
```

<details><summary>What you should see</summary>

Four rows, one from each shard: 1,250 each. Added up in the API, 5,000. `queries` is `[1, 1, 1, 1]`.

</details>

## Fan-out, drawn
<!-- bite: 7b89c0e7-a437-4177-8a63-1d1bd7240892 -->

![A question that isn't about one customer goes to every shard, and the API combines the answers](../../images/bm-fan-out.svg)

A fan-out costs every shard some work, and it's as slow as the slowest shard. Counts and sums are easy to combine. Averages need care: add up each shard's sum and count, then divide, never average the averages.

**Done when** the four counts add up to 5,000.

## Step 6: the newest orders overall
<!-- bite: 93bd7bf7-4f1c-4193-a08c-20de7c5f7523 -->

The kitchen screen shows the 20 newest orders, from everyone. `await db.latest(20)` asks each shard for its 20 newest, gets 80 rows back, sorts them and keeps 20. Why 20 from each, and not 5?

<details><summary>What you should see</summary>

The lab checks the 20 against the true newest 20 and they match. If the 20 newest all happened to be on one shard, asking each for 5 would miss 15 of them. Each shard has to send as many as you want in the end.

</details>

That's fine for 20. For page 50 of a list sorted across all shards, every shard would have to send 1,000 rows. Lists sorted across all customers belong somewhere else: a read model built for them, like Denormalisation 2's, or a search index.

**Done when** `latest(20)` returns the same 20 orders as the newest 20 overall.

## Step 7: a hot key
<!-- bite: 8901ca69-9360-4781-b518-f3f4b7223d84 -->

A company account, 08099999999, starts ordering lunch for its staff: 6,000 orders. Add them, then count each shard's orders. Predict first.

<details><summary>What you should see</summary>

The office is on shard 1. Shards 0, 2 and 3 have 5,000 orders each; shard 1 has 11,000. One customer has put 42% of all 26,000 orders on one of four servers.

</details>

![Orders on each shard after one company account places 6,000: 5,000 on three shards, 11,000 on the office account's shard](../../images/bm-hot-shard.svg)

## Fixing a hot key
<!-- bite: 210a79cc-65b8-4436-ac3f-ff8333689f09 -->

No hash can spread this. Every one of the office's orders has the same shard key, so they all land together, by design. The fixes change the key: shard the office's orders by `(phone, month)` or by delivery address, give very large accounts a shard of their own, or accept it and put the busiest shard on a bigger server. All of them are easier to plan before the hot key arrives.

**Done when** you've seen 11,000 on shard 1.

## Choosing a shard key
<!-- bite: 6134b5a7-1f1b-4865-81af-57a68ed0fb95 -->

The key decides everything, and changing it later means moving all the data. Choose the one that:

1. **Most queries name.** Mama Put's API is mostly "this customer's orders", "this customer's profile". The phone is in nearly every request.
2. **Keeps things that change together on one shard.** An order and its customer are on the same shard, so one transaction can still cover both. A transaction across two shards is a distributed transaction, which [[architecture/04-distributed-systems/10-distributed-transactions|distributed transactions]] explains, and you want to avoid.
3. **Spreads evenly.** Many different values, none with a large share. A country code would be a terrible key: one shard would get Nigeria.

What you give up: joins and unique constraints across shards. A query joining orders to a menu table works only if every shard has its own copy of the menu, which is how small, rarely-changed tables are usually handled.

## Step 8: your turn
<!-- bite: 0a186251-1d0f-48a3-b6ac-ef0a169a3b42 -->

On your own, without the lab: add `Shards.averageOrdersPerCustomer()`, the average across all customers on all shards, using `everywhere`. Make sure it gives the same answer as one big database would, then add the office's 6,000 orders and check that it still does.

<details><summary>What you should see</summary>

Ask each shard for `count(*)` from `orders` and `count(*)` from `customers`, add the orders up, add the customers up, then divide: 20,000 / 2,001 is about 10.0 (2,001 with the office). After the office's orders, 26,000 / 2,001 is about 13.0. Averaging the four shards' own averages happens to land close here (about 22.0 on shard 1, 10.0 on the others, about 13.0 overall), only because every shard has about 500 customers. With shards of different sizes it goes wrong, as question 3 below shows, so add up first and divide last.

</details>

**Done when** your average matches the one-database answer.

## Check your understanding
<!-- bite: bf570fa4-97e3-45fe-bc14-81c62c03e74a -->

Try each one before you open the answer.

1. <!-- q: mcq id="3b8d0f61" -->
   Users are sharded by `user_id`. Which query goes to one shard?

   - [x] this user's messages
   - [ ] the 10 newest messages from everyone
   - [ ] how many users signed up today
   - [ ] every message containing "hello"

   <details><summary>Answer</summary>

   This user's messages: the shard key is in the query, so the router knows the one shard. The others aren't about one user, so every shard has to be asked.

   </details>

2. <!-- q: exact id="e5a2c79d" answer="40" -->
   With 4 shards, the API wants the 10 newest orders overall. Each shard is asked for its 10 newest. How many rows come back to the API before it picks the final 10?

   <details><summary>Answer</summary>

   40: 10 from each of the 4 shards. All 10 newest could be on one shard, so each has to send 10.

   </details>

3. <!-- q: mcq id="96d4b1e2" -->
   Three shards report average order values of ₦2,000 (over 100 orders), ₦2,000 (over 100 orders) and ₦5,000 (over 800 orders). What's the true average across all orders?

   - [ ] ₦3,000
   - [x] ₦4,400
   - [ ] ₦5,000
   - [ ] ₦2,000

   <details><summary>Answer</summary>

   ₦4,400. Add the totals: 100 × 2,000 + 100 × 2,000 + 800 × 5,000 = 4,400,000, over 1,000 orders. Averaging the three averages gives ₦3,000, which ignores how many orders each shard has.

   </details>

4. <!-- q: mcq id="1c7f5a08" -->
   An app shards by `country`. What's the main problem?

   - [ ] the hash function can't handle text
   - [x] a few countries have most of the users, so their shards are overloaded
   - [ ] queries by user can't be routed
   - [ ] it needs more than 4 shards

   <details><summary>Answer</summary>

   Few distinct values with very uneven sizes: every user in the biggest country lands on one shard, a hot key. A key with many values and no big share, such as a user id, spreads evenly.

   </details>

5. <!-- q: open id="4e9b2d76" -->
   A marketplace shards orders by `buyer_id`. Sellers complain that their "my sales" page is slow. Explain why, and propose two ways to make it fast without moving everything to one database.

   <details><summary>Answer</summary>

   "My sales" is about a seller, not a buyer, so the router doesn't know which shard has a seller's orders and has to ask every shard, and the page is as slow as the slowest. Options: keep a second copy of each order sharded by `seller_id`, a read model written alongside the first (or from an event), so the seller's page asks one shard; or build a per-seller summary table, refreshed or kept by events, that the page reads instead of the orders. Both are denormalisation across shards: more writing, kept right by one process, checked for drift.

   </details>

## Before moving on
<!-- bite: c1d66313-d86b-4497-934c-4d0e7b53c331 -->

Four shards, chosen by `crc32(phone) % 4`, spread the customers evenly. Mama Put keeps growing, and soon four isn't enough. Adding a fifth changes `% 4` to `% 5`, and that changes the shard for almost every customer. In [[backend/06-data-modelling/10-sharding-2/index|Sharding 2]] we count how many customers that moves, build a design where adding a shard moves only the customers it has to, actually move them, and fix order ids so two shards never hand out the same one.

## Related
<!-- bite: 462d28d6-a0b1-4403-a131-0d5318e4c16d -->

- [[databases/32-replication-and-scaling-1|Replication and scaling]]: partitioning and sharding, as theory.
- [[architecture/04-distributed-systems/10-distributed-transactions|Distributed transactions]]: why one transaction across two shards is hard.
- [[backend/06-data-modelling/04-denormalisation-2/index|Denormalisation 2]]: read models, for the questions sharding makes slow.

## About this lesson
<!-- bite: 79d6e729-14cb-4eae-bd10-90005e9f01eb -->

- **Level:** intermediate. Part 1 of 2 on sharding, backend section 06.
- **Checked:** the lab makes four databases in a throwaway PostgreSQL 18.6, loads 2,000 customers and 20,000 orders by `shardFor`, and asserts: 500 customers on each shard, 08000000042 on shard 0 and 08000000043 on shard 2; Ada's 10 orders take one query, to shard 0; the jollof count takes one query to each shard and returns 1,250 from each, 5,000 in all; `latest(20)` returns exactly the 20 newest orders; after 6,000 orders from 08099999999 (shard 1), shard 1 holds 11,000 orders and the others 5,000 each, 42% of 26,000. `scripts/diagrams/backend_model.py` recomputes the spread, Ada's and the office's shards, and the jollof counts with Python's `zlib.crc32`, which gives the same values as Node's. "Real keys give a spread like 487, 509…" is an illustration, not measured. Step 8 is the learner's own and isn't in the lab.
