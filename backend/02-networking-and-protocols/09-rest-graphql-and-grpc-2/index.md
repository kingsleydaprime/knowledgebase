---
id: ba433f84-785f-48df-9440-1c4444c772fa
---

# REST, GraphQL and gRPC 2: What Each One Costs, and Choosing

**Each API style moves a cost somewhere: to the client's round trips, the server's database, the cache, or the contract both sides share.**

## Before you start
<!-- bite: 6f5d1672-7949-4924-bd02-ee774b524fdb -->

You should have finished [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]]: you've seen the same menu request in all three styles.

After this lesson you will be able to:

1. Explain the N+1 query problem in GraphQL, and fix it with a batch loader.
2. Say why REST responses cache easily and GraphQL ones don't.
3. Change an API without breaking old clients, in each style.
4. Choose a style for a given job and defend the choice.

## What choosing an API style means
<!-- bite: b4f0e51b-75e6-48d7-8955-08acf4a97756 -->

Part 1 made GraphQL and gRPC look like pure wins: fewer requests, fewer bytes. Every one of those wins is paid for somewhere else, usually by the server, the cache or the team. Choosing a style is choosing who pays.

Most real systems use more than one: REST for the public API, gRPC between internal services, maybe GraphQL for a complex app. Here we go through the costs one at a time, then you choose for four Mama Put jobs.

## Where we stopped
<!-- bite: 2dc08c9f-5817-4006-9f3a-eee78b9634be -->

`wire/` can encode a protobuf message by hand, and you've seen the three shapes. Now we look at what happens *behind* the GraphQL query that made one request look so tidy.

## Think of it like this
<!-- bite: 9c17a29c-9f03-4a02-9833-9f95580277fb -->

The GraphQL counter took your whole list at once, which felt quick. But behind the counter, the attendant runs to the store room separately for every single item: suya, run; jollof, run; puff-puff, run. Twenty dishes, twenty runs. A smart attendant reads the whole list first and makes one trip with a basket.

**Where the picture stops working.** In code, the "attendant" is many small resolver functions that don't know about each other, so none of them can see the whole list. You have to add something (a batch loader) that collects their requests for them.

## Terms used in API costs
<!-- bite: 268615e5-a857-4873-8643-d75f516d1037 -->

1. **Resolver**: This is the function a GraphQL server runs to get one field's value, such as a dish's vendor.
2. **N+1 problem**: This is one query for a list (1) followed by one more query for each item in it (N), when one or two queries could have fetched everything.
3. **Batch loader**: This is a helper (the common one is called DataLoader) that collects all the lookups made in one moment and sends them as one query.
4. **HTTP caching**: This is browsers, proxies and CDNs keeping a copy of a `GET` response, keyed by its URL, using headers like `Cache-Control` and `ETag`.
5. **Breaking change**: This is a change that makes existing clients fail, such as removing a field or renaming it.
6. **Query cost limit**: This is a GraphQL server refusing a query that is too deep or would fetch too much.

## Cost 1: the N+1 problem
<!-- bite: 8df228d8-1044-4757-945f-1cd5b2eca7bb -->

The query `{ branch { menu { name vendor { name } } } }` runs a resolver for `menu` (one database query: 20 dishes), then the `vendor` resolver once **per dish**: 20 more queries. 21 in all, for one screen.

![Database queries for one GraphQL menu of 20 dishes with their vendors: 21 with naive resolvers, 2 with a batch loader](../../images/bn-n-plus-one.svg)

REST has the same problem if you write the loop yourself, but there you can see it in your code. In GraphQL it's hidden: the client wrote one nice query, and the server quietly does 21. The fix is a batch loader: every `vendor` resolver calls `load(id)`, the loader waits until they've all asked (the end of the current tick), and sends **one** `WHERE id = ANY(...)` query.

## Step 1: watch 21 become 2
<!-- bite: 392f4b3e-e7e7-4bd7-a130-dc92b58828dd -->

