---
id: 33e649f5-4515-41d1-a093-2254ec3635b5
---

# API Gateways: One Front Door

**An API gateway is the single address every client calls; it checks the login once, limits how fast each customer may call, sends each request to the service its path names, and can answer a whole screen in one call by calling several services itself.**

## What an API gateway is
<!-- bite: a1d1193d-2e35-4056-90bf-7c4c81a4e262 -->

After the split, Mama Put's app would have to know four addresses (orders, menu, payments, customers), send its login token to each, and make four round trips over a phone network to draw one screen. Every service would check tokens and limit rates on its own, each slightly differently.

An **API gateway** sits in front of them all. The app calls `api.mamaput.example` only. The gateway checks the token, counts the request against the customer's rate limit, and forwards it by path: `/menu/…` to the menu service, `/orders/…` to orders. Services sit on a private network that only the gateway can reach, and learn who the customer is from a header the gateway sets.

A gateway can also **aggregate**: answer `GET /app/my-order/512` by making the four calls from [[backend/12-microservices/02-service-boundaries-2/index|Service Boundaries 2]] itself, inside the data centre, and returning one answer. A gateway built for one kind of client, the phone app or the website, is called a **backend for frontend**. This lesson builds a gateway and tests each job.

## Before you start
<!-- bite: bdf44355-6a9f-4a4f-8771-fb18591f70b3 -->

You should have finished [[backend/12-microservices/07-sagas-2/index|Sagas 2]] and [[backend/12-microservices/02-service-boundaries-2/index|Service Boundaries 2]], and know tokens from [[backend/07-auth/01-authentication-1/index|Authentication Flows]].

After this lesson you will be able to:

1. Say what a gateway does that each service would otherwise do itself.
2. Route by path, and reject a bad login before any service is called.
3. Pass the customer's identity to services in a way a client can't forge.
4. Rate-limit per customer, and aggregate a screen's calls into one.

## Where we stopped
<!-- bite: 42e6cd4d-e828-4c0d-b66c-4231405c2bf6 -->

`page.ts` built the "my order" page from four services, called directly. Today `gateway.ts` puts a gateway in front of the same stand-in services from `fakes.ts`, with routes, token checks, a rate limit of 10 a second per customer, and an aggregated `/app/my-order/:id`.

## Think of it like this
<!-- bite: ec83c4af-9ea0-4d5e-bef5-9ff50f3ab19f -->

Mama Put's compound now has four stalls, and customers used to wander from one to the next, and each stall asked to see their loyalty card. Now there's one gate. The gatekeeper checks your card once, writes your name on a slip, and sends you to the right stall. Stalls only serve people with a gatekeeper's slip.

A customer who keeps rushing back to the gate ten times a second is told to wait. And a customer who asks "what's happening with my order?" doesn't have to visit four stalls: the gatekeeper sends runners to all four and tells her in one answer.

**Where the picture stops working.** If the gatekeeper is sick, nobody gets in. A gateway has to be run as several copies behind a load balancer, as in section 11, or it's the one thing that takes everything down.

## Terms used in this lesson
<!-- bite: 3afb3c80-7d5c-4fd4-979b-957a882ae522 -->

1. **API gateway**: This is a server that's the single entry point to many services, doing the work every request needs before passing it on.
2. **Edge**: This is the boundary between the public internet and your private network. The gateway sits on it.
3. **Identity header**: This is a header, here `x-customer-id`, that the gateway sets after checking the login, so services know who is calling.
4. **Aggregation**: This is the gateway answering one client request by calling several services and combining their answers.
5. **Backend for frontend (BFF)**: This is a gateway, or a layer behind it, shaped for one kind of client, such as the phone app.

## Step 1: the gateway
<!-- bite: 1b5889d3-f66f-4765-b14e-725266e21268 -->

Create `gateway.ts`:

```ts
import { createHmac, timingSafeEqual } from "node:crypto";
import { createServer, request, type IncomingMessage, type ServerResponse } from "node:http";

// A login token: "<customer id>.<signature>". Only the gateway and the login service know the secret.
export function sign(customer: string, secret: string) {
  return `${customer}.${createHmac("sha256", secret).update(customer).digest("base64url")}`;
}
function verify(token: string | undefined, secret: string): string | null {
  const [customer, sig] = (token ?? "").replace(/^Bearer /, "").split(".");
  if (!customer || !sig) return null;
  const good = Buffer.from(sign(customer, secret).split(".")[1]);
  const given = Buffer.from(sig);
  return good.length === given.length && timingSafeEqual(good, given) ? customer : null;
}

export type Options = {
  routes: Record<string, string>;   // path prefix -> service address, e.g. "/menu" -> "http://10.0.0.5:3000"
  secret: string;
  perSecond: number;                // requests a customer may make each second
  aggregate?: (path: string, customer: string, call: (url: string) => Promise<any>) => Promise<unknown> | null;
};

// The one front door. In order, for each request: check the login, count it against the customer's rate,
// then either answer it by calling several services (aggregate) or pass it to the one service its path names.
// Services trust the x-customer-id header because only the gateway can reach them and it always sets it.
export function gateway(o: Options) {
  const used = new Map<string, { second: number; n: number }>();
  const server = createServer(async (req: IncomingMessage, res: ServerResponse) => {
    const send = (status: number, body: unknown) => { res.statusCode = status; res.end(JSON.stringify(body)); };
    const customer = verify(req.headers.authorization, o.secret);
    if (!customer) return send(401, { error: "log in first" });

    const second = Math.floor(Date.now() / 1000);
    const u = used.get(customer);
    const n = u && u.second === second ? u.n + 1 : 1;
    used.set(customer, { second, n });
    if (n > o.perSecond) return send(429, { error: "slow down" });

    const call = async (url: string) => {
      const r = await fetch(url, { headers: { "x-customer-id": customer } });
      if (!r.ok) throw new Error(`${url} answered ${r.status}`);
      return r.json();
    };
    const combined = o.aggregate?.(req.url!, customer, call);
    if (combined) return combined.then((body) => send(200, body), () => send(502, { error: "a service failed" }));

    const prefix = Object.keys(o.routes).find((p) => req.url!.startsWith(p + "/"));
    if (!prefix) return send(404, { error: "no such route" });
    const target = new URL(req.url!.slice(prefix.length), o.routes[prefix]);
    const headers = { ...req.headers, "x-customer-id": customer };   // whatever the client sent is replaced
    delete headers.authorization;
    const up = request(target, { method: req.method, headers }, (a) => { res.writeHead(a.statusCode!, a.headers); a.pipe(res); });
    up.on("error", () => send(502, { error: "service unavailable" }));
    req.pipe(up);
  });
  return server;
}
```

1. **`verify`** checks the token's signature with a constant-time comparison, so an attacker can't learn the signature from how long a wrong guess takes.
2. **The rate limit** counts each customer's requests per second in memory. That's fine for one gateway; with several copies, keep the count in Redis, as in [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]].
3. **Routing** strips the prefix: `/menu/dishes/1` reaches the menu service as `/dishes/1`.
4. **The identity header** is always overwritten, and the token is removed, so services never handle tokens at all.

**Done when** `gateway.ts` exists.

## Step 2: routing
<!-- bite: 0ac32ae9-f444-49ac-be1f-0096f598a137 -->

Call `/menu/dishes/1` and `/kitchen/secret` through the gateway.

<details><summary>What you should see</summary>

Jollof from the menu service, and a `404` for the path no route names. Only routes listed in the gateway are reachable from outside, which makes it the place to see and control the whole public API.

</details>

![The gateway in front of four services: it checks the login, applies the rate limit and routes /orders, /menu, /payments and /customers to each service on the private network](../../images/bm-gateway.svg)

