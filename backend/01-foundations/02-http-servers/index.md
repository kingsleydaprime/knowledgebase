---
id: b424be67-591a-4c6d-9890-96ffe4ed9e65
---

# HTTP Servers

**An HTTP server is a program that waits for requests on a network port, reads each one, runs the code that matches it, and writes back an answer.**

## What an HTTP server is
<!-- bite: aba07219-fc7f-433a-aaf7-f9747f017e1e -->

Remember the checkout from [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]]? It was a function. Nobody outside your laptop could call it. An HTTP server is what turns functions like that into something the Mama Put app can reach over the internet.

Every backend framework, Express, NestJS, Django, Spring, Go's `net/http`, is doing the same few things underneath its own syntax. In this lesson we write those few things by hand with Node's built-in `http` module, so that when you open a framework's docs, they read as "the same thing, different names".

## Before you start
<!-- bite: 8dd4fbf9-4687-4b2d-b784-2259d781b798 -->

You should have finished [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]], and know what an HTTP request looks like: a method such as `GET`, a path such as `/orders/7`, headers, and sometimes a body. [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]] shows the bytes if you're curious, but you don't need it yet.

After this lesson you will be able to:

1. Describe what a server does with one request, from bytes to answer.
2. Write a router that matches method and path, and say when it answers 404 and when 405.
3. Read input from the three places it comes from: the path, the query string and the body.
4. Write middleware that hands on with `next()`, and predict what goes wrong when it's in the wrong order or forgets `next()`.

## Think of it like this
<!-- bite: ba185765-5edf-456e-b8cf-2eba7adad1e1 -->

A big office building has one front door and many departments. Every letter comes in the same door. The receptionist reads the envelope ("Orders department, room 7"), and walks it to the right room. On the way, it passes a security desk that checks the sender has a pass, and a clerk who writes it in the logbook.

The front door is the **server**. Reading the envelope and finding the room is **routing**. The desks on the way are **middleware**. The person in room 7 who actually answers is the **handler**.

**Where the analogy stops working.** A receptionist who can't find the room tells you so. A server with a bug in one desk can just... stop, holding your letter forever, and you'll find out only when you get tired of waiting. We'll make that happen on purpose in Step 5.

## Terms used in this lesson
<!-- bite: 7ec5c387-920b-4248-ae57-84123d777774 -->

1. **Port**: This is a number that picks out one program on a computer's network address. A server "listens" on a port, such as 8080.
2. **Route**: This is one pair of a method and a path pattern, joined to the code that answers it, such as `GET /orders/:id`.
3. **Router**: This is the code that looks at a request's method and path and finds the matching route.
4. **Handler**: This is the function that does the one job a route is for, such as listing Ada's orders.
5. **Path parameter**: This is a part of the path that changes from request to request, such as the `7` in `/orders/7`, matched by `:id` in the pattern.
6. **Query string**: This is the part of the address after a `?`, such as `?status=paid`, usually used to filter or sort.
7. **Middleware**: This is a function that runs for a request before the handler, does one job such as logging or checking who you are, and then hands the request on by calling `next()`.

## What a server does with one request
<!-- bite: 51595418-6740-43f8-a372-f623a2cd56dc -->

Every request goes down the same road:

1. Bytes arrive on a TCP connection.
2. They're parsed into a request: method, path, headers, body.
3. Middleware runs, one after another, in the order you set.
4. The router finds the handler for this method and path.
5. The handler does the work and produces an answer.
6. The answer is written back as bytes, on the same connection.

## Seeing the road
<!-- bite: 3a9bb1e6-3b01-4b06-960b-f33865f29821 -->

Here is that road as a picture, one box per step.

![What a web server does with one request: bytes arrive on a TCP connection, are parsed into method, path, headers and body, pass through middleware in order, the router picks a handler, the handler does the work, and the response is written back as bytes](../../images/bf-request-path.svg)

Node's `http` module does steps 1, 2 and 6 for us. Steps 3, 4 and 5 are ours to write, and they're what every framework gives you in its own words. Let's start with step 4, finding the code.

