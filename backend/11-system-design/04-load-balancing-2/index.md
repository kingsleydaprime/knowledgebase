---
id: 63f85054-e382-457f-940c-fd6d81ea0219
---

# Load Balancing 2: Health Checks and Draining

**A load balancer has to notice when a backend dies and stop sending it requests, and a backend that's being stopped on purpose should first ask the balancer to stop sending, then finish what it has, so a deploy fails no requests.**

## What health checks and draining are
<!-- bite: 536492bb-937e-479a-b131-7b8d0fee9c52 -->

A dead backend isn't slow, it's gone. [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]]'s balancer would keep sending it every third request, and each one would fail with a `502`, for as long as nobody noticed.

A **health check** is the balancer asking each backend "are you all right?" on a timer, usually `GET /health`. A backend that fails a few checks in a row is taken out of the list; one that passes a few in a row is put back. That limits the damage to the time it takes to notice.

The other half is planned stops. Every deploy stops every backend. **Draining** means a backend that's about to stop first fails its health checks on purpose, waits for the balancer to take it out, then finishes the requests it already has before it exits. This lesson measures a dead backend with and without checks, and a deploy done by killing a backend against one done by draining it.

## Before you start
<!-- bite: 79e72de3-a96a-4a1e-bae8-cf228ee06801 -->

You should have finished [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]] and seen `SIGTERM` handling in [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]].

After this lesson you will be able to:

1. Add active health checks to a load balancer, with thresholds for taking a backend out and putting it back.
2. Work out how many requests fail before a dead backend is noticed.
3. Say when a balancer may retry a request on another backend, and when it must not.
4. Drain a backend so stopping it fails no requests.

## Where we stopped
<!-- bite: c0f82962-6564-4076-ad41-62e2c142b38e -->

`balancer.ts` chooses a backend by round robin or least connections and returns `502` when one can't be reached. Today it grows: it sends only to healthy backends, checks `/health` every 200 ms, and can retry a `GET`. We also replace the kitchen with `backend.ts`, which answers `/health` and can stop two ways: `kill()`, a crash, and `drain()`, a clean stop.

## Think of it like this
<!-- bite: 5a8113f4-e996-43d8-9936-54677b7ff67d -->

One of the three cooks goes home sick without telling anyone. The waiter keeps sending every third order to an empty kitchen, and every third customer gets nothing.

So the waiter now puts her head round each kitchen door every few minutes. If a kitchen is empty twice in a row, she stops sending orders there. A few customers are let down before she notices, and none after.

When a cook's shift ends, she doesn't just walk out with plates on the stove. She turns her sign to "closing", the waiter sees it and stops sending orders, she finishes the plates she has, and then she goes home. Nobody's order is lost.

**Where the picture stops working.** The waiter checks the door, not the food. A cook who's in the kitchen but burning everything still "passes". A health check only proves what it actually tests.

## Terms used in this lesson
<!-- bite: 7d692003-9d1f-4575-ada5-a1a80ba80076 -->

1. **Health check**: This is a request the load balancer makes to each backend on a timer to decide whether to send it traffic.
2. **Active and passive checks**: Active checks are the balancer's own timed requests. Passive checks watch real requests and count failures.
3. **Threshold**: This is how many checks in a row must fail before a backend is taken out, or pass before it's put back.
4. **Retry**: This is the balancer sending a request that failed to reach one backend to another one.
5. **Idempotent**: A request is idempotent when doing it twice has the same effect as doing it once. `GET` should be; `POST /orders` usually isn't.
6. **Draining**: This is a backend refusing new requests while it finishes the ones it already has, before it stops.

## Step 1: a backend that can stop two ways
<!-- bite: fe82dd19-a314-4927-a328-ce6a6de098d2 -->

Create `backend.ts`:

```ts
import { createServer } from "node:http";
import type { Socket } from "node:net";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A backend that takes `ms` for each request (many at once), answers GET /health, and can stop two ways.
export function backend(name: string, ms: number) {
  let draining = false;
  const sockets = new Set<Socket>();
  const server = createServer(async (req, res) => {
    if (req.url === "/health") {
      res.statusCode = draining ? 503 : 200;   // "don't send me new work", while still finishing what it has
      res.end();
      return;
    }
    await sleep(ms);
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify({ backend: name }));
  });
  server.on("connection", (s) => { sockets.add(s); s.on("close", () => sockets.delete(s)); });
  return {
    server,
    // A crash: every connection is cut at once, including requests half done.
    kill() {
      server.close();
      for (const s of sockets) s.destroy();
    },
    // A clean stop: fail health checks so the balancer stops sending new requests, wait long enough for it to
    // notice, then stop accepting connections and let the requests in flight finish.
    async drain(noticeMs: number) {
      draining = true;
      await sleep(noticeMs);
      await new Promise((ok) => server.close(ok));
    },
  };
}
```

