---
id: 67922217-94d9-4db5-9ed2-59a8960705e8
---

# Deployment Strategies 1: Recreate and Rolling

**A deployment strategy is the order in which you stop the old version of an app and start the new one, which decides whether customers see errors, a mix of versions, or nothing at all while you ship.**

## What a deployment strategy is
<!-- bite: 8db6d0c8-8927-423a-96ed-dce17299ffd6 -->

Mama Put's API runs as 3 instances behind a proxy. You've built v2. How do you swap v1 for v2 while customers are ordering lunch?

The simplest way stops all of v1 and starts v2. Nothing answers while v2 starts, so customers get errors for as long as it takes. Another way swaps one instance at a time: nobody gets an error, but for a while some customers are served by v1 and others by v2. Two more ways, blue-green and canary, come in the next two lessons.

Every strategy trades the same few things: errors during the deploy, how long old and new run side by side, how many servers you need at the busiest moment, and how fast you can go back. In this lesson you measure the first two strategies, **recreate** and **rolling**, on a small proxy with customers sending a request every 20 ms.

## Before you start
<!-- bite: 92a834c5-f032-45de-98b9-2a9e0e82f681 -->

You should know what a CD pipeline does from [[devops/05-ci-cd/09-cd-and-deployment|CD, Deployment Strategies and Releases]] and what a load balancer is from [[networking/index|Networking]]. The lab is TypeScript and needs only Node.

After this lesson you will be able to:

1. Say what a deployment strategy decides, and what each one trades.
2. Measure the errors a recreate deploy causes, and say why.
3. Explain how a rolling deploy avoids errors, and the mix of versions it causes.

## Think of it like this
<!-- bite: 2cd0943e-a34f-4d07-a36b-f29f6b5ad8dc -->

Mama Put's three cooks are changing to a new jollof recipe. With **recreate**, all three stop, wash the pots and start the new recipe together. For the half hour it takes, nobody is served. With **rolling**, one cook switches at a time while the other two keep serving. Nobody waits, but for a while one customer gets the old jollof and the next gets the new.

**Where the picture stops working.** Customers notice taste slowly. Software notices differences at once: if v2 sends a field v1's screens don't know, or saves data v1 can't read, a mixed rollout breaks things in ways recreate never would.

## Terms used in this lesson
<!-- bite: dea6d372-c163-4153-ab07-e3e8bff28ceb -->

1. **Instance**: This is one running copy of the app. Mama Put runs 3.
2. **Proxy**: This is the server in front of the instances, such as nginx, that sends each request to one of them.
3. **Boot time**: This is how long a new instance takes to start before it can answer. Here, 1 second.
4. **Recreate**: This is stopping every old instance, then starting the new ones.
5. **Rolling deploy**: This is replacing the instances one at a time, each new one in the proxy before the old one leaves.
6. **Mixed versions**: This is old and new answering at the same time during a deploy.

## Step 1: the proxy
<!-- bite: 7e26cf73-99a8-4337-8e88-0c607afbcc15 -->

The lab has three small helpers. `app.ts` starts an instance of Mama Put's API that answers with its version, after a boot time. `client.ts` is the customers: a request every 20 ms, keeping each answer (`v1`, `v2`, or `FAIL`). And `proxy.ts` stands in for nginx:

```ts
import { createServer, request } from "node:http";

export type Backend = { url: string; weight: number };
export type Proxy = ReturnType<typeof proxy>;

// A tiny load balancer, standing in for nginx in front of the app. `set` changes where new requests go, at once,
// as `nginx -s reload` does; requests already in flight finish where they started. Weighted round robin:
// with weights 9 and 1, every 10 requests send 9 to the first and 1 to the second.
export function proxy(initial: Backend[]) {
  let pool = initial;
  let turn = 0;
  const pick = () => {
    const total = pool.reduce((n, b) => n + b.weight, 0);
    let x = turn++ % total;
    for (const b of pool) { if (x < b.weight) return b; x -= b.weight; }
    return pool[0];
  };
  const server = createServer((req, res) => {
    const b = pick();
    const up = request(new URL(req.url!, b.url), { method: req.method, headers: req.headers }, (a) => {
      res.writeHead(a.statusCode!, a.headers);
      a.pipe(res);
    });
    up.on("error", () => { res.statusCode = 502; res.end("backend down"); });
    req.pipe(up);
  });
  return { server, set: (next: Backend[]) => { pool = next; turn = 0; } };
}
```

