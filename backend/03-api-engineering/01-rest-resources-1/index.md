---
id: 8bdd4fe0-c34a-4e81-9546-2f86155fd2f7
---

# REST Resources 1: Nouns, Methods and Status Codes

**A REST resource is a thing your API holds, like an order, given its own URL, and changed only through HTTP's standard methods.**

## What a REST resource is
<!-- bite: 09f1008c-9746-41ca-bec3-d522b8a98e99 -->

In [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]] you saw REST from the outside: one URL, one `GET`, a menu comes back. Now you design one yourself.

A resource is a noun: an order, a dish, a branch. Each gets a URL. What you want done to it is said by the HTTP method, not by the URL. So it's `POST /orders`, never `POST /createOrder`. And the answer always says how it went, with a status code a program can read without opening the body.

That's the whole idea. The rest of this lesson is the small rules that make it work, and the Mama Put orders resource built with them.

## Before you start
<!-- bite: 22a24b6d-d0c4-457e-890c-e424ded92239 -->

You should have finished [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]] (methods, status lines and headers on the wire) and [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]].

After this lesson you will be able to:

1. Turn a feature ("customers place orders and pay for them") into resources and URLs.
2. Say which methods are safe and which are idempotent, and why retries depend on it.
3. Answer with the right status code: 200, 201 with `Location`, 404, and 405 with `Allow`.
4. Build an orders resource with only Node's `http` module.

## Where we stopped
<!-- bite: 72bf0634-e9da-4cdc-9f88-f52c438ce013 -->

Section 02 ended with a `wire/` folder: TCP, HTTP, TLS and WebSockets by hand. This section starts a new folder, `api/`, and grows one Mama Put orders API in it, lesson by lesson: this lesson the resource, then errors, versions, pages, limits and safe retries.

```bash
mkdir api && cd api
```

Each file is plain TypeScript run straight by Node 23.6 or later, no packages.

## Think of it like this
<!-- bite: e39d4f6b-a50f-4023-87fc-37052a78b211 -->

Mama Put keeps an order book. Every order gets its own numbered page. You can ask the cashier four kinds of thing: "show me the whole book", "show me page 7", "write a new page", "change what page 7 says". The cashier answers in a fixed way too: "here it is", "done, it's page 8", "there's no page 99", "we don't tear pages out".

The pages are resources, the page numbers are URLs, the four kinds of request are methods, and the fixed answers are status codes.

**Where the picture stops working.** The cashier is a person who can guess what you meant. A program can't. Caches, proxies and retrying clients act on the method and the status code alone, so if you say `GET` but change something, or say `200` when it failed, they'll do the wrong thing without ever reading your body.

## Terms used in REST resources
<!-- bite: 7766828f-cb24-4c4f-aa33-5873a1ab31c0 -->

1. **Resource**: This is one kind of thing your API holds, such as orders, with its own URL.
2. **Collection**: This is the URL for all of them, such as `/orders`. You list it and you add to it.
3. **Item**: This is the URL for one of them, such as `/orders/7`. You read it and change it.
4. **Safe method**: This is a method that promises to change nothing on the server. `GET` is safe.
5. **Idempotent method**: This is a method where sending the same request twice has the same effect as sending it once. `GET`, `PUT` and `DELETE` are idempotent; `POST` isn't.
6. **Status code**: This is the three-digit number at the start of every response. 2xx means it worked, 4xx means the client asked wrongly, 5xx means the server failed.
7. **`Location` header**: This is the header a `201 Created` response uses to say where the new thing lives.
8. **`Allow` header**: This is the header a `405 Method Not Allowed` response uses to list the methods that URL does accept.

## From a feature to resources
<!-- bite: 27c4d4f7-0575-4dd0-9f7d-4158ee77b2a3 -->

The feature: customers place orders, pay, and sometimes cancel. Underline the nouns: **orders**. Paying and cancelling aren't new nouns; they change an order's status. So one resource, two URLs:

![The orders resource: the collection and one item, the methods each answers, and 405 with an Allow header for the rest](../../images/ba-resource-map.svg)

## Naming the URLs
<!-- bite: 742d0926-41e9-4d9b-82ed-ffefb2e8c357 -->

Three rules keep URLs readable:

1. **Plural nouns**: `/orders` and `/orders/7`, not `/order/7` or `/getOrder?id=7`.
2. **No verbs in the path**: paying is `PATCH /orders/7` with `{"status": "paid"}`, not `POST /orders/7/pay`. (When an action really isn't a change of state, like "resend the receipt", a verb sub-resource is fine. Use it rarely.)
3. **Nest one level at most**: `/branches/yaba/orders` reads well; `/branches/yaba/orders/7/items/2/extras` doesn't. Give deep things their own top-level URL.

## Methods and their promises
<!-- bite: 70c5bf75-4299-4bcb-a194-2ff330faef9c -->

Each method carries a promise that other programs rely on:

![Which HTTP methods are safe (change nothing) and idempotent (sending twice has the same effect as once)](../../images/ba-method-promises.svg)

Why it matters: a phone on a bad network sends `PUT /orders/7` and the reply never arrives. Because `PUT` is idempotent, the phone's HTTP library may send it again without asking you. With `POST /orders`, sending again makes a second order and a second plate of jollof. That's why `POST` needs extra care, which [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]] gives it.