## Step 1: the router
<!-- bite: 4c8c4085-da7d-4347-8c5b-ef8a633bd1a3 -->

A router keeps a list of routes and, for each request, finds the one whose method and path pattern match. The pattern `/orders/:id` has a fixed part, `orders`, and a parameter, `:id`, which matches any one piece of the path.

Create `server/http.ts`. It's the whole server, the routes and the middleware, and the next three steps walk through it:

```ts
// A web server by hand on node:http: a router that matches method and path, the three places a handler's input
// comes from (the path, the query string, the body), and a chain of middleware in the Express style, where each one
// does its job and then calls next() to hand the request on.
import http from "node:http";

export type Req = {
  method: string;
  path: string;
  headers: http.IncomingHttpHeaders;
  params: Record<string, string>; // from the path: /orders/:id
  query: URLSearchParams; // from after the ?: /orders?status=paid
  body: unknown; // from the body, parsed as JSON
  customer?: string; // set by the auth middleware, if it runs
};
export type Send = (status: number, body: unknown, headers?: Record<string, string>) => void;
export type Handler = (req: Req, send: Send) => void;
export type Middleware = (req: Req, send: Send, next: () => void) => void;
export type Route = { method: string; template: string; handler: Handler };

// "/orders/:id" against "/orders/7" gives { id: "7" }; against "/orders" or "/menu/7" it gives null.
export function matchPath(template: string, path: string): Record<string, string> | null {
  const want = template.split("/");
  const got = path.split("/");
  if (want.length !== got.length) return null;
  const params: Record<string, string> = {};
  for (let i = 0; i < want.length; i++) {
    if (want[i].startsWith(":")) params[want[i].slice(1)] = decodeURIComponent(got[i]);
    else if (want[i] !== got[i]) return null;
  }
  return params;
}

export function startServer(routes: Route[], middleware: Middleware[] = []) {
  const server = http.createServer(async (raw, res) => {
    const send: Send = (status, body, headers = {}) => {
      res.writeHead(status, { "content-type": "application/json", ...headers }).end(JSON.stringify(body));
    };
    // Stage one: bytes into a request. node:http has already read the request line and headers; we read the body.
    const url = new URL(raw.url ?? "/", "http://localhost");
    let text = "";
    for await (const chunk of raw) text += chunk;
    let body: unknown;
    try {
      body = text ? JSON.parse(text) : undefined;
    } catch {
      return send(400, { error: "body is not JSON" });
    }
    const req: Req = { method: raw.method ?? "GET", path: url.pathname, headers: raw.headers, params: {}, query: url.searchParams, body };

    // The chain: middleware i runs, and its next() runs middleware i + 1. After the last one comes routing.
    const run = (i: number): void => {
      if (i < middleware.length) return middleware[i](req, send, () => run(i + 1));
      const matches = routes.flatMap((r) => {
        const params = matchPath(r.template, req.path);
        return params ? [{ route: r, params }] : [];
      });
      if (matches.length === 0) return send(404, { error: "not found" });
      const hit = matches.find((m) => m.route.method === req.method);
      if (!hit) return send(405, { error: "method not allowed" }, { allow: matches.map((m) => m.route.method).join(", ") });
      req.params = hit.params;
      hit.route.handler(req, send);
    };
    run(0);
  });
  server.listen(0, "127.0.0.1");
  return {
    ready: new Promise<string>((resolve) => server.once("listening", () => resolve(`http://127.0.0.1:${(server.address() as { port: number }).port}`))),
    close: () => new Promise<void>((resolve) => {
      server.closeAllConnections();
      server.close(() => resolve());
    }),
  };
}

// ---------- Mama Put's first three routes, and three pieces of middleware. ----------

type Order = { id: number; customer: string; dish: string; plates: number; status: "pending" | "paid" };