In `wire/`, create `batch-loader.ts`:

```ts
// Collects every load() made in the same tick, then fetches them all in ONE call.
export class BatchLoader<K, V> {
  private waiting: { key: K; resolve: (v: V) => void; reject: (e: unknown) => void }[] = [];
  private fetchMany: (keys: K[]) => Promise<V[]>;

  constructor(fetchMany: (keys: K[]) => Promise<V[]>) {
    this.fetchMany = fetchMany;
  }

  load(key: K): Promise<V> {
    return new Promise((resolve, reject) => {
      if (this.waiting.length === 0) queueMicrotask(() => this.flush());
      this.waiting.push({ key, resolve, reject });
    });
  }

  private async flush(): Promise<void> {
    const batch = this.waiting;
    this.waiting = [];
    const unique = [...new Set(batch.map((w) => w.key))];
    try {
      const values = await this.fetchMany(unique);
      const byKey = new Map(unique.map((k, i) => [k, values[i]]));
      for (const w of batch) w.resolve(byKey.get(w.key)!);
    } catch (e) {
      for (const w of batch) w.reject(e);
    }
  }
}
```

## Step 1: how the loader batches
<!-- bite: ae40270a-080b-49f9-8caf-2b4a1bec1540 -->

The trick is `queueMicrotask`. The first `load()` schedules a `flush` for "just after the current code finishes". All 20 resolvers run their `load()` before that, so `flush` sees the whole batch.

## Step 1: a database that counts its queries
<!-- bite: 7131a64f-f2e8-46c9-9c53-1a0a02621102 -->

In `menu.ts`, make a pretend database that counts its queries, and build the menu both ways:

```ts
import { BatchLoader } from "./batch-loader.ts";

type Dish = { id: number; name: string; vendorId: number };
type Vendor = { id: number; name: string };

// A pretend database that counts how many queries it is sent.
export class FakeDb {
  queries = 0;
  dishes: Dish[] = Array.from({ length: 20 }, (_, i) => ({ id: i + 1, name: `dish ${i + 1}`, vendorId: (i % 5) + 1 }));
  vendors: Vendor[] = Array.from({ length: 5 }, (_, i) => ({ id: i + 1, name: `vendor ${i + 1}` }));

  async allDishes(): Promise<Dish[]> { this.queries++; return this.dishes; }
  async vendor(id: number): Promise<Vendor> { this.queries++; return this.vendors.find((v) => v.id === id)!; }
  async vendorsByIds(ids: number[]): Promise<Vendor[]> {
    this.queries++; // SELECT ... WHERE id = ANY($1)
    return ids.map((id) => this.vendors.find((v) => v.id === id)!);
  }
}

// What a GraphQL server does for { dishes { name vendor { name } } } with plain resolvers.
export async function menuNaive(db: FakeDb) {
  const dishes = await db.allDishes();
  return Promise.all(dishes.map(async (d) => ({ name: d.name, vendor: (await db.vendor(d.vendorId)).name })));
}

export async function menuBatched(db: FakeDb) {
  const vendors = new BatchLoader((ids: number[]) => db.vendorsByIds(ids));
  const dishes = await db.allDishes();
  return Promise.all(dishes.map(async (d) => ({ name: d.name, vendor: (await vendors.load(d.vendorId)).name })));
}
```

## Step 1: count the queries
<!-- bite: 70b9517a-52af-4674-870f-1e45a7fe6c65 -->

Write a small script that runs both against a fresh `FakeDb` and prints `db.queries`. You should see 21, then 2.