**Done when** an unknown path got 404.

## Step 3: the login, checked once
<!-- bite: 96fba4d5-ced0-4178-811b-c8d5fbda2030 -->

Send a request with a forged token and count the calls the services received. Then send customer 7's valid token with a header `x-customer-id: 99` and see what the service is told.

<details><summary>What you should see</summary>

The forged token gets `401`, and no service was called: bad requests stop at the door. With the valid token, the service sees customer `7`, not `99`: the gateway replaced the client's header. If it passed client headers through, anyone could be anyone. The other half of this is the network: services must be unreachable except through the gateway, or a client could skip it and set the header itself.

</details>

**Done when** the forged token was refused and the spoofed header replaced.

## Step 4: the rate limit
<!-- bite: 787bf462-a722-408f-98f5-867a5850d9ee -->

Send 20 requests at once as one customer, with a limit of 10 a second.

<details><summary>What you should see</summary>

10 answered, 10 refused with `429`. One place limits every service, so a client stuck in a retry loop, or someone scraping the menu, hits the gateway, not the database. A fixed one-second window is the simplest kind; a token bucket smooths bursts that straddle two seconds.

</details>

**Done when** exactly 10 were answered.

## Step 5: one call from the phone
<!-- bite: 951b985a-f7b2-4cab-9cd2-38a65f5a8127 -->

Draw "my order" from a phone with 100 ms of extra network time per request: first as four calls made by the app (the order, then the other three at once), then as one call to `/app/my-order/512`.

<details><summary>What you should see</summary>

Four calls: about 260 ms, two phone round trips plus the services. One aggregated call: about 140 ms, one phone round trip plus the same services called from inside the data centre, where each call is a few milliseconds of network instead of 100. The answers match. On a bad mobile network, round trips are the cost that matters most.

</details>