export function mamaPutRoutes(): Route[] {
  const orders = new Map<number, Order>([
    [1, { id: 1, customer: "ada", dish: "jollof", plates: 2, status: "paid" }],
    [2, { id: 2, customer: "ada", dish: "egusi", plates: 1, status: "pending" }],
  ]);
  return [
    {
      method: "GET", template: "/orders", // the query string filters: /orders?status=paid
      handler: (req, send) => {
        const status = req.query.get("status");
        send(200, [...orders.values()].filter((o) => o.customer === req.customer && (!status || o.status === status)));
      },
    },
    {
      method: "GET", template: "/orders/:id", // the path names one order
      handler: (req, send) => {
        const order = orders.get(Number(req.params.id));
        if (!order || order.customer !== req.customer) return send(404, { error: "no such order" });
        send(200, order);
      },
    },
    {
      method: "POST", template: "/orders", // the body carries the new order
      handler: (req, send) => {
        const { dish, plates } = req.body as { dish: string; plates: number };
        const order: Order = { id: orders.size + 1, customer: req.customer!, dish, plates, status: "pending" };
        orders.set(order.id, order);
        send(201, order, { location: `/orders/${order.id}` });
      },
    },
  ];
}

// Writes one line per request, then hands on.
export const logger = (lines: string[]): Middleware => (req, _send, next) => {
  lines.push(`${req.method} ${req.path} customer=${req.customer}`);
  next();
};

// Answers 401 and stops the chain if there's no customer; otherwise records who it is and hands on.
export const auth: Middleware = (req, send, next) => {
  const customer = /^Bearer (\w+)$/.exec(req.headers.authorization ?? "")?.[1];
  if (!customer) return send(401, { error: "log in first" }); // no next(): the handler never runs
  req.customer = customer;
  next();
};