**Done when** your script prints 21 for the naive menu and 2 for the batched one, and both menus are identical.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py rest-graphql-and-grpc-2/typescript` runs the tests and checks this page still shows the same code.

## Cost 2: caching
<!-- bite: fda544c4-6853-4ab4-be8b-db3f65edd054 -->

A REST `GET /branches/yaba/menu` is the same URL for everyone. The browser, a CDN in Lagos and your own reverse proxy can all keep a copy, and with `Cache-Control: max-age=60` most phones never reach your server at all.

GraphQL queries are usually `POST`s to one URL with the query in the body. HTTP caches don't cache `POST`, and even if they did, two clients asking for slightly different fields send different bodies. So GraphQL caching moves into the client (Apollo, Relay keep their own caches) and into your server (caching resolver results), and you write it yourself. Tools like persisted queries (send a hash of a known query by `GET`) bring some HTTP caching back.

gRPC is in the same position as GraphQL: HTTP/2 `POST`s, so caching is your code's job.

## Cost 3: security and load
<!-- bite: 54f9e89c-e9e8-40d6-ad51-418483f8b4d4 -->

A GraphQL client can write a query you never imagined: `{ branch { menu { vendor { dishes { vendor { dishes { ... } } } } } } }`. Nested ten deep, that's millions of rows from one request. A public GraphQL API needs **depth limits**, **query cost limits** and per-client rate limits that count cost, not requests. With REST, the set of possible requests is exactly the endpoints you wrote.

## Cost 4: changing the API later
<!-- bite: 4e30d0f5-63e4-4eff-9517-f5fc4deb2547 -->

Every API changes. The question is how you avoid breaking clients you don't control:

1. **REST**: add fields freely (clients ignore what they don't know). For a real break, publish a new version (`/v2/`) and keep `/v1/` running for a while. Versioning gets its own lesson in [[backend/03-api-engineering/index|API Engineering]].
2. **GraphQL**: no versions, by design. Add new fields, mark old ones `@deprecated`, and watch your logs until no client asks for them before removing them. You can see exactly which fields each client uses, which REST can't tell you.
3. **gRPC**: never reuse or change a field *number*; you can rename fields, since names don't travel. Old clients skip fields they don't know. Changing a field's type, or reusing a number, silently corrupts data.

## Cost 5: who can call it
<!-- bite: f44cb39d-a891-4127-a436-40307d9452d9 -->

REST works from anything that speaks HTTP: `curl`, a browser, a webhook from a payment provider. GraphQL works from anything that can `POST` JSON. gRPC needs generated code and HTTP/2 end to end, so browsers need gRPC-Web through a proxy, and partners need your `.proto` file and tooling.

## Choosing
<!-- bite: 655bfc43-2a90-4db9-a205-c01d14452077 -->

| | REST | GraphQL | gRPC |
|---|---|---|---|
| Best for | public APIs, simple resources, webhooks | apps with many screens pulling from many places | calls between your own services |
| Caching | HTTP caches, free | your own code | your own code |
| Requests per screen | often several | one | one per call |
| Payload | JSON text | JSON text, exactly the fields asked | binary, smallest |
| Browser support | yes | yes | needs gRPC-Web |
| Main risk | under- and over-fetching | N+1, expensive queries | contract changes |

A common Mama Put setup: REST for the public API and the payment provider's webhooks, gRPC between the orders service and the kitchen service, and maybe GraphQL as one API layer for the phone app if its screens get complicated.

## Step 2: choose for four jobs
<!-- bite: 50db2fd9-3e92-4bf6-8cb2-6074b87244ea -->

Write down a style for each, with one sentence why, then open the answers:

1. Paystack calls Mama Put to say a payment succeeded.
2. The orders service asks the kitchen service, 500 times a second, how long a dish takes.
3. A partner delivery company wants to read order statuses.
4. The phone app's home screen shows the menu, your last order, your rider's location and a promo, all at once.

<details><summary>One good set of answers</summary>

1. **REST.** Webhooks are plain HTTP `POST`s from someone else's servers; they won't speak your GraphQL or gRPC.
2. **gRPC.** Both ends are yours, the volume is high, and the strict contract catches mistakes at build time.
3. **REST.** Partners need something simple and well documented; you can cache it and version it.
4. **GraphQL**, or a REST endpoint built for that one screen (sometimes called a backend-for-frontend). One request matters on a slow phone network. Use a batch loader.

</details>

**Done when** you've written a choice and a reason for each of the four, and can say which cost you're accepting in each.

## Check your understanding
<!-- bite: fc91b36f-d97b-4983-9c83-5bbc6e441420 -->

Try each one before you open the answer.

1. <!-- q: exact id="5b612a30" answer="51" -->
   A GraphQL query lists 50 orders, and each order's `customer` field has its own resolver that runs one database query. With no batch loader, how many database queries does the request make?

   <details><summary>Answer</summary>

   51: one for the list of orders, then one per order for its customer. A batch loader makes it 2.

   </details>

2. <!-- q: mcq id="89ce6e01" -->
   Why can't a CDN cache most GraphQL responses the way it caches REST ones?

   - [ ] GraphQL responses aren't JSON
   - [x] queries are usually `POST`s to one URL, with the query in the body
   - [ ] GraphQL needs HTTP/3
   - [ ] GraphQL responses are encrypted twice

   <details><summary>Answer</summary>

   HTTP caches key on the URL and only cache safe methods like `GET`. Every GraphQL query is a `POST` to `/graphql`, so to the cache they all look alike and uncacheable.

   </details>

3. <!-- q: mcq id="dd042d58" -->
   In a `.proto` file, which change breaks existing clients?

   - [ ] renaming a field but keeping its number
   - [ ] adding a new field with a new number
   - [x] giving an old field's number to a new field of a different type
   - [ ] adding a new RPC method

   <details><summary>Answer</summary>

   Reusing a number. Old clients still read that number with the old type, so they get garbage. Names don't travel on the wire, so renaming is safe.

   </details>

4. <!-- q: gap id="42110b18" answers="depth|cost;rate" -->
   A public GraphQL API should refuse queries that nest too deep, with a query ___ limit, and should count each client's usage by cost in its ___ limiting.

   <details><summary>Answer</summary>

   Depth (or cost) limits, and rate limiting that counts query cost rather than requests.

   </details>

5. <!-- q: open id="a37311a3" -->
   A team wants to switch its public REST API to gRPC "because it's faster". Give two reasons that might be a bad idea.

   <details><summary>Answer</summary>

   Browsers can't call gRPC directly (they need gRPC-Web and a proxy); outside developers and webhook providers expect plain HTTP and JSON; HTTP caching of `GET`s, which may be saving more time than protobuf would, is lost; and every client would need generated code from the `.proto`. gRPC's speed matters most between your own services.

   </details>

## Before moving on
<!-- bite: 30a12cbc-e96d-4d79-86b8-20ce73cb879c -->

Every style so far is "the client asks, the server answers". The kitchen screen at Mama Put doesn't want to ask. It wants to be *told* the moment an order is paid. In [[backend/02-networking-and-protocols/10-real-time-1/index|Real-time 1]] we compare the four ways to push news to a client, and count what polling really costs.

## Related
<!-- bite: 2e11747c-450a-41a8-87ef-0281ec2fe456 -->

- [[backend/frameworks/express/06-other-ways-to-talk/051-graphql-1|Express: GraphQL]]: a full GraphQL API for Mama Put, with DataLoader.
- [[backend/frameworks/express/06-other-ways-to-talk/053-grpc-1|Express: gRPC]]: the kitchen service over gRPC.
- [[backend/interview/01-production-debugging|Production Debugging]]: finding N+1 queries in a live system.

## About this lesson
<!-- bite: 4a0939bb-f5f2-40bd-9d82-235edeabdaca -->

- **Level:** intermediate. Part 2 of 2 on API styles, in backend section 02.
- **Checked:** the lab counts 21 queries naive and 2 batched for the same 20-dish menu with identical answers; the picture's numbers are asserted by `scripts/diagrams/backend_networking.py`. The answers to Step 2 are reasonable defaults, not the only right ones: what matters is naming the cost.