![The my-order screen from a phone: four calls cost two slow phone round trips, about 260 ms; one aggregated call costs one, about 140 ms, with the fan-out done next to the services](../../images/bm-aggregate.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py api-gateways/typescript` runs the checks and checks this page still shows the same code. It needs no services.

**Done when** the aggregated call was faster.

## Step 6: what not to put in the gateway
<!-- bite: d2af7cf0-dad9-4f26-bec1-820bd468e392 -->

A gateway is tempting to grow. Keep it to what every request needs: login, rate limits, routing, and aggregation shaped by screens. Business rules ("a customer can't order more than 5 plates", "this dish is half price on Fridays") belong in the services that own that data. A gateway that knows business rules becomes a service every team has to change and deploy for every feature, which is the shared monolith all over again, at the front.

Most teams don't write one: nginx, Envoy, Kong, or a cloud provider's API gateway do routing, TLS, rate limits and token checks from configuration. Aggregation for one app is often a small BFF service behind them.

**Done when** you can name one thing that belongs in the gateway and one that doesn't.

## Step 7: your turn
<!-- bite: a08da44f-742c-4e52-8fc7-de4fc874a239 -->

On your own, without the lab: the website and the phone app need different "my order" screens: the website shows the full menu description of each dish, and the app shows only names and a picture. Sketch how you'd serve both: one gateway with two aggregations, or two BFFs, and what each costs.

<details><summary>What you should see</summary>

Two BFFs: `app-bff` and `web-bff`, each owned by the team that builds that client, each with its own aggregated endpoints, behind the shared gateway that does login, limits and routing. Each client gets exactly what it needs in one call, and the app team can change its screen without touching the website's. The cost is two more services to run and some repeated fan-out code. One gateway with both aggregations is fine while it's small, but every client change then needs a gateway deploy, and the gateway grows into the thing Step 6 warns about. The usual rule: a BFF per client once there are separate teams for them.

</details>

**Done when** you've chosen, with a cost for each.

## Check your understanding
<!-- bite: 2415f415-8518-42b5-84a9-9e0abd371d8a -->

Try each one before you open the answer.

1. <!-- q: mcq id="dd194ebc" -->
   Why does the gateway overwrite `x-customer-id` instead of passing on whatever the client sent?

   - [ ] to save bandwidth
   - [x] otherwise any client could send another customer's id and services would believe it
   - [ ] services can't read client headers
   - [ ] HTTP requires it

   <details><summary>Answer</summary>

   Services trust that header because only the gateway sets it. Passing a client's version through would let anyone act as anyone.

   </details>

2. <!-- q: exact id="9431979e" answer="15" -->
   A gateway allows 15 requests per customer per second, in fixed one-second windows. A client sends 40 requests at once, all in the same second. How many are answered?

   <details><summary>Answer</summary>

   The first 15 in that window; the other 25 get `429`.

   </details>

3. <!-- q: mcq id="19f83e5c" -->
   A request with an invalid token reaches the gateway. Which services does it reach?

   - [x] none: the gateway answers `401` itself
   - [ ] only the service named in the path
   - [ ] all of them
   - [ ] the login service only

   <details><summary>Answer</summary>

   Checking the login at the edge means bad requests cost the services nothing, and no service has to get token checking right.

   </details>

4. <!-- q: mcq id="22905fb8" -->
   Mama Put runs one copy of its gateway. What's the risk?

   - [ ] none: gateways can't fail
   - [x] it's a single point of failure: when it's down or deploying, every service is unreachable
   - [ ] the services will be overloaded
   - [ ] the rate limit stops working

   <details><summary>Answer</summary>

   Everything goes through it. Run several copies behind a load balancer, keep shared state like rate counts in Redis, and drain on deploy, as in section 11.

   </details>

5. <!-- q: open id="9b5d8b92" -->
   A teammate adds to the gateway: "if the order total is over ₦50,000, require a second confirmation". Explain why that's in the wrong place, and where it should go.

   <details><summary>Answer</summary>

   It's a business rule about orders, and the orders service owns orders. In the gateway, it's invisible to anyone reading the orders code, it isn't applied to orders that arrive another way (an admin tool, a batch import, another service calling orders directly), and every change to it means a gateway deploy that risks every route. Put it in the orders service, which answers something like `409` with "needs confirmation" when the rule applies, and let the app show the confirmation. The gateway's job is what every request needs regardless of what it's for.

   </details>

## Before moving on
<!-- bite: 645b02a6-3aba-4836-b3c2-0e8ed43a9844 -->

Clients now reach every service through one front door that checks the login once, limits rates and can answer a whole screen in one call. But the phone app and the website want different screens, and one aggregated answer has to carry everything either might show. Step 7's sketch, a BFF per client, is the next lesson.

**Next:** [[backend/12-microservices/09-backends-for-frontends/index|Backends for Frontends]]: an app BFF and a web BFF behind this gateway, measured.

## Related
<!-- bite: ed8ad9a0-5747-4957-8852-ca214aee397c -->

- [[backend/12-microservices/02-service-boundaries-2/index|Service Boundaries 2]]: the calls a screen makes.
- [[architecture/03-architectural-patterns/04-microservices-patterns|Microservices Patterns]]: gateways, BFFs and sidecars.
- [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]]: rate limits shared between copies.

## About this lesson
<!-- bite: b2c1f91c-5537-43ab-9d40-287eacc466da -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 12.
- **Checked (once run):** the lab runs four stand-in services at 15 ms a call and the gateway in the test process, and asserts: `/menu/dishes/1` returns jollof and an unknown path returns `404`; a forged token gets `401` with no service calls; a client-sent `x-customer-id` of 99 reaches the service as customer 7; 20 requests at once with a limit of 10 a second get 10 answers and 10 `429`s; with 100 ms added per phone request, one aggregated call returns the same screen as four direct calls and is faster by more than 50 ms. "About 260 and 140 ms" are worked out, not measured. Step 7 is the learner's own and isn't in the lab.