// A bug on purpose: it neither answers nor calls next(), so the request waits forever.
export const forgetful: Middleware = (req) => {
  req.headers["x-seen"] = "yes";
};
```

Look at `matchPath` first. It splits both strings on `/` and walks them together: a fixed piece must be equal, a `:name` piece matches anything and is saved. `/orders/:id` against `/orders/7` gives `{ id: "7" }`.

**Done when** `server/http.ts` exists.

## Step 2: 404 or 405?
<!-- bite: 0253a83e-c6a4-4bdf-8bf9-653c772b7562 -->

Now look at the end of `run`. It first finds every route whose *path* matches, then the one whose *method* matches too. Predict: Ada sends `DELETE /orders`, and Mama Put has `GET /orders` and `POST /orders` but no `DELETE`. Is that a 404?

<details><summary>What you should see</summary>

No: `405 Method Not Allowed`, with the header `Allow: GET, POST`. The path exists; only the method is wrong, and the `Allow` header tells the client what would work. `404 Not Found` is for a path nobody serves at all, like `/menu` here. Hand-written routers often get this wrong and answer 404 for both.

</details>

![A decision for DELETE /orders: is there any route with this path? If no, 404 Not Found. If yes, is there one with this method? If no, 405 Method Not Allowed with Allow GET, POST; if yes, run the handler](../../images/bf-404-405.svg)

**Done when** the test showed 404 for `/menu` and 405 with `Allow: GET, POST`.

## Step 3: three places input comes from
<!-- bite: e0f2c27b-f4ca-4f54-a530-49399a61616a -->

Mama Put's three routes each read a different part of the request:

1. `GET /orders/:id` reads the **path**: `req.params.id`.
2. `GET /orders?status=paid` reads the **query string**: `req.query.get("status")`.
3. `POST /orders` reads the **body**: `req.body.dish` and `req.body.plates`.

![The request GET /orders/7?status=paid split into the method, the fixed path, the path parameter id equal to 7, and the query string status=paid; below it, a body of dish jollof and plates 3 sent with POST](../../images/bf-three-inputs.svg)

## Reading from the wrong place
<!-- bite: 14569f5f-93d2-4770-8500-1d01b96447cd -->

Mixing them up is the most common early bug with a new framework: the client sends `status` in the query string, and the handler looks for it in the body, finds nothing, and lists every order. When a handler "ignores" a value, first check where it was sent and where you read it.

**Done when** the test read order 2 by path, the paid orders by query, and created order 3 from a body.

## Step 4: middleware, a chain of desks
<!-- bite: 7e738774-ffbd-485b-85d2-ff1a156e3dc6 -->

Some jobs belong to every request, not one route: logging, checking who you are, reading the body. Writing them in every handler would mean forty copies. **Middleware** runs them once, in front of the router.

Each middleware gets the request and a `next` function. It does its job, then either calls `next()` to hand on to the one after it, or answers by itself and stops the chain. Look at `auth`: no `Bearer` token means it answers 401 and never calls `next()`, so the router and handler never run. With a token, it sets `req.customer` and calls `next()`.

This is exactly Express's `app.use((req, res, next) => …)`. Django's middleware classes, NestJS's guards and Go's handler wrappers are the same idea in other clothes.

## Step 4: predict the log
<!-- bite: e142600d-75ce-4ca1-9530-631a28eda271 -->

Now, predict: the server has `[logger, auth]`, in that order. Ada sends a request with her token. What does the log line say?

<details><summary>What you should see</summary>

`GET /orders customer=undefined`. The logger ran first, before `auth` had set `req.customer`. Swap them to `[auth, logger]` and it says `customer=ada`. **Middleware order matters**: when a value "isn't there yet", check what runs before what.

</details>

![The same two middleware in two orders: logger then auth writes customer=undefined; auth then logger writes customer=ada](../../images/bf-middleware-order.svg)

**Done when** the test showed both log lines.

## Step 5: the request that never ends
<!-- bite: 0af7cc3d-fa06-4921-b052-b83e0c1c96e6 -->

`forgetful` is a bug on purpose: it does its job, then neither answers nor calls `next()`. Predict what Ada's app sees.

<details><summary>What you should see</summary>

Nothing at all. The request just waits, and the test gives up after half a second with a `TimeoutError`. Nothing crashed and nothing was logged, which makes it one of the most confusing bugs in a middleware framework. In Express, every middleware must either send a response or call `next()`; an `async` one that throws without passing the error on behaves the same way.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py http-servers/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all six tests pass.

## Common pitfalls
<!-- bite: 79789834-5659-4f01-ba86-7565f7d007f7 -->

1. **Forgetting `next()`** (or forgetting to answer) leaves the request hanging, with no error anywhere.
2. **Middleware in the wrong order** gives bugs that look unrelated to order: a value that's `undefined`, a body that's empty because the body reader runs after the code that needs it. Check the registration order first.
3. **Reading input from the wrong place**: a value sent in the query string, read from the body.
4. **Answering 404 for a wrong method.** It's 405, with an `Allow` header.

## One thing to keep in mind about handlers
<!-- bite: 95b65f67-4ac3-41c1-889b-6612622e6811 -->

Our server answers many requests at once, yet Node runs your JavaScript on one thread. That works because handlers spend most of their time *waiting* (for the database, for another service), and while one waits, Node serves another. A handler that doesn't wait but *computes* for a long time stalls every other request on that server. Other languages solve the same problem with many threads instead of one. [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models]] is all about that difference; for now, just remember: **don't do long, slow work inside a Node handler.**

## Check your understanding
<!-- bite: ec39850b-91b7-4ff9-8cdd-6cebeca0fe89 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7f2be4f8" -->
   A server has `GET /dishes` and `POST /dishes`, and nothing else. A client sends `PUT /dishes`. What should it get back?

   - [ ] 404 Not Found
   - [x] 405 Method Not Allowed, with `Allow: GET, POST`
   - [ ] 400 Bad Request
   - [ ] 200 with an empty body

   <details><summary>Answer</summary>

   The path is served, only not with `PUT`, so it's 405, and `Allow` says what would work.

   </details>

2. <!-- q: exact id="2b922c7f" answer="42" -->
   A route has the pattern `/riders/:riderId/trips/:tripId`. A request arrives for `/riders/9/trips/42`. What is `req.params.tripId`?

   <details><summary>Answer</summary>

   42. Each `:name` piece takes the matching piece of the path: `riderId` is 9, `tripId` is 42.

   </details>

3. <!-- q: gap id="0934c395" answers="path;query string|query;body" -->
   In `POST /shops/3/orders?notify=sms` with a JSON body `{"plates": 2}`, the shop's id comes from the ___, `notify` comes from the ___, and `plates` comes from the ___.

   <details><summary>Answer</summary>

   Path, query string, body.

   </details>

4. <!-- q: mcq id="f50693df" -->
   A server's middleware is `[bodyReader, logger, auth]`, where `auth` sets `req.customer` and `logger` writes `req.customer`. Every log line says `customer=undefined`, though logins work. What's the fix?

   - [ ] move `bodyReader` to the end
   - [x] put `auth` before `logger`
   - [ ] call `next()` twice in `logger`
   - [ ] remove `auth`

   <details><summary>Answer</summary>

   `logger` runs before `auth` has set the customer. Middleware runs in the order it's listed.

   </details>

5. <!-- q: open id="a4fd764a" -->
   A request to a new route never gets an answer: no error, no log, the client just times out. Nothing crashed. Name the most likely cause, and how you'd find which middleware it is.

   <details><summary>Answer</summary>

   A middleware that neither answers nor calls `next()`, such as one with a branch that returns early without responding, or an `async` one that throws and swallows the error. To find it, log as each middleware starts (or step through in a debugger): the last one that logs "in" without the next one starting is the culprit.

   </details>

## Your turn
<!-- bite: de6a3eb2-358d-4b2c-ad06-43377a3a6fc0 -->

On your own, without the lab: add `PATCH /orders/:id` to Mama Put, where Ada may change `plates` on her own pending order. Then add a `timing` middleware that writes how many milliseconds each request took.

<details><summary>What you should see</summary>

The route reads the id from `req.params`, finds the order, answers 404 if it's missing or not Ada's (the same as `GET`), and 409 if it's already paid. For `timing`, you'll hit a problem: with `next()` as a plain function, `timing` can note the start time, but `next()` returns before the handler has finished if the handler is `async`, so there's no clean place to stop the clock. One fix is to wrap `send` so it records the time when the answer is sent. The cleaner fix, an `await next()` that returns when everything inside has finished, is where the next lesson starts.

</details>

**Done when** `PATCH /orders/1` (paid) answers 409, and you can say why timing is awkward with this kind of `next()`.

## Before moving on
<!-- bite: 44e680bf-98e7-4d61-9291-2dfe5bb9b65a -->

You can describe what a server does with one request, write a router that tells 404 from 405, read input from the path, query string and body, and predict what middleware order does.

Our middleware can only act *before* the handler. Real frameworks let one piece of code act before **and** after it, which is how timing, error handling and response logging work. [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle 1]] shows that "onion", and the nine stages every request passes through.

## Related
<!-- bite: 9fc80518-fdc6-4ac9-8e49-4895b862d0a0 -->

- [[backend/02-networking-and-protocols/03-http-internals-1/index|HTTP Internals 1]]: the request as bytes on the wire, and a server written on raw TCP.
- [[backend/03-api-engineering/01-rest-resources-1/index|REST Resources 1]]: designing the routes themselves.
- [[backend/07-auth/index|07. Auth]]: what a real `auth` middleware checks.

## About this lesson
<!-- bite: b2447f17-6a7b-443a-8d83-e70c3013d075 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Backend section 01, lesson 2 of 9.
- **Checked (once run):** the lab asserts `matchPath` on four cases; order 2 read by path, paid orders by query string, order 3 created from a body with `Location: /orders/3`; 404 for `/menu` and 405 with `Allow: GET, POST`; no token stops the chain before the logger; `[logger, auth]` logs `customer=undefined` and `[auth, logger]` logs `customer=ada`; and a middleware that forgets `next()` leaves the request hanging until a 500 ms timeout.
- **History:** rewritten to the course standard on 2026-12-01 from the August 2026 note "HTTP Servers — Request Lifecycle, Routing, Middleware", with the lab added; its numbered lifecycle moved to The Request Lifecycle 1, and its event-loop paragraph to Runtime and Concurrency Models 2.
