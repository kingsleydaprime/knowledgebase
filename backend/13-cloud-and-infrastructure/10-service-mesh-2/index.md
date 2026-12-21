---
id: ddb83bd8-0ef7-4287-bfae-736e4331c61e
---

# Service Mesh 2: Linkerd on the Cluster

**Linkerd is a service mesh for Kubernetes: you install its control plane once, mark the pods you want meshed, and it puts a small proxy beside each one that encrypts, retries, times out and splits the calls between them.**

## What Linkerd does for Mama Put
<!-- bite: dd74c1ca-61a4-482d-8a4d-633cef426475 -->

Part 1's sidecar was 50 lines of TypeScript beside one service. Who writes and runs that beside every pod, for every service, in every language?

A real mesh does. Linkerd's proxy is a small, fast program written in Rust for exactly this job. Its control plane gives every proxy a certificate, so all calls between meshed pods use mTLS without a line of code, and tells every proxy where the other pods are and what retries, timeouts and splits to apply. You don't change Mama Put's code: one annotation on the pods meshes them, one on the Service turns on retries, and one small route splits traffic between two versions.

In this part you install Linkerd on the kind cluster from [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]], mesh Mama Put, and measure each of those.

## Before you start
<!-- bite: db73d5b1-4fe4-4e35-b3c2-99fe41c51acf -->

