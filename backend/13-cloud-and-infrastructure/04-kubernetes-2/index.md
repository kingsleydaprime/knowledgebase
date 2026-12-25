---
id: f6b598f1-640b-442d-ad88-5e61af93bfb7
---

# Kubernetes 2: Probes, Rolling Updates and Limits

**Kubernetes can only look after a pod as well as the pod tells it how: readiness probes say when to send it traffic, liveness probes say when to restart it, a clean stop and a careful update strategy let a deploy replace every pod without dropping a request, and resource limits stop one pod taking a whole machine.**

## What probes, updates and limits are for
<!-- bite: cbdb7e24-7094-40f6-ac39-6a79f023d11b -->

[[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]]'s Deployment counted a pod as fine as long as its process ran. That's not enough.

A **readiness probe** is Kubernetes asking the pod, every couple of seconds, "can you take traffic?" A pod that says no is taken out of its Service but left running: it might be starting up, draining, or briefly unable to reach the database. A **liveness probe** asks "are you working at all?" A pod that keeps saying no has its container restarted. These are [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]]'s readiness and liveness checks, run by the platform.

A **rolling update** replaces pods one at a time when the template changes, such as a new image or a new setting. How many may be down at once, and whether each old pod drains, decides whether customers notice. And **resources** say what each pod needs (requests, for the scheduler) and may use at most (limits, enforced). This lesson measures a deploy under traffic with and without all of it, then breaks a pod twice.

## Before you start
<!-- bite: 7593ae9e-6985-45f4-9e61-705b0d32aaa6 -->

You should have finished [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]] and [[backend/13-cloud-and-infrastructure/02-containers-2/index|Containers 2]].

After this lesson you will be able to:

1. Add readiness and liveness probes, and say what each failing does.
2. Configure a rolling update and a clean stop so a deploy drops no requests.
3. Set resource requests and limits, and recognise an out-of-memory kill.
4. Choose probe settings that notice problems without restarting healthy pods.

## Where we stopped
<!-- bite: d42cc148-64ff-47e5-aa32-9405bd28f5e8 -->

`deployment.yaml` keeps 3 pods and nothing else. Today `server.ts` (shown in full below) answers `/health/ready` and `/health/live`, drains for `DRAIN_MS` after `SIGTERM`, and can be broken on purpose. `deployment-plain.yaml` is [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|lesson 03]]'s Deployment, and the new `deployment.yaml` adds probes, a strategy, a clean stop and resources.

## Think of it like this
<!-- bite: dfe9aa91-352a-4135-bc5b-b3276febc392 -->

The manager now pops into each kitchen every two minutes and asks two questions. "Can you take an order?" A cook who's still lighting her stove, or packing up, says no, and the waiter stops sending her orders for now. "Are you all right?" A cook who twice doesn't answer at all gets sent home and replaced.

When Mama Put changes the recipe, the manager doesn't send all the cooks home at once. She brings in one new cook, waits until she's ready, then tells one old cook to finish her plates and go. Then the next. There are always at least three cooks taking orders.

Each cook gets a stove of a certain size. A cook who starts heaping pots on other cooks' stoves is stopped.

**Where the picture stops working.** "Are you all right?" can be asked too often or answered too strictly. Ask about the database in that question, and when the database is down, the manager sends every cook home at once.

## Terms used in this lesson
<!-- bite: 643cf3c9-1440-4e0b-8d39-5ba839e51ad5 -->

1. **Readiness probe**: This is a check Kubernetes runs on a pod to decide whether its Service sends it traffic. Failing removes it from the Service.
2. **Liveness probe**: This is a check that decides whether the container is working at all. Failing it repeatedly restarts the container.
3. **Rolling update**: This is replacing a Deployment's pods gradually. `maxUnavailable` and `maxSurge` set how many may be missing or extra at once.
4. **Resource request**: This is the CPU and memory the scheduler reserves for a container when placing it on a node.
5. **Resource limit**: This is the most a container may use. Past its memory limit it's killed, with the reason `OOMKilled`.