And `GET` must stay safe. Browsers prefetch links, crawlers follow them, caches replay them. A `GET /orders/7/cancel` would be cancelled by a search engine.

## Status codes that say what happened
<!-- bite: 3a53a3e1-a20c-40bc-92ff-a73826e4a50d -->

The client's code reads the number first, so pick it carefully:

1. **200 OK**: here's what you asked for (or the changed thing).
2. **201 Created**: a new item exists, and `Location` says where.
3. **204 No Content**: it worked, and there's nothing to send back.
4. **404 Not Found**: no such resource, or no such item.
5. **405 Method Not Allowed**: this URL exists, but not for that method. `Allow` lists what works.

The errors that come from a bad body (400, 422) and from the order's state (409) are the next lesson.

## Creating an order, start to finish
<!-- bite: 697d4ee7-28da-4897-b7b9-0d16a7da9cdd -->

Put together, creating an order and reading it back looks like this:

![Creating an order: POST to the collection, 201 with a Location header, then GET that location](../../images/ba-create-then-read.svg)

## Step 1: the orders resource
<!-- bite: 56aabba9-8bbb-42ba-8ae7-49eaaa2457e6 -->

In `api/`, create `orders.ts`:

```ts
import http from "node:http";

type Order = { id: number; dish: string; plates: number; status: "pending" | "paid" | "cancelled" };

export function startApi(port = 8080) {
  const orders = new Map<number, Order>();
  let nextId = 1;

  const server = http.createServer(async (req, res) => {
    const send = (status: number, body?: unknown, headers: Record<string, string> = {}) => {
      if (body !== undefined) headers["Content-Type"] = "application/json";
      res.writeHead(status, headers).end(body === undefined ? undefined : JSON.stringify(body));
    };
    const parts = new URL(req.url ?? "/", "http://x").pathname.split("/").filter(Boolean);
    if (parts[0] !== "orders" || parts.length > 2) return send(404, { error: "no such resource" });

    if (parts.length === 1) { // the collection: /orders
      if (req.method === "GET") return send(200, [...orders.values()]);
      if (req.method === "POST") {
        const { dish, plates } = JSON.parse(await readBody(req));
        const order: Order = { id: nextId++, dish, plates, status: "pending" };
        orders.set(order.id, order);
        return send(201, order, { Location: `/orders/${order.id}` }); // where the new one lives
      }
      return send(405, { error: "method not allowed" }, { Allow: "GET, POST" });
    }

    const order = orders.get(Number(parts[1])); // one item: /orders/7
    if (!order) return send(404, { error: "no such order" });
    if (req.method === "GET") return send(200, order);
    if (req.method === "PATCH") {
      const { status } = JSON.parse(await readBody(req));
      order.status = status;
      return send(200, order);
    }
    // No DELETE: a cancelled order is still a record the kitchen and the accounts need.
    return send(405, { error: "method not allowed" }, { Allow: "GET, PATCH" });
  });

  server.listen(port);
  return { server, orders };
}

async function readBody(req: http.IncomingMessage): Promise<string> {
  let body = "";
  for await (const chunk of req) body += chunk;
  return body;
}

if (import.meta.main) startApi();
```

## Step 1: how it reads a request
<!-- bite: 833f4c11-b440-428d-b411-cdb8f98e362d -->

1. `parts` splits the path: `/orders/7` becomes `["orders", "7"]`. Anything not starting with `orders`, or deeper than two parts, is a 404.
2. One part means the collection: `GET` lists, `POST` creates and answers 201 with `Location`.
3. Two parts means one item: a missing id is a 404 before the method is even looked at.
4. Every other method gets 405 and an `Allow` list, so the client learns what it *can* do.

Notice there's no `DELETE`. Mama Put never destroys an order: a cancelled one is a `PATCH` to `"cancelled"`, and the kitchen and the accounts can still see it. Leaving a method out on purpose is a design decision, and 405 says so clearly.

## Step 2: predict, then run it
<!-- bite: f9ccafd7-41db-4d21-a451-87a6faf0c8f2 -->

Start it with `node orders.ts`, and in a second terminal, write down what you expect each command to print **before** you run it:

```bash
curl -i -X POST localhost:8080/orders -H 'Content-Type: application/json' -d '{"dish":"jollof","plates":2}'
curl -i localhost:8080/orders/1
curl -i -X PATCH localhost:8080/orders/1 -d '{"status":"paid"}'
curl -i -X DELETE localhost:8080/orders/1
curl -i localhost:8080/orders/99
```

<details><summary>What you should see</summary>

1. `HTTP/1.1 201 Created`, `Location: /orders/1`, body `{"id":1,"dish":"jollof","plates":2,"status":"pending"}`.
2. `200 OK` and the same order.
3. `200 OK`, now with `"status":"paid"`.
4. `405 Method Not Allowed` and `Allow: GET, PATCH`.
5. `404 Not Found`.