This backend handles many requests at once, like a real Node server waiting on a database, so several can be in flight when it stops.

**Done when** `backend.ts` exists.

## Step 2: the balancer, with checks and retries
<!-- bite: 46549c82-fda5-44e8-a83b-d22a0cc88fe5 -->

Replace `balancer.ts`:

```ts
import { createServer, request, type IncomingMessage, type ServerResponse } from "node:http";

export type Backend = { url: URL; active: number; served: number; healthy: boolean; fails: number; oks: number };
export type Pick = (backends: Backend[]) => Backend;

export function roundRobin(): Pick {
  let next = 0;
  return (bs) => bs[next++ % bs.length];
}

export type Options = {
  checkEveryMs?: number;   // ask each backend for /health this often; no checks if left out
  failsToRemove?: number;  // failed checks in a row before a backend is taken out (default 2)
  oksToReturn?: number;    // passed checks in a row before it's put back (default 2)
  retry?: boolean;         // if a GET can't reach its backend, try another one once
};

// Lesson 03's balancer, grown: it sends requests only to healthy backends, checks their health on a timer,
// and can retry a GET that couldn't reach its backend.
export function balancer(urls: string[], pick: Pick, o: Options = {}) {
  const backends: Backend[] = urls.map((u) => ({ url: new URL(u), active: 0, served: 0, healthy: true, fails: 0, oks: 0 }));

  function forward(req: IncomingMessage, res: ServerResponse, body: Buffer, tried: Set<Backend>) {
    const choices = backends.filter((b) => b.healthy && !tried.has(b));
    if (choices.length === 0) { res.statusCode = 503; res.end(); return; }
    const b = pick(choices);
    tried.add(b);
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
        answer.on("error", () => { done(); res.destroy(); });
      });
    upstream.on("error", () => {
      done();
      // Only a GET is retried, and only if nothing was sent back yet: a POST might have been done once already.
      if (o.retry && req.method === "GET" && !res.headersSent) forward(req, res, body, tried);
      else if (!res.headersSent) { res.statusCode = 502; res.end(); }
    });
    upstream.end(body);
  }

  const server = createServer(async (req, res) => {
    const chunks: Buffer[] = [];
    for await (const c of req) chunks.push(c);
    forward(req, res, Buffer.concat(chunks), new Set());
  });

  function result(b: Backend, ok: boolean) {
    if (ok) {
      b.fails = 0;
      b.oks++;
      if (!b.healthy && b.oks >= (o.oksToReturn ?? 2)) b.healthy = true;
    } else {
      b.oks = 0;
      b.fails++;
      if (b.healthy && b.fails >= (o.failsToRemove ?? 2)) b.healthy = false;
    }
  }
  function check(b: Backend) {
    const r = request({ host: b.url.hostname, port: b.url.port, path: "/health", agent: false, timeout: o.checkEveryMs },
      (a) => { a.resume(); result(b, a.statusCode === 200); });
    r.on("timeout", () => r.destroy());
    r.on("error", () => result(b, false));
    r.end();
  }
  const timer = o.checkEveryMs ? setInterval(() => backends.forEach(check), o.checkEveryMs) : undefined;

  return { server, backends, stop: () => { clearInterval(timer); server.close(); } };
}
```

1. **`forward`** only chooses among backends that are `healthy` and haven't been tried for this request.
2. **`check`** asks each backend for `/health` every `checkEveryMs`. No answer within that time counts as a failure.
3. **`result`** takes a backend out after `failsToRemove` failures in a row (2 here) and puts it back after `oksToReturn` passes (2). Needing two in a row stops one dropped packet from removing a healthy backend.
4. **`retry`** resends only a `GET`, and only if no answer has started coming back. A `POST /orders` that failed halfway might already have saved the order, and sending it again could charge the customer twice.

**Done when** `balancer.ts` has health checks and retries.

## Step 3: a dead backend, no checks
<!-- bite: a0100068-adcd-4d7b-93ba-2d8d7ec2fdcf -->

