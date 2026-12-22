---
id: c02e2b25-1dfe-4bfe-a08d-c52249a1f90f
---

# Kubernetes and Terraform 2: Mama Put on Kubernetes

**Kubernetes is a cluster operating system: you describe desired state (3 replicas of this image, spread across nodes, behind a Service), and controllers converge reality to it — scheduling pods, replacing dead ones, rolling versions, and removing terminated pods from DNS before they stop.**

## Before you start
<!-- bite: 5a3c76cd-0edb-48c2-b45b-fd250826b9b9 -->

You should have the Terraform estate from [[backend/frameworks/fastapi/08-production/096-kubernetes-and-terraform-1|Kubernetes and Terraform 1]], the gateway/discovery/checking from [[backend/frameworks/fastapi/08-production/088-scaling-out-1|Scaling Out 1]], the connection budget from [[backend/frameworks/fastapi/08-production/089-scaling-out-2|Scaling Out 2]], health endpoints from [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], and settings/secrets from Production Config 1's `_FILE` convention.

After this lesson you will be able to:

1. Run the API as a Deployment spread across nodes, probed on **this stack's public `/readyz`** (8000), with preStop draining inside the grace period.
2. Keep gateway discovery, gRPC round-robin and Prometheus scraping unchanged via a **headless Service**.
3. Bound autoscaling by this stack's connection budget, roll out with `maxUnavailable: 0`, deploy from CI with a least-privilege service account — and close the subject honestly.

## What Kubernetes does
<!-- bite: 18f6435a-285a-4675-b89d-a8bbf9231576 -->

The cluster exists: three nodes, a load balancer, DNS. Now Mama Put itself has to run on it — spread across nodes, rolled out without dropping, stopped politely, scaled within its connection budget, and deployed by CI with a service account that can do almost nothing else. And then we're done: this is the last lesson of the FastAPI subject. Our Compose file described services on one machine; Kubernetes describes the same services as intentions the cluster keeps true across three.

This is part 2 of 2, and the final lesson of the FastAPI subject. The same apps, images, probes and gateway logic move over almost unchanged — which is the point: the contracts built in earlier parts (readiness, DNS discovery, least-in-flight) were already the Kubernetes shape.

## Where we stopped
<!-- bite: eb07cb0b-aec9-47a0-9308-6b6baa15c830 -->

Terraform 1 built the estate: three k3s server nodes, two data servers (Postgres primary + replica, both Redis, MinIO), a load balancer with PROXY protocol, DNS at TTL 300. One server still serves production. Losing that server loses everything, and every deploy is `roll.sh` by hand.

## Terms used in this lesson
<!-- bite: 7a73b0a6-fc66-4834-a71f-70fdc6e33de1 -->

1. **Pod**: This is the smallest runnable unit: one container (here, one app) plus its pause companion, scheduled on one node.
2. **Deployment**: This is the controller that keeps N replicas of a pod template running, rolling them safely on image change.
3. **Headless Service**: This is a Service with no cluster IP: its DNS name returns every *ready* pod's address — Docker's alias, promoted (see Step 3).
4. **PodDisruptionBudget (PDB)**: This is the floor on available replicas Kubernetes must respect during voluntary disruptions (drains, rollouts it initiates).
5. **preStop hook**: This is a command run before SIGTERM when a pod terminates; here, a 5-second sleep that lets DNS caches notice the pod is leaving.

## Step 1: settings and secrets — _FILE mounts
<!-- bite: e8737d42-9a68-4ff7-8af0-c7e5a1336862 -->

Everything goes in a namespace, `mama-put`. Settings that aren't secret go in a **ConfigMap**; passwords and keys in a **Secret**, made from the production env file without it ever touching git:

```bash
kubectl create namespace mama-put
kubectl -n mama-put create secret generic mama-put-secrets --from-env-file=prod.env
kubectl -n mama-put apply -f k8s/config.yaml
```

`k8s/config.yaml` holds what Compose had in `environment:`, with the data servers' private addresses: `DATABASE_URL` points at `10.0.1.20`, `DATABASE_READ_URL` at `10.0.1.21`. A Secret is only base64-encoded, not encrypted, so who may read it matters: CI's account (Step 7) can't.

In this subject the secret values reach the apps the Production Config 1 way: mounted as files, read via pydantic-settings' `_FILE` convention (`JWT_SECRET_FILE=/run/secrets/jwt_secret`), so no secret ever appears in a container's environment listing. ConfigMap values (non-secret) ride as plain env; secret-file volumes mount the Secret's keys as files. The settings model doesn't change shape — only where its values physically arrive.

