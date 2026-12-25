---
id: 6025d5eb-330c-4ff6-8044-7d9da02270bd
---

# Load Balancing 1: Round Robin and Least Connections

**A load balancer is the one address customers call; it passes each request on to one of several copies of the server, and the rule it uses to choose decides whether one slow copy slows everyone down.**

## What a load balancer is
<!-- bite: ddcbca0c-d463-48fc-9f36-6dd0efb23477 -->

In [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]], the kernel shared connections between copies almost at random. That works on one machine. Copies on several machines need something in front of them: a **load balancer**, a server whose only job is to accept each request, choose a copy (a **backend**), forward the request, and pass the answer back.

How it chooses matters as soon as the backends differ. One machine is older, one copy is busy with a slow report, one is still warming up. **Round robin** takes them in turn, whatever they're doing. **Least connections** picks the one with the fewest requests in flight. This lesson writes a load balancer with both rules and puts it in front of two fast kitchens and a slow one.

## Before you start
<!-- bite: 20b7c8f9-e925-42ed-a598-b438e7a7d81f -->

You should have finished [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]], so the backends can be copied freely, and know p95 from [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]].

After this lesson you will be able to:

1. Explain what a layer 7 load balancer does with each request.
2. Write a load balancer with round robin and least connections.
3. Measure what each rule costs when one backend is slow.
4. Choose a rule for a given set of backends.

## Where we stopped
<!-- bite: 6b22f32a-4e8c-4b01-8c96-a15e5e1ae3b6 -->

`scale/` has copies sharing a port and state in Redis. Today we add `kitchen.ts`, a backend that answers one request at a time at a speed we set, and `balancer.ts`, a load balancer with two rules for choosing. The lab runs 9 customers placing 10 requests each, against kitchens that take 20, 20 and 200 ms.

## Think of it like this
<!-- bite: 954d52ac-c490-4ee3-b255-37e6f2177022 -->

Mama Put now has three cooks in three kitchens, and a waiter at the door. Two cooks take two minutes a plate; the third is new and takes twenty.

The first waiter hands out orders in turn: first kitchen, second, third, first again. A third of all orders go to the new cook, and a long line of customers stands at her door while the other two cooks have nothing to do.

The second waiter looks before handing out an order: "which kitchen has the fewest orders waiting?" The new cook's line is always longest, so she gets an order only when she's caught up. Nobody waits long.

**Where the picture stops working.** The waiter counts orders waiting, not cooking speed. A cook who's fast but has a long line looks the same as a slow cook with a long line. Usually that's exactly what you want.

## Terms used in this lesson
<!-- bite: 669e007d-e8a4-4fef-9c69-8a20d08d1088 -->

1. **Load balancer**: This is a server that accepts requests and passes each one on to one of several backends.
2. **Backend**: This is one copy of the server behind the load balancer. Some tools call it an upstream or a target.
3. **Layer 7 load balancer**: This is a load balancer that reads each HTTP request, so it can choose by path or header. A layer 4 one forwards TCP connections without reading them.
4. **Round robin**: This is choosing each backend in turn.
5. **Least connections**: This is choosing the backend with the fewest requests in flight.
6. **In flight**: A request is in flight from when it's sent to a backend until its answer has come back.

## Step 1: a kitchen that does one thing at a time
<!-- bite: a7f10058-5b09-4cab-914e-f2bbed506095 -->

Create `kitchen.ts`:

```ts
import { createServer } from "node:http";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A backend that answers one request at a time, taking `ms` for each, like a busy single process from lesson 01.
// Requests that arrive while it's busy wait in its line. `ms` is the only difference between a fast and a slow one.
export function kitchen(name: string, ms: number) {
  let line = Promise.resolve();
  return createServer((req, res) => {
    line = line.then(async () => {
      await sleep(ms);
      res.setHeader("content-type", "application/json");
      res.end(JSON.stringify({ kitchen: name }));
    });
  });
}
```

**Done when** `kitchen.ts` exists.

## Step 2: the load balancer
<!-- bite: cbd11ed4-45a3-4931-85b0-6c62e539b572 -->

Create `balancer.ts`:

```ts
import { createServer, request } from "node:http";

export type Backend = { url: URL; active: number; served: number };
export type Pick = (backends: Backend[]) => Backend;

// Each backend in turn, whatever it's doing.
export function roundRobin(): Pick {
  let next = 0;
  return (bs) => bs[next++ % bs.length];
}

// The backend with the fewest requests in flight right now. A slow backend holds its requests longer, so it
// has more in flight and is chosen less, without the balancer ever measuring its speed.
export function leastConnections(): Pick {
  return (bs) => bs.reduce((best, b) => (b.active < best.active ? b : best));
}

// A layer 7 load balancer: accept an HTTP request, choose a backend, forward the request to it, and copy its
// answer back. It counts what each backend has in flight and how many it has served.
export function balancer(urls: string[], pick: Pick) {
  const backends: Backend[] = urls.map((u) => ({ url: new URL(u), active: 0, served: 0 }));
  const server = createServer((req, res) => {
    const b = pick(backends);
    b.active++;
    b.served++;
    let finished = false;
    const done = () => { if (!finished) { finished = true; b.active--; } };
    const upstream = request(
      { host: b.url.hostname, port: b.url.port, path: req.url, method: req.method, headers: req.headers, agent: false },
      (answer) => {
        res.writeHead(answer.statusCode!, answer.headers);
        answer.pipe(res);
        answer.on("end", done);
      });
    upstream.on("error", () => { done(); res.statusCode = 502; res.end(); });
    req.pipe(upstream);
  });
  return { server, backends };
}
```

1. **`roundRobin`** keeps a counter and takes the next backend. It never looks at them.
2. **`leastConnections`** looks at `active`, the number in flight, and takes the smallest. On a tie, the first one wins.
3. **`balancer`** adds 1 to `active` when it sends a request and takes 1 away when the answer has been passed on. That count is all least connections needs.
4. A backend that can't be reached gets a `502 Bad Gateway`. [[backend/11-system-design/04-load-balancing-2/index|Lesson 04]] does better.

**Done when** `balancer.ts` exists.

## Step 3: round robin
<!-- bite: 2a67cba5-5e24-4a23-a7be-07ce9829c87d -->

Start kitchens at 20, 20 and 200 ms behind the balancer with `roundRobin`. Have 9 customers place 10 requests each, one after another. Before you run it, work out how long the slow kitchen alone needs for its share.

<details><summary>What you should see</summary>

Served 30, 30, 30, and about 6,100 ms in all. The slow kitchen's 30 requests take 30 × 200 = 6,000 ms one after another, and customers pile up in its line. The fast kitchens finish their 30 in about 600 ms and then sit idle. p95 should be over a second: most customers spend most of the run waiting at the slow kitchen.

</details>

![Round robin: each kitchen gets 30 requests; the fast two finish in about 600 ms and the slow one takes 6,000 ms, with customers queued at its door](../../images/bs-round-robin.svg)

**Done when** you've seen round robin take at least 6,000 ms.

## Step 4: least connections
<!-- bite: df8b7d3d-6174-471e-b408-acd580274d9c -->

The same kitchens and customers, with `leastConnections`.

<details><summary>What you should see</summary>

Something like 42, 42 and 6, and about 900 ms in all, several times faster. The slow kitchen keeps its one request in flight for 200 ms, so it has the most in flight, and gets a new one only when it's free. The fast kitchens do 50 a second each and the slow one 5, so 90 requests take about 90 ÷ 105 of a second. p95 should be about 200 ms: the worst a customer meets is one trip to the slow kitchen.

</details>

![Requests served and total time: round robin 30/30/30 in about 6,100 ms; least connections about 42/42/6 in about 900 ms](../../images/bs-lc-vs-rr.svg)

The balancer never measured any kitchen's speed. A slow backend holds its requests longer, so it has more in flight, so it's chosen less. That's why least connections is the default worth reaching for when backends can differ.

**Done when** least connections finished in under a third of round robin's time.

## Step 5: the other rules
<!-- bite: b73d9691-797a-4b5a-a279-106bc751ffea -->

