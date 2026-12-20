---
id: cbf58b1d-c0f8-402c-bfee-39675debacba
---

# ORMs and N+1: Counting the Queries You Really Send

**The N+1 problem is code that fetches a list with one query and then sends one more query for each item in it, and ORMs make it easy to write without noticing.**

## What N+1 is
<!-- bite: 65d06f85-4ed3-422f-aaff-31032f698172 -->

`GET /orders?limit=500` shows each order with its customer's name. The tidy way to write it with an ORM: load 500 orders, then for each one, `order.customer.name`. It reads beautifully. Behind it, the ORM sends one query for the orders, then one query per order to fetch its customer: **501 queries** for one page.

That's the **N+1 problem**: 1 query for the list, plus N for the items. Each query is quick on its own, so it passes every test with 10 rows. With real pages and a real network between the app and the database, the waiting adds up, and because each request holds a database connection the whole time, a few of them at once can starve every other request. This lesson counts the queries, then cuts them to 2 or 1.

## Before you start
<!-- bite: 201b6dc5-149e-4516-aa55-0cd5eb71aa0a -->

You should have finished [[backend/05-database-internals/10-isolation-levels-2/index|Isolation Levels 2]].

After this lesson you will be able to:

1. Spot the N+1 shape in code: a query inside a loop, or a lazy relation read inside one.
2. Count the queries a request sends.
3. Fix N+1 with a join, or with one batched query for all the related rows.
4. Name what common ORMs call those two fixes.

## Where we stopped
<!-- bite: 8da45bec-b8f0-4f00-b111-b4d7ec027177 -->

The isolation lessons worked on single rows. Today we go back to the API's list endpoint. A new small schema, `people.sql`, has 500 customers and 5,000 orders. `store/repo.ts` gets a client that counts queries, an `Order` class shaped like an ORM's, and three ways to build one page.

## Think of it like this
<!-- bite: 4d27e857-5483-48a8-9a4b-d3bec2d7438e -->

Mama sends you to the market for the ingredients on a list of 50 dishes. You walk to the market, buy what the first dish needs, walk home. Walk back, buy for the second dish, walk home. Fifty trips. Each trip is short, but you spend the whole day walking.

The sensible way: read the whole list first, write down everything you need, and go once.

**Where the picture stops working.** At the market you'd notice you were walking a lot. Code doesn't notice: the loop looks like one line, and every "trip" is hidden inside a property called `customer`.

## Terms used in this lesson
<!-- bite: f3817baf-8466-4c75-b88b-2e213a1ba135 -->

1. **ORM** (object–relational mapper): This is a library that turns rows into objects in your language and back, and writes the SQL for you. Prisma, TypeORM, Sequelize, Django's ORM and Hibernate are ORMs.
2. **Relation**: This is a link between two kinds of object, such as an order's customer, that the ORM can load for you.
3. **Lazy loading**: This is loading a relation only when code first reads it, with its own query.
4. **Eager loading**: This is loading the relation up front, together with the list, in one or two queries.
5. **Round trip**: This is one query going from the app to the database and its answer coming back. Each one costs network time, whatever the query does.
6. **N+1**: This is the pattern of 1 query for a list plus 1 more per item.

## Step 1: the data
<!-- bite: af1fad9f-0301-4d07-891c-1f532eb49bc1 -->

Create `people.sql` in `store/` and run it:

```sql
-- 500 customers and 5,000 orders, 10 each.
CREATE TABLE customers (id bigint PRIMARY KEY, name text NOT NULL);
CREATE TABLE orders (id bigint PRIMARY KEY, customer_id bigint NOT NULL REFERENCES customers, dish text NOT NULL);
INSERT INTO customers SELECT i, 'Customer ' || i FROM generate_series(1, 500) AS i;
INSERT INTO orders SELECT i, 1 + i % 500, (ARRAY['jollof', 'egusi', 'suya'])[1 + i % 3] FROM generate_series(1, 5000) AS i;
```

## Step 2: a lazy loader, and two fixes
<!-- bite: 2ce7ae9e-ff11-4f35-8e10-6021515a7a68 -->

Create `store/repo.ts`. Instead of installing an ORM, it has the same shape as one: an `Order` whose `customer()` loads on first use.