Start 3 backends at 20 ms behind round robin, kill one, and send 100 requests a second for 1.5 seconds. Work out how many will fail first.

<details><summary>What you should see</summary>

Exactly 50 of 150. Round robin sends every third request to the dead backend, for the whole run. The other two were idle a third of the time.

</details>

![A dead backend with no health checks: every third request goes to it and fails, for the whole run](../../images/bs-no-checks.svg)

**Done when** you've seen exactly a third fail.

## Step 4: with health checks
<!-- bite: e45799b3-6bf5-4600-904d-58025a9e1b24 -->

The same run with `checkEveryMs: 200`.

<details><summary>What you should see</summary>

About 10 to 15 failures, all in the first 400 to 600 ms, and none after. The balancer needed two failed checks, 200 ms apart, to take the backend out. Until then it kept getting every third request. The rule of thumb: requests lost ≈ (checks to remove × interval) × request rate ÷ backends.

</details>

![Health checks every 200 ms: the dead backend fails two checks and is taken out by about 400 ms; requests fail only until then](../../images/bs-checks.svg)

Shorter intervals notice sooner but cost more checks and remove backends that only paused. A common production setting is every 5 to 10 seconds with 2 or 3 failures to remove, so detection takes 10 to 30 seconds. At 100 requests a second, that's hundreds of failures, which is why the next step matters.

**Done when** failures stopped after 600 ms.

## Step 5: checks and a retry
<!-- bite: b1434931-a302-4a56-9656-108bf2bd655b -->

The same run with `retry: true`.

<details><summary>What you should see</summary>

0 failures. A `GET` that couldn't connect to the dead backend was sent to another one straight away. The customer's request took a few milliseconds longer and never saw the error.

</details>

**Done when** no request failed.

## Step 6: a deploy, killed and drained
<!-- bite: c2b33e7d-787e-4b85-a324-0cf68ada6410 -->

Use 300 ms requests so several are in flight at once. At 500 ms, stop one backend: first with `kill()`, then with `drain(600)`. Retries are off.

<details><summary>What you should see</summary>

Killed: about 20 failures. Each request in flight on that backend was cut halfway, and requests kept arriving at it until two health checks failed. Drained: 0. `/health` started answering `503`, the balancer took it out within about 400 ms, and the backend kept serving everything already sent to it before it closed.

</details>