You should have finished [[backend/13-cloud-and-infrastructure/09-service-mesh-1/index|Service Mesh 1]] and [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]]. You need `kind`, `kubectl`, podman (or Docker), and the `linkerd` command (its install page is [linkerd.io](https://linkerd.io/2/getting-started/)).

After this part you will be able to:

1. Install Linkerd and mesh a Deployment with one annotation.
2. Check that the calls between two pods are encrypted with mTLS.
3. Turn on retries and timeouts for a Service without touching its code.
4. Send a tenth of the traffic to a new version with an HTTPRoute.

## Where we stopped
<!-- bite: 0eaf0406-5f13-4558-91f7-4244d4149ef9 -->

Part 1's sidecar retried, timed out and labelled calls for one service. Today `app/server.ts` is Mama Put's API with the same fault as part 1's menu (every 5th request each pod answers is a `503`), `deployment.yaml` runs two meshed v1 pods, and `v2.yaml` and `route.yaml` add a v2 beside them and split traffic between the two.

![Linkerd on the kind cluster: the identity and destination parts of the control plane send certificates and routes to a linkerd-proxy in the load pod and in every Mama Put pod, and the proxies talk with mTLS](../../images/bk-linkerd.svg)

## Terms used in this part
<!-- bite: 364214d2-9880-43cc-a837-185783002cfb -->

1. **Proxy injection**: This is Linkerd adding its proxy container to a pod as the pod is created, when the pod or its namespace has the annotation `linkerd.io/inject: enabled`.
2. **Meshed pod**: This is a pod with a Linkerd proxy beside its app.
3. **Edge**: This is, in Linkerd, a pair of pods or Deployments that call each other, and whether those calls used mTLS.
4. **HTTPRoute**: This is a Kubernetes Gateway API object saying where calls to a Service go, such as split by weight between two others.
5. **Canary**: This is a new version that gets a small share of real traffic first, so a bad release hurts a few calls, not all of them.

## Step 1: install Linkerd
<!-- bite: 09fd1592-6526-4255-b1a0-a27938aa602a -->

On a kind cluster, from a terminal:

```sh
kubectl apply -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.2.1/standard-install.yaml
linkerd install --crds | kubectl apply -f -
linkerd install | kubectl apply -f -
linkerd check
linkerd viz install | kubectl apply -f -
```

1. The **Gateway API** objects come first: Linkerd uses its HTTPRoute for traffic splits in Step 7.
2. **`linkerd install --crds`** adds Linkerd's own object types, then **`linkerd install`** the control plane, in a namespace called `linkerd`.
3. **`linkerd check`** waits until every part is healthy and says what's wrong if not.
4. **`viz`** is Linkerd's dashboard and its `edges` and `stat` commands, used in Step 4.

**Done when** `linkerd check` ends with every check passed.

## Step 2: the app
<!-- bite: cb7ae32e-6f59-4483-8bce-57cf49683e5a -->

`app/server.ts`, Mama Put's API with one fault for the mesh to handle:

```ts
import { createServer } from "node:http";
import { hostname } from "node:os";

// Mama Put's API with one fault for the mesh to handle: every FAIL_EVERY-th request this pod answers is a 503
// (0 turns it off). GREETING says which version answered, so a traffic split can be counted.
// GET /health is for the readiness probe and isn't counted, so probes never shift which request fails.
const port = Number(process.env.PORT ?? 3000);
const greeting = process.env.GREETING ?? "v1";
const failEvery = Number(process.env.FAIL_EVERY ?? 0);
let seen = 0;

createServer((req, res) => {
  res.setHeader("content-type", "application/json");
  if (req.url === "/health") return res.end("{}");
  seen++;
  res.statusCode = failEvery && seen % failEvery === 0 ? 503 : 200;
  res.end(JSON.stringify({ greeting, host: hostname(), seen }));
}).listen(port, () => console.log(`listening on ${port}`));
```

There's nothing about retries, certificates or request ids in it, and there won't be: that's the point.

**Done when** the image is built and loaded into kind, as in Kubernetes 1.

## Step 3: mesh the pods
<!-- bite: f7742f43-0dd8-4390-ad0d-2c3b659224d1 -->

`deployment.yaml`, two v1 pods and the `mama-put` Service:

```yaml
# Mama Put v1, meshed: the annotation tells Linkerd to add its proxy to every pod this Deployment makes.
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mama-put-v1
spec:
  replicas: 2
  selector:
    matchLabels: { app: mama-put, version: v1 }
  template:
    metadata:
      labels: { app: mama-put, version: v1 }
      annotations:
        linkerd.io/inject: enabled          # the only change to the pods: Linkerd adds the sidecar
    spec:
      containers:
        - name: api
          image: localhost/mama-put:lab
          imagePullPolicy: Never
          ports: [{ containerPort: 3000 }]
          env:
            - { name: GREETING, value: "v1" }
            - { name: FAIL_EVERY, value: "5" }   # every 5th request each pod answers is a 503
          readinessProbe:
            httpGet: { path: /health, port: 3000 }
            periodSeconds: 2
---
# The name callers use, http://mama-put, for the v1 pods.
apiVersion: v1
kind: Service
metadata:
  name: mama-put
spec:
  selector: { app: mama-put, version: v1 }
  ports: [{ port: 80, targetPort: 3000 }]
```

Apply it and list the pods' containers.

<details><summary>What you should see</summary>

Each pod has two containers: `api` and `linkerd-proxy` (on newer Kubernetes, the proxy may be listed as an init container that keeps running, a "native sidecar"). `kubectl get pods` shows `2/2` ready. One annotation, and no change to the image.

</details>

**Done when** both pods show the proxy.

## Step 4: calls, with and without mTLS checked
<!-- bite: 2f823501-9f7f-4473-9acf-af61735ac406 -->

Start a load pod that calls `http://mama-put/` every 50 ms for 20 seconds and prints `v1` or `FAIL` for each call. Give it the same annotation, because retries and splits happen in the **caller's** proxy. Then run `linkerd viz edges pod`.

<details><summary>What you should see</summary>

About 20% of calls fail: every 5th answer from each pod is a `503`, and nothing retries yet. The edge from `load` to each `mama-put-v1` pod shows a `√` under SECURED: the two proxies used mTLS, with certificates from Linkerd's identity service, and neither the app nor the load loop knows anything about it.

</details>

**Done when** you've seen about 20% failing and the edge marked secured.

## Step 5: retries, by annotation
<!-- bite: 7a17b28a-e38c-406f-b822-8c654cb82690 -->

Turn on retries and a timeout for every caller of `mama-put`, on the Service:

```sh
kubectl annotate service mama-put retry.linkerd.io/http=5xx retry.linkerd.io/limit=2 timeout.linkerd.io/request=2s
```

Run the same 20-second load again.

<details><summary>What you should see</summary>

Under 2% fail. Each `503` is retried by the caller's proxy, up to 2 more times, and the retry usually lands on a turn that doesn't fail. If the failing turns were random, a call would fail only when all 3 tries did: at most 0.2 × 0.2 × 0.2 = 0.008, under 1%. As in part 1, only `GET`s are retried, and the menu gets the extra requests.

</details>

**Done when** fewer than 2% failed, with no change to the app or the load loop.

## Step 6: v2 beside v1
<!-- bite: c6b404df-e97b-42ed-8248-4de29860face -->

Stop the v1 fault (`kubectl set env deployment/mama-put-v1 FAIL_EVERY=0`), then apply `v2.yaml`: one v2 pod, and a Service for each version so a route can send to either.

```yaml
# Mama Put v2 beside v1, and one Service per version for a route to send to.
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mama-put-v2
spec:
  replicas: 1
  selector:
    matchLabels: { app: mama-put, version: v2 }
  template:
    metadata:
      labels: { app: mama-put, version: v2 }
      annotations: { linkerd.io/inject: enabled }
    spec:
      containers:
        - name: api
          image: localhost/mama-put:lab
          imagePullPolicy: Never
          ports: [{ containerPort: 3000 }]
          env: [{ name: GREETING, value: "v2" }]
          readinessProbe:
            httpGet: { path: /health, port: 3000 }
            periodSeconds: 2
---
apiVersion: v1
kind: Service
metadata: { name: mama-put-v1 }
spec:
  selector: { app: mama-put, version: v1 }
  ports: [{ port: 80, targetPort: 3000 }]
---
apiVersion: v1
kind: Service
metadata: { name: mama-put-v2 }
spec:
  selector: { app: mama-put, version: v2 }
  ports: [{ port: 80, targetPort: 3000 }]
```

Nothing reaches v2 yet: callers use `http://mama-put`, whose Service only selects v1 pods.

**Done when** the v2 pod is ready, `2/2`.

## Step 7: a 90/10 split
<!-- bite: 7ce344e3-066e-43c9-bf71-2c42102a6313 -->

Apply `route.yaml`:

```yaml
# Calls to http://mama-put, split by weight: 10% to v2. The callers' sidecars do the splitting.
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: mama-put-split
spec:
  parentRefs:
    - { name: mama-put, kind: Service, group: core, port: 80 }
  rules:
    - backendRefs:
        - { name: mama-put-v1, port: 80, weight: 90 }
        - { name: mama-put-v2, port: 80, weight: 10 }
```

Run the load for 30 seconds and count the answers by version.

<details><summary>What you should see</summary>

About 10% of the calls answered `v2` (the test accepts 5–15%), and none failed. The callers still call `http://mama-put`; only the route changed. To move on, raise v2's weight step by step to 100. To back out of a bad v2, set its weight to 0: one `kubectl apply`, seconds, no redeploy. Delete the route, and calls go back to the `mama-put` Service as before.

</details>

![An HTTPRoute splits calls to mama-put 90/10 between mama-put-v1 with 2 pods and mama-put-v2 with 1 pod](../../images/bk-split.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py service-mesh-2/typescript` runs the whole lesson on a throwaway kind cluster. It needs kind, kubectl, the linkerd command and network for Linkerd's images.

**Done when** about a tenth of the answers came from v2.

## Step 8: what the mesh costs
<!-- bite: 4168a02d-20a8-4fa6-90a3-01f01ff4bd54 -->

A mesh isn't free, and you should know the bill before you add one:

1. **A proxy in every pod.** Each takes memory and CPU (Linkerd's are small, but there's one per pod), and adds a little time to every call, twice: once in the caller's proxy, once in the receiver's. Run `linkerd viz stat deploy` to see each Deployment's success rate and latency.
2. **A control plane to run.** It's software you install, upgrade, and watch like any other, and its certificates must be renewed before they expire.
3. **A new place for things to go wrong.** A call that fails might be the app, the caller's proxy, the receiver's proxy or a route. `linkerd viz tap` shows the calls live, but someone on the team has to learn it.

**Done when** you can name the three costs.

## Step 9: your turn
<!-- bite: 8fff1af8-9f31-4b3d-845a-89f555bcdf38 -->

On your own, without the lab: Mama Put's payments service gets a v2 that changes how refunds are worked out. Write the HTTPRoute that sends 5% of calls to `payments-v2`, and say what you'd watch before raising it, and what must be true about refunds before you retry them in the mesh.

<details><summary>What you should see</summary>

The same shape as `route.yaml`: parent `payments`, backends `payments-v1` with weight 95 and `payments-v2` with weight 5. Watch v2's success rate and latency next to v1's (`linkerd viz stat deploy`), and the refund amounts it produces, for long enough to see real refunds, before going to 25%, 50%, 100%. Refunds are `POST`s that move money: the mesh won't retry them, and you must not make it, unless the payments service accepts an idempotency key so that a repeated refund is ignored.

</details>

**Done when** you've written the route and named what you'd watch.

## Check your understanding
<!-- bite: a5f28d62-80a3-41d4-9ab1-89c693c0c5be -->

Try each one before you open the answer.

1. <!-- q: mcq id="b4d7e2a1" -->
   You add `linkerd.io/inject: enabled` to a Deployment's pod template. What changes in Mama Put's code?

   - [ ] It must import Linkerd's library
   - [ ] It must load a certificate
   - [x] Nothing: Linkerd adds a proxy container to each new pod
   - [ ] It must call the proxy's port instead of the Service

   <details><summary>Answer</summary>

   The proxy is added as the pod is created and catches the pod's traffic. The app still calls `http://mama-put`.

   </details>

2. <!-- q: mcq id="6e1c9f34" -->
   Retries are turned on for the `mama-put` Service, but a pod that isn't meshed calls it and still sees every `503`. Why?

   - [ ] The Service annotation is wrong
   - [x] Retries happen in the caller's proxy, and this caller has none
   - [ ] Linkerd only retries `POST`s
   - [ ] mTLS blocks retries

   <details><summary>Answer</summary>

   The caller's proxy sends, waits and resends. With no proxy on the calling side there's nothing to retry. That's why the lab's load pod is meshed too.

   </details>

3. <!-- q: exact id="2c8f5b97" answer="40" -->
   An HTTPRoute sends `orders` traffic to `orders-v1` with weight 80 and `orders-v2` with weight 20. Out of 200 calls, about how many reach v2?

   <details><summary>Answer</summary>

   v2's share is 20 ÷ (80 + 20) = 0.2, and 0.2 × 200 = **40**.

   </details>

4. <!-- q: mcq id="d9a3e6c0" -->
   v2 starts failing 30% of its calls during a 90/10 split. What's the quickest safe way out?

   - [ ] Roll back the v2 Deployment's image
   - [x] Set v2's weight in the route to 0
   - [ ] Delete the linkerd namespace
   - [ ] Turn on retries for v2

   <details><summary>Answer</summary>

   One `kubectl apply` and the callers' proxies stop sending to v2 within seconds, with no redeploy. Then find out why while v1 serves everyone.

   </details>

## Before moving on
<!-- bite: d07af187-15b6-4a02-9372-cb9acbfc6898 -->

That completes the section: Mama Put in containers, on Kubernetes, with its servers in code, shipped by a pipeline, mapped onto a cloud provider, and now meshed, with mTLS, retries and canary splits done beside the code. Running it is one thing; knowing what it's doing is another. Section 14, Production Engineering, gives Mama Put logs, metrics and traces you can read.

**Next:** [[backend/14-production-engineering/01-observability-1/index|Observability 1]].

## Related
<!-- bite: 2dd2b345-d46a-4cc4-b187-3267cc7bcf00 -->

- [[backend/13-cloud-and-infrastructure/09-service-mesh-1/index|Service Mesh 1]]: the sidecar built by hand.
- [[devops/11-delivery-and-advanced/03-service-mesh|Service Mesh]] in the DevOps subject: Linkerd and Istio compared.
- [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]]: rolling updates, the other way to ship a new version.

## About this lesson
<!-- bite: 62f85ddd-31ac-4d76-9704-a2b2d791a1b2 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". On the first run, also confirm the Gateway API version Linkerd's current release expects, and the proxy's place in the pod (container or native sidecar).
- **Level:** intermediate to advanced. Backend section 13, part 2 of 2 on service meshes.
- **Checked (once run):** the lab installs Linkerd and viz on a throwaway kind cluster and asserts: both v1 pods carry `linkerd-proxy`; a meshed load pod sees 15–25% failures with no retries; the edge from the load pod to `mama-put-v1` is marked secured; with `retry.linkerd.io/http=5xx` and a limit of 2 on the Service, under 2% fail; and a 90/10 HTTPRoute sends 5–15% of more than 300 calls to v2 with none failing. The 20%, the 0.8% bound and the 10% share are worked out and asserted by `scripts/diagrams/backend_cloud.py`. Step 9 is the learner's own and isn't in the lab.
- **Sources:** the Linkerd documentation (getting started, retries and timeouts, traffic shifting with HTTPRoute); the Kubernetes Gateway API documentation.