## Step 2: the API as a Deployment
<!-- bite: d32a423f-326f-4479-a544-db8a448e87cf -->

`k8s/api.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: { name: api, namespace: mama-put }
spec:
  replicas: 3
  selector: { matchLabels: { app: api } }
  strategy:
    type: RollingUpdate
    rollingUpdate: { maxSurge: 1, maxUnavailable: 0 }
  template:
    metadata: { labels: { app: api } }
    spec:
      terminationGracePeriodSeconds: 30
      topologySpreadConstraints:
        - { maxSkew: 1, topologyKey: kubernetes.io/hostname, whenUnsatisfiable: DoNotSchedule,
            nodeTaintsPolicy: Honor, labelSelector: { matchLabels: { app: api } } }
      containers:
        - name: api
          image: ghcr.io/you/mama-put/api:IMAGE_TAG
          ports: [{ containerPort: 8000 }, { containerPort: 50051 }, { containerPort: 9464 }]
          envFrom: [{ configMapRef: { name: mama-put-config } }]
          env: [{ name: TRUST_PROXY_HOPS, value: "2" }]
          volumeMounts: [{ name: secrets, mountPath: /run/secrets, readOnly: true }]
          readinessProbe: { httpGet: { path: /readyz, port: 8000 }, periodSeconds: 2, failureThreshold: 1 }
          livenessProbe: { httpGet: { path: /livez, port: 8000 }, periodSeconds: 10, failureThreshold: 3 }
          lifecycle: { preStop: { sleep: { seconds: 5 } } }
          resources:
            requests: { cpu: 250m, memory: 256Mi }
            limits: { memory: 512Mi }
      volumes: [{ name: secrets, secret: { secretName: mama-put-secrets } }]
```