</details>

**Done when** all five match, and you can say for each one which part of `orders.ts` produced it.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py rest-resources-1/typescript` runs the tests and checks this page still shows the same code.

## Step 3: break it on purpose
<!-- bite: 6b17e6d6-cdf0-4b6b-bdbc-e126515b9253 -->

Send a body that isn't JSON:

```bash
curl -i -X POST localhost:8080/orders -d '{dish: jollof'
```

Predict first. Then look at the terminal running the server.

<details><summary>What happens</summary>

`JSON.parse` throws inside the async handler, and nothing catches it. Since Node 15, an error nobody catches in a promise stops the whole process: the server terminal prints a `SyntaxError` and you're back at the prompt. `curl` gets `Empty reply from server`, and so does every other customer, because the server is gone. One bad request took Mama Put down.

Restart it and try `-d '{"dish":"","plates":-3}'`: it's happily stored as an order. Both are fixed in the next lesson.

</details>

**Done when** you've seen both failures and written one sentence on what the client *should* have been told in each case.

## Check your understanding
<!-- bite: 5389f569-9c4f-47d8-af67-0148a67a39ef -->

Try each one before you open the answer.

1. <!-- q: mcq id="c41e7a02" -->
   A customer's phone sends `POST /orders`, and the reply is lost on a bad network. The phone sends it again. What happens with the `orders.ts` from this lesson?

   - [ ] nothing, because POST is idempotent
   - [x] a second order is created
   - [ ] the server answers 409 Conflict
   - [ ] the second request is ignored because it has the same body

   <details><summary>Answer</summary>

   A second order. `POST` isn't idempotent, and nothing in `orders.ts` recognises a repeat. Idempotency keys fix this, in a later lesson of this section.

   </details>

2. <!-- q: mcq id="5e0d93b8" -->
   Which URL and method best fit "mark order 12 as paid"?

   - [ ] `POST /payOrder?id=12`
   - [ ] `GET /orders/12/pay`
   - [x] `PATCH /orders/12` with `{"status":"paid"}`
   - [ ] `DELETE /orders/12`

   <details><summary>Answer</summary>

   `PATCH /orders/12`. Paying changes the order's status, so it's a change to the order resource. A `GET` that pays would be triggered by any crawler or prefetch.

   </details>

3. <!-- q: exact id="a8f31c6d" answer="405" -->
   A client sends `PUT /orders` to a server that only allows `GET` and `POST` on the collection. What status code should it get?

   <details><summary>Answer</summary>

   405 Method Not Allowed, with `Allow: GET, POST` so the client knows what does work. Not 404: the URL exists.

   </details>

4. <!-- q: gap id="1d6b70e4" answers="201;Location" -->
   After a `POST` creates a new item, the server answers with status ___ and puts the new item's URL in the ___ header.

   <details><summary>Answer</summary>

   201 Created, and the `Location` header.

   </details>

5. <!-- q: open id="f0b2e957" -->
   Mama Put adds rider tracking: each order gets a rider, and riders report their position every few seconds. Name the resources and URLs you'd use, and the method for "rider reports a new position".

   <details><summary>Answer</summary>

   One good answer: `/riders` and `/riders/{id}` for riders; the order's rider as a field on the order (`"riderId": 4`) set with `PATCH /orders/{id}`; positions as `POST /riders/{id}/positions` (each report is a new record), with `GET /riders/{id}/positions?latest` or a `position` field on the rider for reading. What matters: nouns in the URLs, the change said by the method, nesting at most one level.

   </details>

## Before moving on
<!-- bite: a42c7617-7c26-4acc-82f1-275fe30301d8 -->

Step 3 showed `orders.ts` falling over on a bad body and storing nonsense without a word. A client that sends a wrong order deserves an answer it can act on: which field, and why. In [[backend/03-api-engineering/02-rest-resources-2/index|REST Resources 2]] every failure gets one shape, `application/problem+json`, and the right status: 400, 422, 404, 409 or 500.

## Related
<!-- bite: 552a4359-a7f6-4775-b159-80ec703cf024 -->

- [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1]]: REST next to the other two styles.
- [[backend/frameworks/express/02-the-core-backend/003-routing|Express: routing]] · [[backend/frameworks/net-http/02-the-core-backend/003-routing|net/http: routing]]: the same resource built in a framework.
- [[concepts/interview/01-apis-auth-and-practices|APIs, Auth and Practices]]: interview questions on REST semantics and safe and idempotent methods.

## About this lesson
<!-- bite: 6fd0d758-46bf-4dc3-bf46-4f85ce2cc9c0 -->

- **Level:** beginner to intermediate. Part 1 of 2 on REST resources, the first lesson of backend section 03, and the start of the `api/` folder.
- **Checked:** the lab creates, reads and patches an order and gets 201 with `Location`, 200, 404, and 405 with the right `Allow` for each URL; the pictures come from `scripts/diagrams/backend_api.py`. Method promises follow RFC 9110 (HTTP Semantics), sections 9.2.1 and 9.2.2.
