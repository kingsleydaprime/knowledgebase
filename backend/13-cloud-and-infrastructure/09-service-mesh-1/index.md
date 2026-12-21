---
id: b935d482-585c-4420-bc11-2688ec189fd4
---

# Service Mesh 1: What a Sidecar Takes Off Your Code

**A service mesh is a layer of small proxies, one beside every service, called sidecars, that carry all the calls between services; they retry, time out, encrypt and label those calls, so the services' own code doesn't have to.**

## What a service mesh is
<!-- bite: eb9e0705-27ec-4ccd-a817-119a08d1b9eb -->

Mama Put's orders service calls the menu service, and the menu service sometimes fails or goes slow. Who should retry, give up on slow calls, encrypt the traffic and give each request an id: every service, in its own code, or something beside them all?

So far it's been the code. The gateway checks tokens, the Express lessons add retries and request ids, and section 12's services each call `fetch` with their own care. Every service in every language has to get all of it right, the same way, and every change to a retry rule means changing and deploying every service.

A **service mesh** moves that work out of the code. Beside every service runs a **sidecar**, a small proxy in the same pod. The app calls its sidecar on `localhost`; the sidecar sends the call to the other service's sidecar, retrying, timing out, encrypting and labelling it on the way. A **control plane** tells every sidecar its settings. This part builds a tiny sidecar by hand to see exactly what it does; [[backend/13-cloud-and-infrastructure/10-service-mesh-2/index|part 2]] runs a real mesh, Linkerd, on the kind cluster.

## Before you start
<!-- bite: 4d3c7aa0-4ec6-44ce-9ffe-2cd86db0b85b -->

You should have finished [[backend/13-cloud-and-infrastructure/08-a-cloud-provider/index|A Cloud Provider]], and know pods from [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]] and the gateway from [[backend/12-microservices/08-api-gateways/index|API Gateways]].

After this part you will be able to:

1. Say what a sidecar and a control plane are, and what each does.
2. Build a sidecar that retries, times out and labels calls, with the app's code unchanged.
3. Say which requests are safe to retry, and what retries cost.
4. Say what moves out of the code into a mesh and what must stay in it.

## Where we stopped
<!-- bite: 2818cc9b-f855-454f-a146-5195276fdf2e -->

Section 12 split Mama Put into services, and section 13 put them in containers on Kubernetes and in the cloud. Today `sidecar.ts` sits between the orders app and a stand-in menu service from `menu.ts` that fails every 5th request it gets and answers `/slow` after 3 seconds.

![A sidecar beside each service: the orders app calls its sidecar on localhost, the sidecars talk to each other encrypted, and the control plane sends every sidecar its settings and certificates](../../images/bk-sidecar.svg)

## Think of it like this
<!-- bite: 0a96463b-57c2-4a61-aa78-6ecb86587292 -->

Every Mama Put stall used to send its own boy to the market: each one haggled differently, some came back empty-handed when a trader was out of stock, and nobody wrote down who bought what. Now each stall has a dispatch rider waiting at its door. The stall hands over a list; the rider knows to try a second trader if the first is out, to give up after ten minutes, to lock the delivery box, and to write a number on every receipt. One office tells all the riders the rules.

The stalls are the services, the riders are sidecars, and the office is the control plane. The stalls just cook.

**Where the picture stops working.** A rider can safely ask a second trader for pepper, but must never pay twice for the same order. A sidecar can retry a read, but not a request that changes something, unless the service makes it safe to repeat.

## Terms used in this part
<!-- bite: d4f79f71-2c1d-48c6-b604-32cd86301062 -->

1. **Service mesh**: This is the set of sidecars plus the control plane that manages them.
2. **Sidecar**: This is a proxy running beside one service, in the same pod, that every call in and out of the service passes through.
3. **Control plane**: This is the part of the mesh that sends every sidecar its settings and certificates. The sidecars themselves are the **data plane**.
4. **Retry**: This is sending a failed request again. Only safe for **idempotent** requests: ones that do the same thing however many times they're sent, such as a `GET`.
5. **Timeout**: This is giving up on one try after a set time.
6. **mTLS (mutual TLS)**: This is encryption where both ends prove who they are with a certificate, so a service knows which service is calling it.

## Step 1: the sidecar
<!-- bite: 3a3b681b-6d9a-4ebd-8f79-e6a7ae0335dd -->

Create `sidecar.ts`:

```ts
import { createServer, type IncomingMessage } from "node:http";
import { randomUUID } from "node:crypto";

export type Options = {
  target: string;     // the service this sidecar sends to, e.g. "http://menu:3000"
  retries: number;    // extra tries for a GET or HEAD that fails
  timeoutMs: number;  // give up on one try after this long
};

// A tiny sidecar. The app sends its calls here instead of straight to the service. The sidecar retries
// safe requests that fail, cuts off slow ones and gives each request an id, so the app's code does none of it.
export function sidecar(o: Options) {
  const stats = { requests: 0, retried: 0, failed: 0 };
  const server = createServer(async (req, res) => {
    stats.requests++;
    const safe = req.method === "GET" || req.method === "HEAD";   // only these are safe to send twice
    const body = safe ? undefined : await read(req);
    const id = String(req.headers["x-request-id"] ?? randomUUID());
    const headers: Record<string, string> = { "x-request-id": id };
    if (req.headers["content-type"]) headers["content-type"] = String(req.headers["content-type"]);
    for (let attempt = 0; ; attempt++) {
      const last = !safe || attempt === o.retries;
      try {
        const r = await fetch(o.target + req.url, { method: req.method, headers, body, signal: AbortSignal.timeout(o.timeoutMs) });
        if (r.status < 500 || last) {
          if (r.status >= 500) stats.failed++;
          res.writeHead(r.status, { "content-type": "application/json", "x-request-id": id });
          return res.end(Buffer.from(await r.arrayBuffer()));
        }
      } catch {   // timed out, or the service couldn't be reached
        if (last) {
          stats.failed++;
          res.writeHead(504, { "content-type": "application/json", "x-request-id": id });
          return res.end(JSON.stringify({ error: "the service was too slow or unreachable" }));
        }
      }
      stats.retried++;
    }
  });
  return { server, stats };
}

function read(req: IncomingMessage) {
  return new Promise<Buffer>((ok) => {
    const parts: Buffer[] = [];
    req.on("data", (c) => parts.push(c));
    req.on("end", () => ok(Buffer.concat(parts)));
  });
}
```

1. **Retries** happen only for `GET` and `HEAD`, and only on a `5xx` answer or no answer. A `4xx` is the caller's mistake; sending it again gets the same answer.
2. **The timeout** applies to each try, so with 1 retry the slowest a call can take is 2 × 500 = 1,000 ms.
3. **The request id** is kept if the app sent one, made up if not, and handed back to the app, so the logs of every service the call touches share one id.

**Done when** `sidecar.ts` exists.

## Step 2: straight to the menu
<!-- bite: 7c3cbc03-8702-475e-b9d6-29b1b5b510be -->

Make 100 `GET` calls from the orders app's plain `fetch` straight to the menu service, no sidecar.

<details><summary>What you should see</summary>

20 of 100 fail: every 5th request the menu service gets is a `503`, and the app's code does nothing about it.

</details>

**Done when** you've seen 20 failures.

## Step 3: through a sidecar that retries once
<!-- bite: a448f2cb-7515-4540-9674-5193c6b93517 -->

Point the same 100 calls at a sidecar with `retries: 1`. Only the address in the app changes; its code doesn't.

<details><summary>What you should see</summary>

None of the 100 fail. The sidecar retried 24 times, and every retry worked, so the menu service saw 124 requests instead of 100: 24% more load. That's the price of retries. If the menu is failing because it's overloaded, retries make it worse, which is why a mesh caps retries with a **budget**, such as "retries may add at most 20% to the traffic".

</details>

![100 GET calls to a menu service that fails every 5th request: 20 fail with no sidecar, 0 fail with a sidecar retrying once, and the menu sees 124 requests](../../images/bk-mesh-retries.svg)

**Done when** none failed, and you can say what the extra 24 requests cost.

## Step 4: a POST is never retried
<!-- bite: 712d1ef0-24a6-4b66-9c63-5c70281fd112 -->

Send 100 `POST`s to place orders through the same sidecar.

<details><summary>What you should see</summary>

20 fail, and the sidecar retried none. A failed `POST` may have reached the service and saved the order before the answer was lost. Sending it again could place the order twice. The sidecar can't know, so it leaves it to the app, which can retry safely only if the service accepts an idempotency key, as in [[backend/12-microservices/07-sagas-2/index|Sagas 2]].

</details>

**Done when** you can say why the sidecar left the `POST`s alone.

## Step 5: a slow call, cut off
<!-- bite: 6ae675f2-b3e1-4bfb-84c3-a458a5c14fc3 -->

Call `/slow`, which takes 3 seconds, first straight and then through the sidecar with a 500 ms timeout and 1 retry.

<details><summary>What you should see</summary>

Straight: about 3,000 ms of waiting for an answer. Through the sidecar: a `504` after about 1,000 ms, two tries of 500 ms each. A fast failure lets the orders service show "menu unavailable, try again" instead of hanging, and stops slow calls piling up until orders runs out of connections too.

</details>

**Done when** the sidecar gave up in about 1 second.

## Step 6: what moves out, and what stays
<!-- bite: 1ca8b43e-8dcf-41b9-9fa4-24faaa87cb8e -->

Call through the sidecar once more and look at the request id the menu service saw: the app never set one, but every call now has one, and the app gets it back.

That's the pattern. These move out of the code into the mesh, the same for every service in every language:

1. retries of safe requests, with a budget, and timeouts;
2. mTLS between services, with certificates the control plane renews;
3. request ids, and counts of requests, failures and latency for every pair of services;
4. splitting traffic, such as 10% to a new version.