Our probe pins, stated for this stack (not borrowed): **public `8000`**, paths `/readyz` and `/livez` exactly as Production Config 1 defined them (net/http used an admin port; Axum used 8080 — ours is the public port those routes already live on, because this subject's health endpoints were never split onto a second port). Metrics stay on the internal 9464 for Prometheus (Step 3), never probed by Kubernetes.

1. **`topologySpreadConstraints`**: at most one more API pod on any node than on another, so three copies land on three nodes. Losing a node loses one copy, not all three. `nodeTaintsPolicy: Honor` leaves out nodes that are being drained or have died; without it, an empty drained node would still count, and a replacement pod could never be placed without breaking the rule.
2. **Two probes, Production Config and Docker 1's two checks.** Readiness every 2 seconds decides whether a pod gets traffic; liveness, more patiently, decides whether to restart it. A Postgres outage fails readiness, not liveness, so pods wait instead of restarting in a loop.
3. **`resources`**: `requests` is what the scheduler reserves on a node; the memory `limit` restarts a pod that leaks (Profiling's leak) instead of letting it starve its neighbours. There's no CPU limit on purpose: a limit makes the runtime pause in the middle of requests when it's reached, which shows up as mysterious slow requests on a single-loop app. The request is enough to place pods fairly.

## Step 3: the Service the gateway already understands
<!-- bite: 1a3499a5-d2a7-4e14-8a86-b86e96c6ae45 -->

```yaml
apiVersion: v1
kind: Service
metadata: { name: api, namespace: mama-put }
spec:
  clusterIP: None                      # headless: DNS returns the ready pods' addresses
  selector: { app: api }
  ports: [{ name: http, port: 8000 }, { name: grpc, port: 50051 }, { name: metrics, port: 9464 }]
```

A normal Service would give `api` one address and share connections out behind it. A **headless** one makes the name `api` return the address of every **ready** pod. That's exactly what Docker's alias did in Scaling Out 1, so three pieces of code move over without a change: the gateway's `Upstreams` (asyncio `getaddrinfo` every 5 s, `/readyz` checks, fewest in flight), notifications' gRPC `dns:///api:50051` round-robin, and Prometheus's `dns_sd_configs` (now scraping `api:9464` per pod, instance-labelled as before). A pod that fails readiness disappears from the name, which the gateway also checks for itself.

The gateway is a Deployment with 2 replicas, spread the same way, behind an ordinary Service `gateway` on port 8080. Worker and notifications are Deployments of 2 each, which is safe because schedules use the slot lease (Background Jobs 3) and the outbox relay is safe with two (Splitting Out 2).

## Step 4: the front door
<!-- bite: d5f5f7da-cd92-4d81-bd4a-708738cae023 -->

`k8s/ingress.yaml`:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: api
  namespace: mama-put
  annotations: { cert-manager.io/cluster-issuer: letsencrypt }
spec:
  ingressClassName: traefik
  tls: [{ hosts: [api.mamaput.example], secretName: api-tls }]
  rules:
    - host: api.mamaput.example
      http:
        paths: [{ path: /, pathType: Prefix, backend: { service: { name: gateway, port: { number: 8080 } } } }]
```

A `ClusterIssuer` named `letsencrypt` tells cert-manager to use Let's Encrypt with the HTTP-01 challenge through Traefik: the same dance as Caddy's, run by a different program. It renews with a third of the lifetime left, too, so the DNS and TLS lesson's expiry alert stays as it is. (The staging issuer from that lesson applies identically while rehearsing.)

Traefik is told, in k3s's `HelmChartConfig` for it, to accept the **PROXY protocol** from the load balancer's private range (`10.0.0.0/16`), so the customer's real address arrives in `X-Forwarded-For`. Traefik replaces Caddy as the one proxy in front of the gateways, so `TRUST_PROXY_HOPS` stays 1 for the gateway and 2 for the API — the hop arithmetic from DNS and TLS survives the platform change unchanged.

## Step 5: rolling out, and stopping a pod politely
<!-- bite: a7a98e32-bae6-4fee-b70c-9fe84aa8a0d3 -->

With `maxSurge: 1` and `maxUnavailable: 0`, Kubernetes starts one new pod, waits for it to be ready, then stops one old one, and repeats:

![A rolling update with 3 replicas, maxSurge 1 and maxUnavailable 0: the steps run (3,0) (3,1) (2,1) (2,2) (1,2) (1,3) (0,3); there are never fewer than 3 ready pods and never more than 4 pods in all; with 4 replicas the bounds are at least 4 ready, at most 5 in all. Pod stop: preStop sleeps 5 s (the gateway's next lookup), then SIGTERM starts the lifespan drain (5 s notice + finish, 20 s deadline): 5 + 20 = 25 s inside the 30 s grace; a 10 s + 25 s pairing would be killed at 30 s](../../../images/fa-k8s-rolling.svg)

That's `roll.sh`, done by Kubernetes, and a little better: it adds before it removes, so there are always 3 ready, not 2. It costs room for one extra pod, which the nodes' spare capacity must allow.

Stopping a pod has one trap. Kubernetes removes the pod from the Service and sends it SIGTERM **at the same moment**, and the gateway only re-reads `api` every 5 seconds. Without help, the pod would start shutting down while the gateway still sends it requests. The `preStop` sleep is the help: 5 s inside the grace period, then SIGTERM starts Production Config 1's drain (5 s readiness notice + finish, ~20 s deadline): 5 + 20 = 25 s < 30 s grace. A pairing like 10 s sleep + 25 s deadline (35 s) would be SIGKILLed at 30 s mid-request.

## Step 6: surviving a node, the disruption budget, and autoscaling — with this stack's numbers
<!-- bite: bf379a5d-0942-43dd-874f-942a58f3e3d7 -->

Two more objects for the API:

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: { name: api, namespace: mama-put }
spec:
  minAvailable: 2
  selector: { matchLabels: { app: api } }
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: { name: api, namespace: mama-put }
spec:
  scaleTargetRef: { apiVersion: apps/v1, kind: Deployment, name: api }
  minReplicas: 3
  maxReplicas: 7
  metrics: [{ type: Resource, resource: { name: cpu, target: { type: Utilization, averageUtilization: 70 } } }]
```

1. **The disruption budget**: when you empty a node for an upgrade (`kubectl drain node-2`), Kubernetes won't take away an API pod if that would leave fewer than 2 ready. Planned maintenance becomes as invisible as a deploy.
2. **The autoscaler** adds copies when average CPU passes 70% of what they requested, and removes them when it's quiet. **`maxReplicas: 7` is this stack's number, recomputed in Scaling Out 2**: pools of 10 per copy (batch 2's `create_pool(max_size=10)`), worker 10 + notifications 10, against 97 usable connections — 7 copies use 90, an eighth needs 100 and can never connect. (Not the Express subject's 7-by-coincidence story nor Axum's 8: here it's derived from *our* pools, stated in Scaling Out 2's diagram: 3 copies = 50.)

When a node **dies**, its API pod's address drops out of `api` as soon as its readiness checks stop answering, and the other two copies serve. Kubernetes waits about 5 minutes before deciding the node is gone for good and starting replacements elsewhere, in case it's only a short network blip. Three copies across three nodes are what make those 5 minutes calm.

## Step 7: deploying from CI, with kubectl
<!-- bite: 7f399db2-1684-4308-a0f2-aa727892e0ed -->

The `deploy` job from CI and Deployment 2 stops using SSH. It gets a kubeconfig for a **service account** whose role may only update Deployments, create Jobs and read rollout status in `mama-put`: it can't read Secrets, and it can't touch other namespaces.

```bash
TAG="${GITHUB_SHA}"
sed "s/IMAGE_TAG/$TAG/" k8s/migrate-job.yaml | kubectl apply -f -      # Job migrate-$TAG
kubectl -n mama-put wait --for=condition=complete "job/migrate-$TAG" --timeout=5m

for d in api gateway worker notifications; do
  kubectl -n mama-put set image "deployment/$d" "$d=ghcr.io/you/mama-put/$(image_of $d):$TAG"
  if ! kubectl -n mama-put rollout status "deployment/$d" --timeout=5m; then
    kubectl -n mama-put rollout undo "deployment/$d"
    exit 1
  fi
done
```

The same order as `deploy.sh`: migrations first, as a **Job** that must complete before anything else changes; then each Deployment, waiting for its rollout; and `rollout undo` if a rollout doesn't finish (a pod that never becomes ready stops it, because `maxUnavailable: 0` keeps the old pods serving). The expand-and-contract rules from CI and Deployment 3 still apply: old and new pods run side by side during every rollout.

## The Python in this lesson
<!-- bite: 20ea2834-ff2d-4d67-aca2-af504a561455 -->

No new Python either — YAML manifests and kubectl — and two honest touchpoints:

1. **Probes hit the public port's `/readyz` (8000)**: this stack's health routes were never split onto an admin port, so Kubernetes probes the same endpoints Compose healthchecks and Caddy's checks use. One definition of ready, three consumers.
2. **Secrets arrive as files** (`*_FILE` in `Settings`, Production Config 1): pods mount the Secret read-only at `/run/secrets`; nothing secret-shaped appears in the pod spec env, which is visible to anyone who can describe the pod.

## Your project so far
<!-- bite: e2110673-9c56-42d5-b659-b052a2754c40 -->

```text
mama-put/
├── k8s/                                 ← NEW
│   ├── config.yaml                      ← namespace mama-put, ConfigMap (private data addresses)
│   ├── api.yaml                         ← Deployment (spread, probes on :8000, preStop, resources), headless Service, PDB, HPA (max 7)
│   ├── gateway.yaml · worker.yaml · notifications.yaml
│   ├── ingress.yaml · cluster-issuer.yaml · traefik-config.yaml   ← TLS by cert-manager, PROXY protocol trusted
│   ├── migrate-job.yaml                 ← one Job per release
│   └── deploy-rbac.yaml                 ← CI's service account: update Deployments, create Jobs, nothing else
├── .github/workflows/ci.yml             ← deploy job uses kubectl, not SSH
└── RUNBOOK.md                           ← draining a node, rolling back, where the Secret comes from
```

Only the new and changed files are shown. `deploy.sh`, `roll.sh`, `compose.prod.yaml` and the Caddyfile stay in the repository until the old VPS is switched off, then go.

## Common mistakes
<!-- bite: 28863b92-b463-428c-9bf0-e2e9809d4713 -->

1. **Readiness and liveness on the same check.** A database outage then restarts every pod in a loop. Liveness asks only "is this process stuck?".
2. **No spread rule.** The scheduler may put all three copies on one node, and you're back to one server.
3. **No `preStop` wait.** Pods stop while the gateway still sends them requests for up to its 5-second DNS interval.
4. **A grace period shorter than sleep + drain.** Kubernetes kills the pod mid-request (10 + 25 > 30 is the worked failure).
5. **CPU limits on single-loop services.** They pause the process mid-request when reached. Request CPU; limit memory.
6. **CI with permission to read Secrets.** A leaked deploy token would then leak every password too. The deploy RBAC role cannot read Secrets, full stop.

## Check your understanding
<!-- bite: 102fb43f-9414-4359-bf8b-d2d36f3f8879 -->

Try each one before you open the answer.

1. <!-- q: mcq id="36e43741" -->
   A Deployment has 4 replicas, `maxSurge: 1` and `maxUnavailable: 0`. During a rolling update, what's the fewest ready pods and the most pods in all?

   - [x] At least 4 ready, at most 5 in all
   - [ ] At least 3 ready, at most 4 in all
   - [ ] At least 4 ready, at most 8 in all
   - [ ] At least 3 ready, at most 5 in all

   <details><summary>Answer</summary>

   At least 4 ready (`maxUnavailable: 0` never goes below the replica count) and at most 5 (`maxSurge: 1` allows one extra). Each step adds a new pod, waits for it to be ready, then removes an old one — the diagram asserts the 3-replica walk (min 3 ready, max 4 total) and the 4-replica bounds (4 and 5).

   </details>

2. <!-- q: mcq id="0295cc71" -->
   A pod has `preStop` sleeping 10 seconds, its app's shutdown deadline is 25 seconds, and `terminationGracePeriodSeconds` is 30. A slow request is still running when the app reaches its deadline. What happens?

   - [x] Kubernetes kills the pod at 30 s, before the app's deadline, so the request is cut off
   - [ ] The request finishes, because the app has 25 seconds
   - [ ] Kubernetes waits for the request
   - [ ] The preStop sleep is skipped to save time

   <details><summary>Answer</summary>

   The grace period counts from the start, sleep included: 10 + 25 = 35 seconds is more than 30, so Kubernetes sends SIGKILL at 30 s, when the app still thinks it has 5 seconds left. Make the grace period longer than the sleep plus the deadline (ours: 5 + 20 = 25 < 30).

   </details>

3. <!-- q: open id="306fa6ed" -->
   Why does the API use a **headless** Service instead of an ordinary one, and what code did that let you keep?

   <details><summary>Answer</summary>

   A headless Service makes the name `api` return every ready pod's address, like Docker's network alias did. That let the gateway's `Upstreams` (asyncio DNS every 5 s, readiness checks, fewest in flight), notifications' gRPC `dns:///api:50051` round-robin and Prometheus's `dns_sd_configs` move to Kubernetes unchanged. An ordinary Service hides the pods behind one address, so the gateway couldn't choose the least busy copy.

   </details>

4. <!-- q: mcq id="3bc47d24" -->
   The PodDisruptionBudget says `minAvailable: 2` for the API's 3 pods. You drain node-1 and node-2 one after the other, straight away. What happens to node-2's drain?

   - [x] It waits until node-1's API pod has been replaced elsewhere and is ready
   - [ ] It takes node-2's API pod at once, leaving 1
   - [ ] It fails permanently
   - [ ] It ignores the budget because draining is planned

   <details><summary>Answer</summary>

   It waits. After node-1's drain, 2 API pods are ready while the third is being started elsewhere. Evicting node-2's pod would leave 1, below the budget, so the drain holds until the replacement is ready, then continues.

   </details>

5. <!-- q: open id="49baa193" -->
   Why is the autoscaler's `maxReplicas` 7 in this stack?

   <details><summary>Answer</summary>

   It is Scaling Out 2's recomputed connection budget for *this* stack: pools of 10 per API copy (batch 2's `create_pool(max_size=10)`), worker 10 + notifications 10, gateway 0, against 97 usable connections (100 − 3 superuser reserve). Seven copies use 90; an eighth needs 100 and can never connect. Scaling past 7 needs PgBouncer or a bigger budget first — not more pods.

   </details>

## Practice
<!-- bite: 7917d89c-4ec5-489e-aba7-48becd226bd9 -->

1. Install cert-manager and its `ClusterIssuer` (with Let's Encrypt's staging service first), and the Traefik config for the PROXY protocol.
2. Write `k8s/` and apply it. Check the API pods are on three different nodes with `kubectl -n mama-put get pods -o wide`.
3. Run k6's lunch rush and, during it, a rollout of the API with a new tag. Then `kubectl drain` one node.
4. Switch CI's deploy job to `kubectl` with the limited service account, and deploy a version whose readiness always fails, to watch `rollout undo`.
5. Move DNS over (the DNS and TLS lesson's TTL steps, with the records now in Terraform), and switch off the old VPS when its log goes quiet.

**Done when** the API's pods run on three nodes; a rollout and a drain during the lunch rush both finish with zero failed requests in k6's report; powering off one node in the provider's website causes no failed requests either; a broken release is rolled back by CI by itself; and `https://api.mamaput.example` shows a certificate issued through cert-manager.

## The end of the road, and the start of the next
<!-- bite: b0c6377d-4880-4d63-b583-ee8e96624630 -->

Look at where Mama Put API started, in Your First FastAPI Server: one file, one route, "Mama Put is open!".

It's now a production system. A REST API with one response shape, validation, problem details, pagination, filtering, search, sorting, field selection, two versions side by side, and OpenAPI docs. Transactions at the right isolation, and indexes chosen by reading plans. Accounts with hashed passwords, rotating refresh tokens, a written permission policy, reset links and sessions that end when they should. Security headers, CORS, rate limits and safe uploads. Idempotent orders that can't happen twice, and a last plate that goes to exactly one customer. Payments through Paystack with a ledger, refunds and daily reconciliation; verified webhooks in and signed webhooks out. Background jobs and a scheduler you can trust, a cache that stays honest, short links, a live kitchen screen and a rider chat. GraphQL for the phone app, gRPC between services, and an MCP server that lets AI assistants order safely for real people. Services that talk through an outbox and a broker, call each other with deadlines, retries and circuit breakers, coordinate deliveries as a saga, and build read models from events. Logs, metrics, traces, profiles, load tests, SLOs, chaos experiments, and your own scenarios as tests. Three copies behind a gateway, behind Caddy, a read replica, tables that age by the month, a name with a padlock, and a cluster on servers built from files, deployed and rolled back by a pipeline.

None of the ideas in these lessons belong to FastAPI. Validation at the door, rules in services, one error shape, conditional updates for races, idempotency keys, the outbox, deadlines, readiness, draining, read-your-own-writes: they're the same in every framework and every language. FastAPI was just the place we built them this time. The other framework subjects — Express, Axum, NestJS, net/http — build the **same** Mama Put API, in their own style, so you can see which parts are the framework and which parts are simply good backend engineering. This FastAPI subject is complete: 97 lessons, one system, readable from the first `uvicorn` command to a three-node cluster rolling itself forward.

## Related
<!-- bite: f00107af-1bc8-4ea8-b078-23e6c848f3db -->

- [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]] in the core: pods, Deployments and Services
- [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]] in the core: probes, rolling updates and limits
- [[devops/10-orchestration/01-kubernetes|Kubernetes]] in DevOps: the cluster in depth
- [[backend/frameworks/fastapi/08-production/096-kubernetes-and-terraform-1|Previous: Kubernetes and Terraform 1]]

## About this lesson
<!-- bite: e54ab193-925c-44c1-bc21-036aa6a4983e -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/097-kubernetes-and-terraform-2|Kubernetes and Terraform 2]] in FastAPI/Kubernetes idiom, and not run. This lesson closes the FastAPI subject (96 of 96); there is no Next lesson — the end-of-the-road section names the sibling framework subjects (Express, Axum, NestJS, net/http) as the same system built again, per the slot text. Adaptations pinned: probes hit this stack's **public port 8000** (`/readyz`/`/livez` from Production Config 1 — not an admin port as in net/http, not Axum's 8080), metrics stay on the internal 9464/9465; the **headless Service** preserves Scaling Out 1's discovery contract (gateway `getaddrinfo` + least-in-flight, notifications' `dns:///api:50051` round-robin, Prometheus `dns_sd_configs` unchanged); secrets arrive as mounted files read through pydantic-settings `_FILE` (Production Config 1), never env-listed; the autoscaler's `maxReplicas: 7` is **this stack's recomputed budget** (pools of 10 per copy from batch 2, worker+notifications 20, 97 usable — Scaling Out 2's arithmetic, not a carried-over constant); rolling bounds (3 replicas: never below 3 ready, never above 4 total; 4 replicas: 4/5) and the pod-stop budget (5 s preStop + 20 s drain = 25 s < 30 s grace; the 10+25 failure) are asserted from the shared Express models. Live-check risks: manifest validity against the installed Kubernetes/traefik/cert-manager versions (text-only here), headless-Service DNS propagation timing into the gateway's 5-second loop, HPA metrics wiring to the CPU requests, and `rollout undo` behaviour under `maxUnavailable: 0`.
- **Level:** Advanced. Lesson 97, part 2 of 2 on Kubernetes and Terraform — and the final lesson of the FastAPI subject — in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the API as a spread Deployment probed on the public 8000 `/readyz`, the headless Service preserving gateway/gRPC/Prometheus discovery, cert-manager TLS behind Traefik with PROXY protocol, rolling updates and polite pod stops inside the grace budget, disruption budgets, budget-bounded autoscaling, least-privilege CI deploys with kubectl and rollout undo, and the end of the road.