## Step 1: a server Kubernetes can look after
<!-- bite: e9a28ba7-77e5-4de8-9384-1dba5141983a -->

Replace `app/server.ts`:

```ts
import { createServer } from "node:http";
import { hostname } from "node:os";

// Mama Put's API from Containers 2, with what Kubernetes needs to look after it:
//   GET /health/ready  readiness: 200 normally, 503 while draining, so the pod is taken out of the Service first
//   GET /health/live   liveness: 500 once the server is broken, so Kubernetes restarts the container
//   POST /break        breaks it on purpose (a stuck event loop, a lost connection pool)
//   POST /leak         allocates memory until the container passes its memory limit
//   DRAIN_MS           how long to keep answering after SIGTERM, while Kubernetes removes the pod from the Service
const port = Number(process.env.PORT ?? 3000);
const greeting = process.env.GREETING ?? "hello";
const drainMs = Number(process.env.DRAIN_MS ?? 0);
const graceful = process.env.HANDLE_SIGTERM === "1";
let draining = false, broken = false;
const hoard: Buffer[] = [];

const server = createServer((req, res) => {
  const send = (status: number, body: object) => {
    res.statusCode = status;
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify({ greeting, host: hostname(), ...body }));
  };
  if (req.url === "/health/ready") return send(draining || broken ? 503 : 200, { draining });
  if (req.url === "/health/live") return send(broken ? 500 : 200, { broken });
  if (req.url === "/break" && req.method === "POST") { broken = true; return send(200, {}); }
  if (req.url === "/leak" && req.method === "POST") {
    setInterval(() => hoard.push(Buffer.alloc(16 * 1024 * 1024, 1)), 50);
    return send(200, {});
  }
  send(broken ? 500 : 200, {});
});
server.listen(port, () => console.log(`listening on ${port}`));

if (graceful) {
  process.on("SIGTERM", () => {
    draining = true;                                          // readiness fails: no new traffic is sent here
    setTimeout(() => server.close(() => process.exit(0)), drainMs);
  });
}
```

**Done when** `server.ts` has both health endpoints and drains on `SIGTERM`.

## Step 2: a Deployment that's safe to update
<!-- bite: f51571f8-397b-44b2-82d9-99b995cb44a1 -->

Create `deployment.yaml`:

```yaml
# Lesson 03's Deployment, made safe to update and to leave running.
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mama-put
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0           # never go below 3 ready pods during an update
      maxSurge: 1                 # start one new pod at a time, before stopping an old one
  selector:
    matchLabels: { app: mama-put }
  template:
    metadata:
      labels: { app: mama-put }
    spec:
      terminationGracePeriodSeconds: 30
      containers:
        - name: api
          image: localhost/mama-put:lab
          imagePullPolicy: Never
          ports: [{ containerPort: 3000 }]
          env:
            - { name: GREETING, value: "v1" }
            - { name: HANDLE_SIGTERM, value: "1" }
            - { name: DRAIN_MS, value: "5000" }   # keep answering while the pod is taken out of the Service
          readinessProbe:                         # failing: take the pod out of the Service, leave it running
            httpGet: { path: /health/ready, port: 3000 }
            periodSeconds: 2
            failureThreshold: 1
          livenessProbe:                          # failing: restart the container
            httpGet: { path: /health/live, port: 3000 }
            periodSeconds: 3
            failureThreshold: 2
          resources:
            requests: { cpu: 100m, memory: 64Mi } # what the scheduler reserves on a node
            limits: { memory: 128Mi }             # past this, the container is killed (OOMKilled)
```

1. **`maxUnavailable: 0`** with **`maxSurge: 1`**: a new pod is started and must pass readiness before an old one is stopped.
2. **`DRAIN_MS: 5000`**: when an old pod gets `SIGTERM`, Kubernetes is removing it from the Service at the same time, and the removal takes a moment to reach every node. The pod keeps answering for 5 seconds, so requests already routed to it still succeed.
3. **The probes** use the two endpoints. Readiness is quick to act (one failure); liveness waits for two failures 3 seconds apart, so one slow answer doesn't restart a healthy pod.
4. **The limit** is on memory only. A CPU limit throttles a pod even when the machine is idle, so many teams set a CPU request and no CPU limit.