![A deploy at 500 ms: killing a backend cuts its in-flight requests and fails new ones until it's noticed; draining fails its health check first, finishes its work, then stops](../../images/bs-drain.svg)

In a real server, drain on `SIGTERM`, which is what Kubernetes, systemd and most platforms send before they stop a process:

```ts
process.on("SIGTERM", async () => {
  draining = true;                        // /health now answers 503
  await sleep(2 * checkEveryMs + 1000);   // long enough for every balancer to notice
  server.close(() => process.exit(0));    // stop accepting, finish what's in flight
});
```

The wait has to be longer than the balancer's time to notice, and the platform's kill timeout (Kubernetes' `terminationGracePeriodSeconds`, 30 seconds by default) longer still.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py load-balancing-2/typescript` runs the checks and checks this page still shows the same code. It needs no services.

**Done when** draining failed no requests.

## Step 7: your turn
<!-- bite: 857f55c2-f269-47aa-8b65-1fb8698d707c -->

On your own, without the lab: write a `/health` endpoint for Mama Put's real server, which needs PostgreSQL and Redis. Decide what it should check, and what it should not, and why.

<details><summary>What you should see</summary>

A useful split is two endpoints. A **liveness** check (`/health/live`) answers `200` if the process is running and its event loop isn't stuck; failing it means "restart me". A **readiness** check (`/health/ready`) also runs `SELECT 1` and a Redis `PING` with a short timeout, and answers `503` while draining; failing it means "don't send me traffic". Don't make liveness depend on the database: if PostgreSQL goes down, every backend fails at once, the platform restarts all of them, and they come back to the same dead database. Keep checks cheap, since they run every few seconds on every backend, and don't call other services from them.

</details>

**Done when** you have a readiness check and a liveness check, and a reason for each thing they test.

## Check your understanding
<!-- bite: 14c2720b-1245-49bc-bf98-1ebbbd9e4cf6 -->

Try each one before you open the answer.

1. <!-- q: exact id="71cc74be" answer="300" -->
   Health checks run every 5 seconds, and a backend is removed after 3 failures in a row. Mama Put gets 60 requests a second, shared by round robin over 3 backends. About how many requests fail after one backend dies, before it's removed?

   <details><summary>Answer</summary>

   It takes about 3 × 5 = 15 seconds to notice. In that time 15 × 60 = 900 requests arrive, and a third, 300, go to the dead backend.

   </details>

2. <!-- q: mcq id="03ee23bd" -->
   Which request may the load balancer safely retry on another backend after the first backend's connection was cut halfway?

   - [ ] `POST /orders`
   - [x] `GET /menu`
   - [ ] `POST /payments`
   - [ ] any request, as long as it hasn't timed out

   <details><summary>Answer</summary>

   A `GET` only reads. A cut `POST` might have saved the order or charged the card before the connection dropped, so sending it again could do it twice. It's safe to retry a `POST` only when it carries an idempotency key the server checks, as in [[backend/03-api-engineering/index|API Engineering]].

   </details>

3. <!-- q: mcq id="9c0e6af3" -->
   Why remove a backend after 2 failed checks in a row rather than after 1?

   - [ ] to save network traffic
   - [x] so one dropped packet or one slow moment doesn't take a healthy backend out
   - [ ] because the HTTP standard says so
   - [ ] so dead backends are found faster

   <details><summary>Answer</summary>

   Single failures happen to healthy backends. Requiring two in a row trades a little detection time for not flapping in and out.

   </details>

4. <!-- q: mcq id="35311c00" -->
   Every backend's `/health` runs `SELECT 1` on the database, and the platform restarts any backend that fails it. PostgreSQL goes down for a minute. What happens?

   - [ ] only the database is affected
   - [x] every backend fails its check at once and is restarted, again and again, and the site is down until all of them come back
   - [ ] the load balancer sends traffic to the healthiest backend
   - [ ] the checks pass because `SELECT 1` needs no table

   <details><summary>Answer</summary>

   A shared dependency in a restart check makes every backend fail together. Restarts don't fix the database, and when it returns, all backends are starting at once. Check the database in readiness (stop sending traffic), not liveness (restart me).

   </details>

5. <!-- q: open id="33bfff5e" -->
   Mama Put's deploys restart 4 backends one at a time. After each deploy, the error dashboard shows a short spike of `502`s. The backends exit as soon as they get `SIGTERM`. Explain the spike and how to remove it.

   <details><summary>Answer</summary>

   Each backend exits with requests still in flight, which are cut and become `502`s, and the balancer keeps sending it new requests until its health checks fail, which also fail. To remove it: on `SIGTERM`, start answering `503` on the readiness check, wait longer than the balancer needs to notice (2 checks plus a margin), then `server.close()` so new connections are refused and the requests in flight finish, then exit. Make sure the platform's kill timeout is longer than that whole wait. Retrying `GET`s at the balancer hides the rest.

   </details>

## Before moving on
<!-- bite: fd6a7b75-e7b2-40cf-9cc3-2e5527bae440 -->

Until now the balancer had a fixed list of backends written into it. When backends start and stop on their own, on new machines with new addresses, the list has to keep up. [[backend/11-system-design/05-service-discovery/index|Service Discovery]] has backends add themselves to a shared list with a heartbeat and has the balancer follow it.

## Related
<!-- bite: b115f723-d951-4a79-bf66-13770b1bfef8 -->

- [[backend/11-system-design/03-load-balancing-1/index|Load Balancing 1]]: choosing a backend.
- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: stopping a worker cleanly on `SIGTERM`.
- [[architecture/04-distributed-systems/14-failure-detection-and-membership|Failure Detection and Membership]]: why noticing a failure always takes time.

## About this lesson
<!-- bite: 5a0779ff-33e9-44fa-a95b-6f370e879964 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on load balancing, backend section 11.
- **Checked (once run):** the lab runs 3 backends behind `balancer.ts` with round robin, in one Node process, at 100 requests a second for 1.5 seconds, and asserts: with no health checks and one backend killed, exactly 50 of 150 fail; with checks every 200 ms (2 to remove), between 1 and 24 fail and none after 600 ms; with checks and a retry for `GET`, none fail; with 300 ms requests and a backend stopped at 500 ms, killing it fails at least one request and draining it for 600 ms fails none. "About 10 to 15" and "about 20" are worked out, not measured. Step 7 is the learner's own and isn't in the lab.