These stay in the code, because only the service knows them: whether a request is safe to repeat (idempotency keys), what to show when a call fails, business rules, and who the customer is and what they may do.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py service-mesh-1/typescript` runs the checks and checks this page still shows the same code. It needs no services.

**Done when** you can name two things a mesh takes off the code and one it can't.

## Step 7: your turn
<!-- bite: 3db48681-254f-4993-96d3-eeff4bbeb68a -->

On your own, without the lab: Mama Put has 2 services, both in TypeScript, both written by one team, with retries already in a shared `callService()` helper. A teammate wants to add a mesh. Make the case for and against.

<details><summary>What you should see</summary>

Against, for now: a mesh adds a proxy to every pod (more memory, a little more latency on every call), a control plane to install, upgrade and watch, and a new place for things to go wrong. With 2 services in one language, the shared helper already gives one retry rule. For: if they need mTLS between services (an auditor asks for it), or the number of services and languages grows, the helper has to be rewritten per language and every service redeployed for each change, which is exactly what a mesh removes. The usual rule: add a mesh when you have many services, several languages or teams, or a hard need for mTLS.

</details>

**Done when** you've given one reason each way.

## Check your understanding
<!-- bite: 5e885471-fc11-4632-8073-fc344d641944 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a3e8c1f7" -->
   Where does a sidecar run?

   - [ ] on a separate server in front of all the services
   - [x] beside one service, in the same pod, so every call in and out of that service passes through it
   - [ ] inside the app's code, as a library
   - [ ] in the database

   <details><summary>Answer</summary>

   One sidecar per service instance, in the same pod. A gateway sits in front of everything; sidecars sit beside each service.

   </details>

2. <!-- q: exact id="5d9b2e40" answer="1500" -->
   A sidecar has a 500 ms timeout per try and 2 retries. A call to a service that never answers: how many milliseconds until the app gets its `504`?

   <details><summary>Answer</summary>

   1 try + 2 retries = 3 tries of 500 ms: 3 × 500 = **1,500 ms**.

   </details>

3. <!-- q: mcq id="c7f04a92" -->
   Which request should a sidecar retry on a `503`?

   - [x] `GET /dishes/1`
   - [ ] `POST /orders`
   - [ ] `POST /payments`
   - [ ] none: retries are never safe

   <details><summary>Answer</summary>

   A `GET` only reads, so sending it twice does no harm. A `POST` may already have saved the order or taken the money before the answer was lost.

   </details>

4. <!-- q: exact id="8e2a6d13" answer="150" -->
   A service gets 1,000 requests a minute from its callers, and 15% of them fail and are retried once. How many extra requests a minute do the retries add?

   <details><summary>Answer</summary>

   1,000 + 0.15 × 1,000 = 1,000 + 150 = 1,150, so **150** more. If it's failing because it's overloaded, that's 15% more load at the worst moment, which is why meshes cap retries with a budget.

   </details>

5. <!-- q: mcq id="1f6b9d58" -->
   Which of these must stay in the service's code, even with a mesh?

   - [ ] encrypting calls between services
   - [ ] retrying a failed `GET`
   - [x] refusing an order over the customer's spending limit
   - [ ] counting failed requests between two services

   <details><summary>Answer</summary>

   It's a business rule about orders and customers. The other three are the same for every call and every service, so the mesh does them.

   </details>

## Before moving on
<!-- bite: 32b88c5b-5bc9-4578-bee1-29f155e757d6 -->

You've built a sidecar by hand and seen what it takes off the code: retries of safe requests, timeouts, request ids, and what retries cost. A real mesh does all of that, plus mTLS and traffic splitting, without you writing the proxy, and runs one beside every pod.

**Next:** [[backend/13-cloud-and-infrastructure/10-service-mesh-2/index|Service Mesh 2: Linkerd on the Cluster]]: the real thing on the kind cluster, with Mama Put's pods.

## Related
<!-- bite: a8cadcbf-d7db-4853-beeb-5e4653ef91f7 -->

- [[devops/11-delivery-and-advanced/03-service-mesh|Service Mesh]] in the DevOps subject: Istio and Linkerd in depth.
- [[architecture/03-architectural-patterns/04-microservices-patterns|Microservices Patterns]]: the sidecar pattern.
- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: the front door, where requests from outside first get an id.

## About this lesson
<!-- bite: cdbf7d09-59c5-46f5-9cd4-bf9739b8d225 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 13, part 1 of 2 on service meshes.
- **Checked (once run):** the lab runs a stand-in menu service and the sidecar in the test process, and asserts: 20 of 100 straight `GET`s fail; through a sidecar with 1 retry none fail, 24 are retried and the menu sees 124; 100 `POST`s through it still fail 20 times with 0 retries; a 3-second call is cut to a `504` after 950–1,500 ms; and every request reaches the menu with an id that's handed back. The counts and times are also worked out and asserted by `scripts/diagrams/backend_cloud.py`. Step 7 is the learner's own and isn't in the lab.