**Done when** `deployment.yaml` exists.

## Step 3: a deploy under traffic, plainly
<!-- bite: db0684ea-8c3f-4cc4-98b1-7b1ac7324c70 -->

Apply `deployment-plain.yaml`, start a pod that calls `http://mama-put/` every 50 ms, change `GREETING`, and count what failed during the rollout.

<details><summary>What you should see</summary>

Some failures, often dozens. Old pods were stopped while requests were still routed to them, new pods got traffic before they were listening, and Node as PID 1 ignored `SIGTERM` until it was killed. Every deploy does this, and it's easy to blame "the network".

</details>

**Done when** the plain rollout dropped requests.

## Step 4: the same deploy, safely
<!-- bite: c8d5c475-927a-4fe6-b262-e7a1d137bf83 -->

Do the same with the new `deployment.yaml`.

<details><summary>What you should see</summary>

Hundreds of requests and 0 failures. Each new pod was only sent traffic once its readiness probe passed; there were always 3 ready pods; each old pod drained for 5 seconds after `SIGTERM` and then closed after its last request.

</details>

![A rolling update under steady traffic: the plain Deployment drops requests as pods are swapped; with readiness probes, maxUnavailable 0 and a 5-second drain, none are dropped](../../images/bk-rolling.svg)

**Done when** the safe rollout dropped none.

## Step 5: a broken pod
<!-- bite: 782aec82-83f8-45fd-9a30-2fc9f85c6903 -->

Break one pod with `POST /break`, which makes it answer `500` to everything, including `/health/live`, and time until its container is restarted.

<details><summary>What you should see</summary>

About 6 to 9 seconds: two failed liveness probes 3 seconds apart, then a restart. Meanwhile, its readiness probe failed first, so it had already been taken out of the Service and customers weren't sent to it. Readiness protects customers; liveness repairs the pod.

</details>

**Done when** the pod's restart count went up.

## Step 6: past the memory limit
<!-- bite: 377dda7f-cffd-4d21-92dc-789de3ca3842 -->

Call `POST /leak` on a pod with a 128 MiB limit.

<details><summary>What you should see</summary>