When an instance it picks is gone, the proxy answers `502`, and the customer sees `FAIL`.

**Done when** `proxy.ts` exists.

## Step 2: the two strategies
<!-- bite: 9ce51006-d448-4326-a8f5-a2b8dfdeeda5 -->

Create `strategies.ts`:

```ts
import { startApp, type App } from "./app.ts";
import type { Proxy } from "./proxy.ts";

const all = (apps: App[]) => apps.map((a) => ({ url: a.url, weight: 1 }));

// Recreate: stop every old instance, then start the new ones. Simple, and nothing answers in between.
export async function recreate(p: Proxy, old: App[], version: string, bootMs: number) {
  await Promise.all(old.map((a) => a.stop()));
  const next = await Promise.all(old.map(() => startApp(version, bootMs)));
  p.set(all(next));
  return next;
}

// Rolling: for each old instance, start a new one, put it in the proxy, take the old one out, then stop it.
// Never fewer instances answering than before, but old and new answer side by side until the last swap.
export async function rolling(p: Proxy, old: App[], version: string, bootMs: number) {
  let live = [...old];
  for (const o of old) {
    const n = await startApp(version, bootMs);
    live = [...live.filter((a) => a !== o), n];
    p.set(all(live));
    await o.stop();
  }
  return live;
}
```

The order of the lines is the whole strategy. Recreate stops first and starts second. Rolling starts first, swaps in the proxy, and stops last.

**Done when** `strategies.ts` exists.

## Step 3: recreate, under traffic
<!-- bite: fabcf5fe-fd92-422e-b37c-a79586b82f94 -->

With customers sending a request every 20 ms, run `recreate` from 3 instances of v1 to v2.

<details><summary>What you should see</summary>

About 50 requests fail (the test accepts 30–70), then every answer is `v2`. The old instances stopped, and the new ones took 1 second to boot. In that gap there was nothing to answer: 1,000 ms ÷ 20 ms = 50 requests. Real apps take 5 to 60 seconds to boot, so the gap is longer.

</details>

![Recreate: v1 stops, and nothing answers for the 1000 ms v2 takes to start](../../images/dp-recreate.svg)

**Done when** you've seen about 50 failures.

## Step 4: rolling, under traffic
<!-- bite: 72c266ef-30a2-43e4-8a7d-053f7e6ddb97 -->

Run `rolling` instead, the same way.

<details><summary>What you should see</summary>

None fail, and it takes about 3 seconds: 3 instances, each booted before its old one leaves. But after the first `v2` answer, some `v1` answers still arrive, for about 2 seconds. Customers clicking between pages can see the new version, then the old one, then the new. v1 and v2 must be able to run side by side: same database, same API shape, or a change in an order both understand.

</details>