```ts
import pg from "pg";

// A client that counts the queries it sends, so we can see what a page of the API really costs.
export class CountingDb {
  queries = 0;
  db: pg.Client;
  constructor(db: pg.Client) {
    this.db = db;
  }
  async query(sql: string, params: unknown[] = []) {
    this.queries++;
    return (await this.db.query(sql, params)).rows;
  }
}

// The shape every ORM gives you: an order object whose customer is loaded the first time you ask for it.
export class Order {
  id: number; dish: string; customerId: number; db: CountingDb;
  constructor(row: any, db: CountingDb) {
    this.id = Number(row.id); this.dish = row.dish; this.customerId = Number(row.customer_id); this.db = db;
  }
  async customer(): Promise<{ id: number; name: string }> { // lazy: one query, every time it's called
    const [row] = await this.db.query("SELECT id, name FROM customers WHERE id = $1", [this.customerId]);
    return { id: Number(row.id), name: row.name };
  }
}

// GET /orders?limit=50 the easy way: 1 query for the orders, then 1 more per order for its customer.
export async function pageLazy(db: CountingDb, limit: number) {
  const rows = await db.query("SELECT id, dish, customer_id FROM orders ORDER BY id LIMIT $1", [limit]);
  const out = [];
  for (const r of rows) {
    const o = new Order(r, db);
    out.push({ id: o.id, dish: o.dish, customer: (await o.customer()).name });
  }
  return out;
}

// Fix 1: one query with a JOIN.
export async function pageJoined(db: CountingDb, limit: number) {
  const rows = await db.query(
    `SELECT o.id, o.dish, c.name FROM orders o JOIN customers c ON c.id = o.customer_id ORDER BY o.id LIMIT $1`, [limit]);
  return rows.map((r: any) => ({ id: Number(r.id), dish: r.dish, customer: r.name }));
}

// Fix 2: two queries. The orders, then every customer they need at once. This is what ORMs do when you
// ask them to load the relation up front (Prisma `include`, Django `prefetch_related`).
export async function pageBatched(db: CountingDb, limit: number) {
  const rows = await db.query("SELECT id, dish, customer_id FROM orders ORDER BY id LIMIT $1", [limit]);
  const ids = [...new Set(rows.map((r: any) => r.customer_id))];
  const people = await db.query("SELECT id, name FROM customers WHERE id = ANY($1)", [ids]);
  const name = new Map(people.map((p: any) => [p.id, p.name]));
  return rows.map((r: any) => ({ id: Number(r.id), dish: r.dish, customer: name.get(r.customer_id) }));
}
```

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py orms-and-n-plus-1/typescript` starts a throwaway PostgreSQL, counts each page's queries, and checks this page still shows the same code.

## Step 3: predict, then count
<!-- bite: 39bc70a4-b314-4ee3-9504-74844ef5641a -->

Write `count.ts` that builds a page of 50 with each function, on a fresh `CountingDb` each time, and prints `db.queries`. Then do it for a page of 500.

Before running it, write down the six numbers.

<details><summary>What you should see</summary>

Lazy: **51** for 50 orders, **501** for 500. Batched: **2** and **2**. Joined: **1** and **1**. All three return the same page: order 1 is egusi, for Customer 2.

</details>

![Queries to send one page of 500 orders with their customers' names: 501 lazy, 2 batched, 1 with a join](../../images/bd-n-plus-one.svg)

**Done when** you have the six counts, and the three pages are equal.

## Why the count matters more than the queries
<!-- bite: da4fc793-6ffd-4bd8-9d23-9a9715127b33 -->

Each of the 501 lazy queries is a fast primary-key lookup, about the cheapest query there is. The cost is the **round trips**. On your laptop the database is on the same machine, so a round trip is a fraction of a millisecond and the lazy page still feels fine. In production the database is another machine; a round trip in the same data centre is often around a millisecond.

## A millisecond each
<!-- bite: bf2753eb-aaf2-47f4-9b48-79ff8c7eef14 -->

The lab adds 1 ms to every query to stand in for that network:

![Time for the page of 500 when every query costs a 1 ms round trip: about 860 ms lazy, about 8 ms with a join](../../images/bd-n-plus-one-time.svg)

Around 0.8 to 1 second for the lazy page, against under 10 ms for the join. And for that whole second, the request holds one of the pool's few database connections ([[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]), so a handful of these at once leaves other requests waiting. That's how an N+1 on one endpoint becomes a slow site.

## The two fixes in an ORM
<!-- bite: b02914f5-1a89-437e-a560-8730b410e15b -->

You rarely write the fix by hand; you tell the ORM to load the relation eagerly:

1. **A join** (one query): Django's `select_related`, Prisma's `relationLoadStrategy: "join"`, TypeORM's `leftJoinAndSelect`, Hibernate's `JOIN FETCH`. Best for "one" relations, like an order's customer.
2. **A batch** (one extra query per relation, `WHERE id = ANY(…)` or `IN (…)`): Django's `prefetch_related`, Prisma's `include` by default, Sequelize's `include` with `separate`. Best for "many" relations, like a customer's orders, where a join would repeat the customer on every row.

Both turn N+1 into a fixed number of queries, whatever the page size. Many ORMs can also log every query they send; turn that on in development, and a page that prints hundreds of lines is the warning.

## Spotting it in code review
<!-- bite: 2e321529-0fa0-46b7-a1a6-7389f9da0567 -->

1. A `for` loop or `.map` with an `await` on a database call inside.
2. A relation read inside a loop (`order.customer`, `user.posts`) where the list query didn't load it.
3. A template or serializer that touches a relation per item: the loop is hidden in the view.
4. A test that passes with 3 rows but no test that counts queries. Add one: "this endpoint sends at most 3 queries for a page of 50".

## Step 4: your turn
<!-- bite: 07731135-9b4e-4c8b-9735-61c05c2b3644 -->

The kitchen screen shows each customer with their last 3 orders: `GET /customers?limit=100`. On your own, write it three ways: lazy (a query per customer), batched, and as one query. For one query, look up `LATERAL` joins, or use the window function `row_number() OVER (PARTITION BY customer_id ORDER BY id DESC)`. Count each one's queries before you run it.

<details><summary>What you should see</summary>

Lazy: 101 queries. Batched: 2 (the customers, then `SELECT … FROM orders WHERE customer_id = ANY($1)` with the window function to keep the last 3 per customer, grouped in code). One query: 1, with `JOIN LATERAL (SELECT … FROM orders o WHERE o.customer_id = c.id ORDER BY o.id DESC LIMIT 3)`. Check all three give the same result.

</details>

**Done when** you have three versions that agree, and their query counts are 101, 2 and 1.

## Check your understanding
<!-- bite: 0dc4de41-a665-46b1-9e15-e7bb29737b21 -->

Try each one before you open the answer.

1. <!-- q: exact id="b8d1e042" answer="201" -->
   An endpoint loads 200 posts with one query, then reads each post's author through a lazy relation. How many queries does it send?

   <details><summary>Answer</summary>

   201: 1 for the posts, plus 1 per post for its author.

   </details>

2. <!-- q: mcq id="4f6a2c93" -->
   The same endpoint is changed to load the posts, then `SELECT … FROM authors WHERE id = ANY($1)` with every author id at once. How many queries now, for 200 posts?

   - [ ] 1
   - [x] 2
   - [ ] 101
   - [ ] 200

   <details><summary>Answer</summary>

   2: one for the posts and one for all their authors, whatever the page size.

   </details>

3. <!-- q: mcq id="e2c97b10" -->
   Why does an N+1 endpoint feel fine on a laptop and slow in production?

   - [ ] production databases are slower at primary-key lookups
   - [x] on the laptop each round trip is a fraction of a millisecond; in production each one crosses a network, and hundreds of them add up
   - [ ] ORMs turn off lazy loading on laptops
   - [ ] the laptop has more memory

   <details><summary>Answer</summary>

   The queries are equally cheap; the round trips aren't. Hundreds of round trips at about a millisecond each make the request take hundreds of milliseconds, holding a database connection throughout.

   </details>

4. <!-- q: exact id="7a03f5d8" answer="1000" accept="1,000" -->
   An endpoint sends 1,001 queries, and each round trip to the database takes 1 ms. Ignoring the work inside the database, about how many milliseconds does it spend waiting on round trips? (Round to the nearest thousand.)

   <details><summary>Answer</summary>

   About 1,000 ms: 1,001 round trips × 1 ms, so about a second just waiting on the network.

   </details>

5. <!-- q: open id="c39e8a61" -->
   A teammate fixes an N+1 on "customers with all their orders" by joining customers to orders in one query. The page now returns 50 customers with 400 orders between them. What does the result look like, and when might two queries be better?

   <details><summary>Answer</summary>

   The join returns 400 rows, each repeating its customer's columns, and the code must group them back into 50 customers. For a "many" relation, especially with wide parent rows, a batch (customers, then all their orders with `WHERE customer_id = ANY(…)`) sends less repeated data and is simpler to assemble. Joins suit "one" relations, like an order's customer.

   </details>

## Before moving on
<!-- bite: 9238f082-31c1-40d8-a201-eec28c85ddf5 -->

The N+1 page held one database connection for a whole second. How many connections does the app have, and what happens to the 21st request when 20 are busy? [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] measures the queue that forms, and what one forgotten `release()` does to it.

## Related
<!-- bite: 9ee5aa43-c0ee-4aa0-a2e6-a99bad91d4af -->

- [[databases/35-operating-a-database-1|Operating a database]]: ORMs and N+1 from the database's side.
- [[backend/interview/01-production-debugging|Production debugging]]: an N+1 found from a slow endpoint.
- [[backend/03-api-engineering/04-pagination-1/index|Pagination 1]]: the page sizes these numbers depend on.

## About this lesson
<!-- bite: cd17b252-06d1-44f8-90f9-26e6263c2749 -->

- **Level:** intermediate. Backend section 05.
- **Checked:** the lab builds each page against a throwaway PostgreSQL 18.6 and asserts 51 and 501 queries for lazy pages of 50 and 500, 2 batched and 1 joined at both sizes, the three pages equal (order 1: egusi, Customer 2), and, with 1 ms added before every query, the lazy page of 500 over 501 ms and the joined one under 100 ms. Three runs gave 771 to 961 ms lazy and 3 to 8 ms joined; the picture uses 860 and 8. The repository has the shape of an ORM's lazy relation but isn't one; the ORM names for eager loading are from their documentation, not run here. "Around a millisecond" for a round trip in one data centre is a typical figure, not measured. Step 4 is the learner's own and isn't in the lab.