Within a few seconds, the container is killed and restarted, and its last state says `OOMKilled`. Without a limit, a leaking pod grows until the node itself runs short, and Kubernetes starts evicting other pods, including other services', to save it. With a limit, the damage stays inside one pod. If you see `OOMKilled` in production, raise the limit only after checking whether it's a leak.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py kubernetes-2/typescript` creates a throwaway kind cluster, runs the checks, deletes the cluster, and checks this page still shows the same code. It needs kind, kubectl and about 1.5 GB of free memory, and takes a few minutes.

**Done when** you've seen `OOMKilled`.

## Step 7: your turn
<!-- bite: f6d64384-fc5f-49e2-94a2-0b5b1315ca05 -->

On your own, without the lab: Mama Put's API takes 20 seconds to start, because it warms its menu cache. With this lesson's liveness probe, pods are restarted before they've started, over and over. Fix it without making liveness slow to notice a real failure later.

<details><summary>What you should see</summary>

Add a `startupProbe` on `/health/live` with, say, `periodSeconds: 2` and `failureThreshold: 15`, which allows up to 30 seconds to start. While the startup probe hasn't passed, Kubernetes doesn't run the liveness or readiness probes; once it passes, liveness takes over with its quick settings. Don't solve it by giving liveness a long `initialDelaySeconds`: that also delays noticing a pod that breaks right after starting, and the right delay changes as the app grows. Readiness should fail until the cache is warm, so no traffic arrives early either.

</details>

**Done when** a 20-second start no longer causes restarts.

## Check your understanding
<!-- bite: 34363fff-b050-4942-b95a-186bfb6bfc8b -->

Try each one before you open the answer.

1. <!-- q: mcq id="f1039583" -->
   A pod's readiness probe fails but its liveness probe passes. What does Kubernetes do?

   - [ ] restarts the container
   - [x] stops sending it traffic through the Service, and leaves it running
   - [ ] deletes the pod
   - [ ] nothing

   <details><summary>Answer</summary>

   Readiness controls traffic; liveness controls restarts. A pod can be alive and not ready, such as while starting or draining.

   </details>

2. <!-- q: exact id="d7655030" answer="15" -->
   A liveness probe runs every 5 seconds and restarts the container after 3 failures in a row. At most how many seconds after a pod breaks is it restarted, ignoring probe timeouts?

   <details><summary>Answer</summary>

   Three failed probes 5 seconds apart: up to about 15 seconds.

   </details>

3. <!-- q: mcq id="9d6a795d" -->
   Why does the safe Deployment set `maxUnavailable: 0`?

   - [ ] to make deploys faster
   - [x] so a new pod must be ready before an old one stops, keeping full capacity throughout the update
   - [ ] so pods never restart
   - [ ] to save memory

   <details><summary>Answer</summary>

   With the default of 25%, Kubernetes may stop old pods before replacements are ready, leaving fewer pods to take the same traffic.

   </details>

4. <!-- q: mcq id="2732ac06" -->
   Every pod's liveness probe checks the database. PostgreSQL goes down for a minute. What happens?

   - [ ] the pods wait for the database
   - [x] every pod fails liveness and is restarted, repeatedly, and when the database returns all of them are starting at once
   - [ ] only one pod restarts
   - [ ] readiness takes over

   <details><summary>Answer</summary>

   A shared dependency in liveness turns one outage into all pods restarting. Check the database in readiness, if at all, and keep liveness about the process itself.

   </details>

5. <!-- q: open id="7e64a6fc" -->
   After moving to Kubernetes, Mama Put sees a few failed requests at the start of every deploy, even with readiness probes. The pods handle `SIGTERM` by calling `server.close()` straight away. Explain why requests still fail, and how this lesson's Deployment fixes it.

   <details><summary>Answer</summary>

   When a pod is told to stop, two things happen at the same time: the kubelet sends `SIGTERM`, and the pod is removed from the Service's endpoints, which then has to reach kube-proxy on every node. For a moment, some nodes still route new connections to the pod, but it has already called `server.close()` and refuses them. The fix is to keep serving for a few seconds after `SIGTERM` before closing (`DRAIN_MS` here, or a `preStop` hook that sleeps), so the removal has reached everyone first, then close and let in-flight requests finish. Together with `maxUnavailable: 0`, readiness gating new pods, and a grace period longer than the drain, the update drops nothing.

   </details>

## Before moving on
<!-- bite: bcf0cf1b-b0de-4914-991c-973e26bc310b -->

The cluster, the database, the network and the load balancer in front still had to exist before any of this. So far they were made by a script or by hand. [[backend/13-cloud-and-infrastructure/05-infrastructure-as-code/index|Infrastructure as Code]] describes them in files with Terraform, so they can be reviewed, repeated and changed safely like code.

## Related
<!-- bite: f12c075d-065b-48cf-895a-94fa51726ed3 -->

- [[backend/11-system-design/04-load-balancing-2/index|Load Balancing 2]]: health checks and draining, built by hand.
- [[backend/13-cloud-and-infrastructure/02-containers-2/index|Containers 2]]: `SIGTERM` and PID 1.
- [[devops/10-orchestration/01-kubernetes|Kubernetes]]: probes and resources in the DevOps subject.

## About this lesson
<!-- bite: f73ebafb-02b2-447e-9e16-326b74073df7 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on Kubernetes, backend section 13.
- **Checked (once run):** the lab creates a kind cluster with podman and asserts: changing `GREETING` on the plain Deployment while a pod calls the Service every 50 ms gives at least one failure; the same with the safe Deployment gives more than 500 successes and no failures; after `POST /break`, the pod's restart count goes up within 30 seconds; after `POST /leak` with a 128 MiB limit, the container's last state is `OOMKilled`. "Dozens", "about 6 to 9 seconds" and "a few seconds" are worked out, not measured. Step 7 is the learner's own and isn't in the lab.