![Rolling: one instance at a time, no failures, but v1 and v2 answer side by side for 2 s](../../images/dp-rolling.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py deployment-strategies-1/typescript` runs the checks and checks this page still shows the same code. It needs no services.

**Done when** none failed, and you've seen v1 after v2.

## Step 5: the same two on a VPS
<!-- bite: be2b335f-b1cb-40b1-8916-3a5697a1c7c8 -->

On a VPS with Docker Compose, recreate is the plain deploy most people start with:

```sh
docker compose pull app
docker compose up -d app        # stops the old container, starts the new: a gap while it boots
```

A rolling deploy on one server runs a second container beside the first, waits for it to be healthy, then removes the old one:

```sh
docker compose pull app
docker compose up -d --no-deps --scale app=2 --no-recreate app   # new container beside the old
sleep 20                                                          # better: poll its health check
docker compose up -d --no-deps --scale app=1 --no-recreate app   # remove one, back to 1
```

The proxy in front (nginx or Traefik) must send traffic only to healthy containers, or the rolling deploy has a gap too. On Kubernetes, a Deployment does a rolling update for you; [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]] measures it.

**Done when** you can say which of the two commands above causes the gap.

## Step 6: your turn
<!-- bite: 742fb120-f730-4945-9865-24abd1eec7ea -->

On your own, without the lab: Mama Put's admin dashboard is used by 4 staff, only during the day, and takes 30 seconds to boot. The public ordering API is used by thousands, all day. Pick recreate or rolling for each, and give the reason.

<details><summary>What you should see</summary>

The dashboard: recreate, after hours. 30 seconds of "unavailable" for 4 staff at 10 p.m. costs nothing, and you never have two versions of the admin tools touching the data at once. The ordering API: rolling (or one of the next two strategies). 30 seconds of errors at lunchtime would lose real orders. Rolling needs v1 and v2 to work side by side, so the API change must be one both versions can live with.

</details>

**Done when** you've picked for each, with a reason.

## Check your understanding
<!-- bite: 8b725077-e205-4e4f-a342-043adee2a944 -->

Try each one before you open the answer.

1. <!-- q: exact id="7f3a2c91" answer="150" -->
   A recreate deploy has a 3-second gap while the new version boots. Customers send 50 requests a second. About how many fail?

   <details><summary>Answer</summary>

   50 requests a second × 3 seconds = **150** requests with nothing to answer them.

   </details>

2. <!-- q: mcq id="2b8e6d04" -->
   Why does a rolling deploy cause no errors, when recreate does?

   - [ ] It boots faster
   - [x] Each new instance is in the proxy before an old one leaves, so there's always something to answer
   - [ ] It retries failed requests
   - [ ] It deploys at night

   <details><summary>Answer</summary>

   Rolling starts first and stops last; recreate stops first. The boot time is the same, but in a rolling deploy it happens beside instances that are still answering.

   </details>

3. <!-- q: mcq id="c51d9a7e" -->
   v2 renames the `price` field in the API to `amount`, and the app reads whichever version answers. What goes wrong during a rolling deploy?

   - [ ] Nothing: rolling has no errors
   - [x] For a while, some answers have `price` and some `amount`, and screens built for one break on the other
   - [ ] The proxy refuses v2
   - [ ] The deploy stops halfway

   <details><summary>Answer</summary>

   Rolling means mixed versions. A change both versions can't live with must be split: first add `amount` beside `price`, then move the clients, then remove `price`.

   </details>

4. <!-- q: exact id="e9047b3a" answer="5" -->
   A rolling deploy replaces 4 instances one at a time, starting each new one beside the old ones. How many instances are running at the busiest moment?

   <details><summary>Answer</summary>

   The 4 old ones plus the 1 new one: **5**.

   </details>

## Before moving on
<!-- bite: eab97115-cda1-4b25-a3da-30789e972b90 -->

Recreate stops first, so customers get errors for the whole boot time. Rolling starts first, so nobody gets errors, but v1 and v2 answer side by side for most of the deploy, and going back means rolling again. The next strategy keeps v1 and v2 completely apart, switches every customer at once, and goes back in one step.

**Next:** [[devops/05-ci-cd/11-deployment-strategies-2/index|Deployment Strategies 2: Blue-Green]]: two whole copies and one switch.

---

## Related
<!-- bite: a2c17b91-89ac-4926-92d0-2572bfcd908f -->

- [[devops/05-ci-cd/09-cd-and-deployment|CD, Deployment Strategies and Releases]]: the pipeline that runs a deploy.
- [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]]: Kubernetes' rolling update, measured under traffic.
- [[devops/04-vps/vps-deployment-reference|VPS deployment reference]]: the server these commands run on.

## About this lesson
<!-- bite: 44374498-ebc6-41a5-a359-cd83ec6b27cf -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. DevOps CI/CD, part 1 of 3 on deployment strategies.
- **Checked (once run):** the lab runs 3 instances, the proxy and a customer every 20 ms in one process, and asserts: recreate with a 1-second boot fails 30–70 requests and ends on v2; rolling fails none, answers v1 after the first v2, takes 2.9–4 seconds and ends on v2. The 50 requests, the 3 seconds and the peaks of 3 and 4 instances are worked out and asserted by `scripts/diagrams/devops_deploy.py`.