Real load balancers (nginx, HAProxy, Envoy, AWS's Application Load Balancer) offer a few more. In nginx, the rule is one line in the `upstream` block:

```nginx
upstream mama_put {
    least_conn;                  # leave out for round robin
    server 10.0.0.11:3000;
    server 10.0.0.12:3000;
    server 10.0.0.13:3000 weight=2;   # a bigger machine gets twice the share
}
```

1. **Weighted**: a backend with weight 2 gets twice the share. Use it when machines differ in size, and you know by how much.
2. **Random of two**: pick two backends at random and send to the one with fewer in flight. Almost as good as least connections, and it works when many balancers can't share one count.
3. **Hash**: choose by a hash of the customer's IP or a cookie, so a customer always reaches the same backend. That's sticky sessions from [[backend/11-system-design/02-horizontal-scaling-2/index|lesson 02]], with the same problems.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py load-balancing-1/typescript` runs the checks and checks this page still shows the same code. It needs no services.

**Done when** you can say which rule you'd use for three identical copies, and which for two big machines and one small one.

## Step 6: your turn
<!-- bite: deb43b83-f135-45fe-80eb-e80d294fee53 -->

On your own, without the lab: add `random of two` to `balancer.ts` as a third `Pick`, run it against the same kitchens, and compare its total time and how much the slow kitchen got with the other two rules.

<details><summary>What you should see</summary>

`(bs) => { const a = bs[Math.floor(Math.random() * bs.length)], b = bs[Math.floor(Math.random() * bs.length)]; return a.active <= b.active ? a : b; }`. It should land close to least connections, a little behind it: about 1,000 ms, with the slow kitchen getting a few more. It only compares two at a time, so sometimes it compares the two fast kitchens and never sees the slow one at all, which is fine. Run it a few times; random rules vary between runs.

</details>

**Done when** you have all three rules' times side by side.

## Check your understanding
<!-- bite: 45ddc818-602c-4c98-aa83-d5101c619834 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1dc5a5f0" -->
   Three backends sit behind round robin. One starts answering in 2 seconds instead of 50 ms because its disk is failing. What do customers notice?

   - [ ] nothing: round robin avoids slow backends
   - [x] about a third of requests are slow, and the queue at that backend keeps growing
   - [ ] every request fails
   - [ ] only the first request is slow

   <details><summary>Answer</summary>

   Round robin keeps sending it every third request, whatever it's doing. Its line grows while the other two are idle. Least connections would send it far less, and [[backend/11-system-design/04-load-balancing-2/index|lesson 04]]'s health checks would take it out.

   </details>

2. <!-- q: exact id="d9a07701" answer="6000" -->
   Round robin shares 90 requests over three backends that each handle one at a time. The slowest takes 200 ms a request. At least how many milliseconds does the run take?

   <details><summary>Answer</summary>

   Each gets 30, and the slow one does its 30 one after another: 30 × 200 = 6,000 ms. The run can't finish before its last request does.

   </details>

3. <!-- q: mcq id="64b41eb5" -->
   How does least connections learn that a backend is slow?

   - [ ] it measures each backend's response time
   - [ ] the backend reports its CPU use
   - [x] it doesn't: a slow backend holds its requests longer, so it has more in flight and is chosen less
   - [ ] an operator sets a weight

   <details><summary>Answer</summary>

   It only counts requests in flight. Slowness shows up as a higher count, so the rule adapts without measuring anything.

   </details>

4. <!-- q: mcq id="86c31d2c" -->
   Mama Put has two 8-core machines and one 2-core machine, all running the same server. Which setting fits best?

   - [ ] plain round robin
   - [x] weights in proportion to size, 4, 4 and 1, or least connections
   - [ ] hash by customer IP
   - [ ] send everything to the biggest machine

   <details><summary>Answer</summary>

   Round robin would give the small machine a third of the work. Weights say "this one is a quarter the size". Least connections gets there without being told, and also handles a machine that's slow for some other reason.

   </details>

5. <!-- q: open id="65db134c" -->
   Mama Put's backends handle two kinds of request: menu lookups at 5 ms and monthly reports at 3 seconds. Under least connections, one backend that's running two reports gets no menu lookups, while the others are flooded with them. Is that a problem? Explain, and suggest what you'd change.

   <details><summary>Answer</summary>

   Mostly it's least connections working as intended: the backend with long requests in flight is busy, so new work goes elsewhere. The trouble is that the two kinds compete for the same backends at all. A report holds a backend's CPU for 3 seconds, and menu lookups that land on it in that time are slow. Better: send `/reports` to a separate group of backends with a path rule at the layer 7 balancer, or move reports into a job as in section 10 and answer "your report is being prepared". Then the menu backends see only short, similar requests, which every rule handles well.

   </details>

## Before moving on
<!-- bite: e4ab3c3a-ae37-43ff-a580-8ffce3486681 -->

Least connections avoids a slow backend, but a backend that has died isn't slow, it's gone: every request sent to it fails with a `502`. [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]] adds health checks that take a dead backend out of the list, and draining, so a deploy that stops a backend fails no requests at all.

## Related
<!-- bite: 2517155d-1f7f-4b3b-b018-5a80f527cd06 -->

- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]]: health checks and draining.
- [[architecture/02-building-blocks/01-load-balancing-and-proxies/index|Load Balancing and Proxies]]: layer 4 and layer 7 balancers in more depth.
- [[backend/10-messaging-and-async/03-rabbitmq-1/index|RabbitMQ 1]]: prefetch, the same "send work to whoever is free" idea for queues.

## About this lesson
<!-- bite: bdc5b3c6-bf7a-4df3-971a-0de83d7225b4 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on load balancing, backend section 11.
- **Checked (once run):** the lab runs three kitchens that answer one request at a time in 20, 20 and 200 ms behind `balancer.ts`, in one Node process, with 9 customers placing 10 requests each one after another, and asserts: round robin serves exactly 30, 30, 30 and takes at least 6,000 ms; least connections gives the slow kitchen fewer than 15, finishes in under a third of round robin's time, and has a lower p95. "About 42/42/6 in 900 ms" and the p95s are worked out, not measured. Step 6 is the learner's own and isn't in the lab.
