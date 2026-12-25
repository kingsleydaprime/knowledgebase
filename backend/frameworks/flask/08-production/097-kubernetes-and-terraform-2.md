---
id: d61bbd7d-b688-4fc1-8cb9-1bee1c000513
---

# Kubernetes and Terraform 2: Mama Put on Kubernetes

**Kubernetes is a cluster operating system: you describe desired state (3 replicas of this image, spread across nodes, behind a Service), and controllers converge reality to it — scheduling pods, replacing dead ones, rolling versions, and removing terminated pods from DNS before they stop.**

## Before you start
<!-- bite: 396e8a31-ef9c-4d04-b556-16fce9ef4834 -->

You should have the Terraform estate from [[backend/frameworks/flask/08-production/096-kubernetes-and-terraform-1|Kubernetes and Terraform 1]], the gateway discovery/checking from [[backend/frameworks/flask/08-production/088-scaling-out-1|Scaling Out 1]], the connection budget from [[backend/frameworks/flask/08-production/089-scaling-out-2|Scaling Out 2]], health endpoints from [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], and settings/secrets from Production Config and Docker 1's `secrets_dir`.

After this lesson you will be able to:

1. Run the API as a Deployment spread across nodes, probed on **this stack's `/readyz` and `/livez`** (port 8000), with preStop draining inside the grace period — with the threaded pod arithmetic carried into the resource requests.
2. Keep gateway discovery, gRPC round-robin and Prometheus scraping unchanged via a **headless Service**.
3. Bound autoscaling by this stack's Kubernetes connection budget, roll out with `maxUnavailable: 0`, deploy from CI with a least-privilege service account — and close the subject honestly.

## What Kubernetes does
<!-- bite: 1efbadf6-5495-4ee1-9738-84d0c26c1e6f -->

The cluster exists: three nodes, a load balancer, DNS. Now Mama Put itself has to run on it — spread across nodes, rolled out without dropping, stopped politely, scaled within its connection budget, and deployed by CI with a service account that can do almost nothing else. And then we're done: this is the last lesson of the Flask subject. Our Compose file described services on one machine; Kubernetes describes the same services as intentions the cluster keeps true across three.

This is part 2 of 2, and the final lesson of the Flask subject. The same apps, images, probes, gateway thread loops and budgets move over almost unchanged — which is the point: the contracts built in earlier parts (readiness, DNS discovery, fewest-in-flight, `SKIP LOCKED` claims) were already the Kubernetes shape.

## Where we stopped
<!-- bite: da4882b8-7a20-4d8c-aeb6-648ba581b113 -->

Terraform 1 built the estate: three k3s server nodes, two data servers (Postgres primary + replica, both Redis, MinIO), a load balancer with PROXY protocol, DNS at TTL 300. One server still serves production. Losing that server loses everything, and every deploy is `roll.sh` by hand.

## Terms used in this lesson
<!-- bite: 00ddcb4f-dcd3-4a4f-b7f5-b7a85e6628ef -->

1. **Pod**: This is the smallest runnable unit: one container (here, one app) plus its pause companion, scheduled on one node.
2. **Deployment**: This is the controller that keeps N replicas of a pod template running, rolling them safely on image change.
3. **Headless Service**: This is a Service with no cluster IP: its DNS name returns every *ready* pod's address — Docker's alias, promoted (see Step 3).
4. **PodDisruptionBudget (PDB)**: This is the floor on available replicas Kubernetes must respect during voluntary disruptions (drains, rollouts it initiates).
5. **preStop hook**: This is a command run before SIGTERM when a pod terminates; here, a 5-second sleep that lets DNS caches notice the pod is leaving.

## Step 1: settings and secrets — secret files, this subject's way
<!-- bite: 919174e2-ce04-4190-a426-dc83d1185fef -->

Everything goes in a namespace, `mama-put`. Settings that aren't secret go in a **ConfigMap**; passwords and keys in a **Secret**, made from the production env file without it ever touching git:

```bash
kubectl create namespace mama-put
kubectl -n mama-put create secret generic mama-put-secrets --from-env-file=prod.env
kubectl -n mama-put apply -f k8s/config.yaml
```

`k8s/config.yaml` holds what Compose had in `environment:`, with the data servers' private addresses: `DATABASE_URL` points at `10.0.1.20`, `DATABASE_READ_URL` at `10.0.1.21` ([[backend/frameworks/flask/08-production/090-read-replicas-and-partitioning-1|lesson 090]]'s replica). A Secret is only base64-encoded, not encrypted, so who may read it matters: CI's account (Step 7) can't.

In this subject the secret values reach the apps the Production Config and Docker 1 way — and here the sibling subjects' way must *not* be copied: there is no automatic `_FILE` environment convention in this stack's settings library ([[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]] verified its absence and the directory mechanism instead). Pods mount the Secret as files at `/run/secrets`, and each app's `Settings` is built with that directory as its `secrets_dir`, so a file named by the field (`/run/secrets/jwt_secret`) supplies the `SecretStr` field — no secret ever appears in a container's environment listing. The settings model doesn't change shape — only where its values physically arrive.

## Step 2: the API as a Deployment
<!-- bite: 29dcbd29-7776-4ff4-ba7c-292d5f9f7808 -->

`k8s/api.yaml` (the `IMAGE_TAG` placeholder is replaced by CI at deploy time, Step 7):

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
      terminationGracePeriodSeconds: 45
      topologySpreadConstraints:
        - { maxSkew: 1, topologyKey: kubernetes.io/hostname, whenUnsatisfiable: DoNotSchedule,
            nodeTaintsPolicy: Honor, labelSelector: { matchLabels: { app: api } } }
      containers:
        - name: api
          image: ghcr.io/you/mama-put/api:IMAGE_TAG
          ports: [{ containerPort: 8000 }, { containerPort: 50051 }]
          envFrom: [{ configMapRef: { name: mama-put-config } }]
          env: [{ name: BEHIND_PROXY_HOPS, value: "2" }]
          volumeMounts: [{ name: secrets, mountPath: /run/secrets, readOnly: true }]
          readinessProbe: { httpGet: { path: /readyz, port: 8000 }, periodSeconds: 2, failureThreshold: 1 }
          livenessProbe: { httpGet: { path: /livez, port: 8000 }, periodSeconds: 10, failureThreshold: 3 }
          lifecycle: { preStop: { sleep: { seconds: 5 } } }
          resources:
            requests: { cpu: 1000m, memory: 512Mi }
            limits: { memory: 1Gi }
      volumes: [{ name: secrets, secret: { secretName: mama-put-secrets } }]
```

The probe pins, stated for this stack (not borrowed): **public `8000`**, paths `/readyz` and `/livez` exactly as Production Config and Docker 1 defined them — this subject's health routes were never split onto a second port, and `/metrics` lives on the same 8000 (Observability 2), so Prometheus scrapes the same port the probes hit and Kubernetes never probes metrics.

The threaded arithmetic rides along in the resources, and it is this subject's own: one pod runs the image's `CMD` unchanged — gunicorn `-w 4 --threads 4` — so **one pod is 4 worker processes × 4 threads = 16 concurrent requests**, 48 across the 3 starting replicas, 96 at the autoscaler's ceiling of 6 (Step 6). The CPU request of 1000m reserves a core-equivalent per pod for its four GIL-bound worker processes to contend over — scheduling fairness, not capacity; capacity is the thread count you just counted. Memory requests 512Mi with a 1Gi limit: a leaking worker (Profiling's leak) is restarted at the limit instead of starving its neighbours. There is no CPU *limit* on purpose: a limit throttles the cgroup mid-request when reached, turning CPU pressure into mysterious stalls across all sixteen threads; the request is enough to place pods fairly.

1. **`topologySpreadConstraints`**: at most one more API pod on any node than on another, so three copies land on three nodes. Losing a node loses one copy, not all three. `nodeTaintsPolicy: Honor` leaves out nodes that are being drained or have died; without it, an empty drained node would still count, and a replacement pod could never be placed without breaking the rule.
2. **Two probes, Production Config and Docker 1's two checks.** Readiness every 2 seconds decides whether a pod gets traffic; liveness, more patiently, decides whether to restart it. A Postgres outage fails readiness, not liveness, so pods wait instead of restarting in a loop.

## Step 3: the Service the gateway already understands
<!-- bite: c8944d7f-d0ad-4b79-ac5a-3b95ee98bb16 -->

```yaml
apiVersion: v1
kind: Service
metadata: { name: api, namespace: mama-put }
spec:
  clusterIP: None                      # headless: DNS returns the ready pods' addresses
  selector: { app: api }
  ports: [{ name: http, port: 8000 }, { name: grpc, port: 50051 }]
```

A normal Service would give `api` one address and share connections out behind it. A **headless** one makes the name `api` return the address of every **ready** pod. That's exactly what Docker's alias did in Scaling Out 1, so three pieces of code move over without a change: the gateway's `Upstreams` (sync `getaddrinfo` in its thread every 5 s, `/readyz` checks every 2 s, fewest parked threads under its lock), notifications' gRPC `dns:///api:50051` round-robin, and Prometheus's `dns_sd_configs` (now scraping `api:8000` per pod, instance- and pid-labelled as before). A pod that fails readiness disappears from the name, which the gateway also checks for itself.

The gateway is a Deployment with 2 replicas, spread the same way, behind an ordinary Service `gateway` on port 8080, probed on its own `/health`. Worker and notifications are Deployments of 2 each, and both are safe at two for reasons this subject already proved: the worker's loops claim rows with `SKIP LOCKED` (Scaling Out 2's audit), so two workers claim disjoint work; notifications' consumer loop runs in a Redis Streams consumer group (Splitting Out 3), built for several members. Remember those replica counts for Step 6 — they are in its budget.

## Step 4: the front door
<!-- bite: 3ad5d227-a69d-4f1c-bf55-a0bc3dda583f -->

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

Traefik is told, in k3s's `HelmChartConfig` for it, to accept the **PROXY protocol** from the load balancer's private range (`10.0.0.0/16`), so the customer's real address arrives in `X-Forwarded-For`. Traefik replaces Caddy as the one proxy in front of the gateways, so `BEHIND_PROXY_HOPS` stays 1 for the gateway and 2 for the API — the hop arithmetic from DNS and TLS survives the platform change unchanged.

## Step 5: rolling out, and stopping a pod politely
<!-- bite: c40a1d56-53ca-4e86-9d7f-f6c7f43138a2 -->

With `maxSurge: 1` and `maxUnavailable: 0`, Kubernetes starts one new pod, waits for it to be ready, then stops one old one, and repeats:

![A rolling update with 3 replicas, maxSurge 1 and maxUnavailable 0: the steps run (3,0) (3,1) (2,1) (2,2) (1,2) (1,3) (0,3); there are never fewer than 3 ready pods and never more than 4 pods in all; stopping a pod sleeps 5 seconds in preStop, then the graceful drain with its 30-second timeout starts, and 5 plus 30 is 35 seconds inside the 45-second grace period.](../../../images/fl11b-k8s-rolling.svg)

That's `roll.sh`, done by Kubernetes, and a little better: it adds before it removes, so there are always 3 ready, not 2. It costs room for one extra pod, which the nodes' spare capacity must allow.

Stopping a pod has one trap, and this subject's numbers differ from the lifespan subjects' — pinned aloud: Kubernetes removes the pod from the Service and sends it SIGTERM **at the same moment**, and the gateway only re-reads `api` every 5 seconds. Without help, the pod would start shutting down while the gateway still sends it requests. The `preStop` sleep is the help. Then SIGTERM runs Production Config and Docker 1's shutdown: readiness flips off (no lifespan exists to do it — the guarded signal handler does), gunicorn drains in-flight requests within its `--graceful-timeout 30` from the Dockerfile, and the ordered `atexit` closes gRPC, clients, pool last. The budget is therefore **5 s preStop + 30 s graceful drain = 35 s**, and `terminationGracePeriodSeconds` is **45**, not the 30 the Compose file uses — a 30-second grace here would SIGKILL the pod at 30 s, five seconds before its own drain deadline, mid-request. (Compose's 30-second `stop_grace_period` has no preStop on top of it, which is why the same number survives there and not here.) The walk, bounds and this sum are asserted in this batch's diagram script.

## Step 6: surviving a node, the disruption budget, and autoscaling — with this stack's Kubernetes numbers
<!-- bite: e77e08a3-03b1-4e42-a73d-872fb3b534a0 -->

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
  maxReplicas: 6
  metrics: [{ type: Resource, resource: { name: cpu, target: { type: Utilization, averageUtilization: 70 } } }]
```

1. **The disruption budget**: when you empty a node for an upgrade (`kubectl drain node-2`), Kubernetes won't take away an API pod if that would leave fewer than 2 ready. Planned maintenance becomes as invisible as a deploy.
2. **The autoscaler** adds copies when average CPU passes 70% of what they requested (700m of each pod's 1000m request), and removes them when it's quiet. **`maxReplicas: 6` is this stack's Kubernetes number, recomputed — not the Compose ceiling of 7 from Scaling Out 2.** The pools didn't change (12 connections per API pod at most: 4 workers × `DB_POOL_MAX` 3), but the *other* services' replica counts did: two workers (2 × 5 = 10) and two notifications (2 × 2 workers × 3 = 12) now claim 22, not 11. So: 3 pods use 36 + 22 = **58** of 97; six pods use 72 + 22 = **94**; a seventh needs 84 + 22 = **106 > 97** and can never connect. Six is the ceiling here, derived from Kubernetes' own replica counts, asserted in the diagram script. Scaling past it needs PgBouncer or a bigger budget first — not more pods.

When a node **dies**, its API pod's address drops out of `api` as soon as its readiness checks stop answering, and the other two copies serve. Kubernetes waits about 5 minutes before deciding the node is gone for good and starting replacements elsewhere, in case it's only a short network blip. Three copies across three nodes are what make those 5 minutes calm.

## Step 7: deploying from CI, with kubectl
<!-- bite: 0e6bb145-6eca-46ea-8d21-d8634543db85 -->

The `deploy` job from CI and Deployment 2 stops using SSH. It gets a kubeconfig for a **service account** (`k8s/deploy-rbac.yaml`) whose Role, scoped to the `mama-put` namespace only, may update Deployments, create and read Jobs, and read rollout status: it can't read Secrets, and it can't touch other namespaces — a leaked deploy token then leaks no password, full stop:

```yaml
apiVersion: v1
kind: ServiceAccount
metadata: { name: ci-deploy, namespace: mama-put }
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: { name: ci-deploy, namespace: mama-put }
rules:
  - apiGroups: [apps]
    resources: [deployments]
    verbs: [get, patch, update]
  - apiGroups: [batch]
    resources: [jobs]
    verbs: [create, get]
  - apiGroups: [""]
    resources: [pods]
    verbs: [get, list]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: { name: ci-deploy, namespace: mama-put }
subjects: [{ kind: ServiceAccount, name: ci-deploy, namespace: mama-put }]
roleRef: { kind: Role, name: ci-deploy, apiGroup: rbac.authorization.k8s.io }
```

```bash
TAG="${GITHUB_SHA}"
sed "s/IMAGE_TAG/$TAG/" k8s/migrate-job.yaml | kubectl -n mama-put apply -f -      # Job migrate-$TAG
kubectl -n mama-put wait --for=condition=complete "job/migrate-$TAG" --timeout=5m

for spec in "api api" "gateway gateway" "notifications notifications" "worker api"; do
  set -- $spec
  kubectl -n mama-put set image "deployment/$1" "$1=ghcr.io/you/mama-put/$2:$TAG"
  if ! kubectl -n mama-put rollout status "deployment/$1" --timeout=5m; then
    kubectl -n mama-put rollout undo "deployment/$1"
    exit 1
  fi
done
```

(The worker rides the api image, so its Deployment sets the same image under its own name.) The same order as `deploy.sh`: migrations first, as a **Job** running this subject's `scripts/migrate.py` as migrator, which must complete before anything else changes; then each Deployment, waiting for its rollout; and `rollout undo` if a rollout doesn't finish (a pod that never becomes ready stops it, because `maxUnavailable: 0` keeps the old pods serving). The expand-and-contract rules from CI and Deployment 3 still apply: old and new pods run side by side during every rollout.

## The Python in this lesson
<!-- bite: 7114bfcf-a501-40dd-8423-b5f94f1c98a9 -->

No new Python either — YAML manifests and kubectl — and two honest touchpoints:

1. **Probes hit the public port's `/readyz` (8000)**: this stack's health routes were never split onto an admin port, so Kubernetes probes the same endpoints Compose healthchecks, Caddy's checks and the gateway's checks use. One definition of ready, four consumers.
2. **Secrets arrive as files** (`secrets_dir` in `Settings`, Production Config and Docker 1): pods mount the Secret read-only at `/run/secrets`; nothing secret-shaped appears in the pod spec env, which is visible to anyone who can describe the pod. (Not the siblings' `_FILE` env convention — pinned in Step 1.)

## Your project so far
<!-- bite: eb547d8a-91b9-49ea-8317-5378223fbe3d -->

```text
mama-put/
├── k8s/                                 ← NEW
│   ├── config.yaml                      ← namespace mama-put, ConfigMap (private data addresses)
│   ├── api.yaml                         ← Deployment (spread, probes on :8000, preStop, threaded resources), headless Service, PDB, HPA (max 6)
│   ├── gateway.yaml · worker.yaml · notifications.yaml
│   ├── ingress.yaml · cluster-issuer.yaml · traefik-config.yaml   ← TLS by cert-manager, PROXY protocol trusted
│   ├── migrate-job.yaml                 ← one Job per release
│   └── deploy-rbac.yaml                 ← CI's service account: update Deployments, create Jobs, nothing else
├── .github/workflows/ci.yml             ← deploy job uses kubectl, not SSH
└── RUNBOOK.md                           ← draining a node, rolling back, where the Secret comes from
```

Only the new and changed files are shown. `deploy.sh`, `roll.sh`, `compose.prod.yaml` and the Caddyfile stay in the repository until the old VPS is switched off, then go.

## Common mistakes
<!-- bite: f4122183-a10d-496e-9ce0-52677009e6a9 -->

1. **Readiness and liveness on the same check.** A database outage then restarts every pod in a loop. Liveness asks only "is this process stuck?".
2. **No spread rule.** The scheduler may put all three copies on one node, and you're back to one server.
3. **No `preStop` wait.** Pods stop while the gateway still sends them requests for up to its 5-second DNS interval.
4. **A grace period shorter than sleep + drain.** Kubernetes kills the pod mid-request — here 5 + 30 = 35 inside 45 is the worked pairing, and a Compose-copied 30 would kill it at 30 s.
5. **CPU limits on threaded services.** Cgroup CPU throttling pauses threads mid-request when a limit is hit. Request CPU; limit memory.
6. **CI with permission to read Secrets.** A leaked deploy token would then leak every password too. The deploy RBAC role cannot read Secrets, full stop.
7. **Borrowing an autoscaler ceiling.** Six here, seven in Compose, other numbers in other subjects — the ceiling is your pools times your replica counts, recomputed per platform, never copied.

## Check your understanding
<!-- bite: ecc80bc2-45cd-429d-a454-adf39e8bfc00 -->

Try each one before you open the answer.

1. <!-- q: mcq id="02f27023" -->
   A Deployment has 4 replicas, `maxSurge: 1` and `maxUnavailable: 0`. During a rolling update, what's the fewest ready pods and the most pods in all?

   - [x] At least 4 ready, at most 5 in all
   - [ ] At least 3 ready, at most 4 in all
   - [ ] At least 4 ready, at most 8 in all
   - [ ] At least 3 ready, at most 5 in all

   <details><summary>Answer</summary>

   At least 4 ready (`maxUnavailable: 0` never goes below the replica count) and at most 5 (`maxSurge: 1` allows one extra). Each step adds a new pod, waits for it to be ready, then removes an old one — the diagram asserts the 3-replica walk (min 3 ready, max 4 total) and the 4-replica bounds (4 and 5).

   </details>

2. <!-- q: mcq id="d1527fbd" -->
   An API pod has `preStop` sleeping 5 seconds, the app's graceful drain timeout is 30 seconds, and `terminationGracePeriodSeconds` is 30 (copied from the Compose file). A slow request is still running at 30 seconds. What happens?

   - [x] Kubernetes kills the pod at 30 s, five seconds before the drain deadline, so the request is cut off
   - [ ] The request finishes, because the drain has 30 seconds
   - [ ] Kubernetes waits for the drain to finish
   - [ ] The preStop sleep is skipped to save time

   <details><summary>Answer</summary>

   The grace period counts from the start, sleep included: 5 + 30 = 35 seconds is more than 30, so Kubernetes sends SIGKILL at 30 s while the app thinks it has 5 seconds left. This lesson's pairing is 5 + 30 = 35 inside a 45-second grace.

   </details>

3. <!-- q: open id="c734c328" -->
   Why does the API use a **headless** Service instead of an ordinary one, and what code did that let you keep?

   <details><summary>Answer</summary>

   A headless Service makes the name `api` return every ready pod's address, like Docker's network alias did. That let the gateway's `Upstreams` (threaded `getaddrinfo` every 5 s, `/readyz` checks, fewest parked threads under its lock), notifications' gRPC `dns:///api:50051` round-robin and Prometheus's `dns_sd_configs` move to Kubernetes unchanged. An ordinary Service hides the pods behind one address, so the gateway couldn't choose the least busy copy.

   </details>

4. <!-- q: mcq id="de618ee4" -->
   The PodDisruptionBudget says `minAvailable: 2` for the API's 3 pods. You drain node-1 and node-2 one after the other, straight away. What happens to node-2's drain?

   - [x] It waits until node-1's API pod has been replaced elsewhere and is ready
   - [ ] It takes node-2's API pod at once, leaving 1
   - [ ] It fails permanently
   - [ ] It ignores the budget because draining is planned

   <details><summary>Answer</summary>

   It waits. After node-1's drain, 2 API pods are ready while the third is being started elsewhere. Evicting node-2's pod would leave 1, below the budget, so the drain holds until the replacement is ready, then continues.

   </details>

5. <!-- q: open id="51096b23" -->
   Why is the autoscaler's `maxReplicas` 6 here, when Scaling Out 2's Compose ceiling was 7?

   <details><summary>Answer</summary>

   Same pools (12 connections per API pod at most), different replica counts around them: on Kubernetes two workers (10) and two notifications (12) claim 22 connections, not Compose's 11. Six pods use 72 + 22 = 94 of 97 usable; a seventh needs 106 and can never connect. The ceiling is recomputed per platform, never carried over.

   </details>

## Practice
<!-- bite: adf147da-3d4a-4d19-b4c4-5215104f459c -->

1. Install cert-manager and its `ClusterIssuer` (with Let's Encrypt's staging service first), and the Traefik config for the PROXY protocol.
2. Write `k8s/` and apply it. Check the API pods are on three different nodes with `kubectl -n mama-put get pods -o wide`.
3. Run the load test's lunch rush and, during it, a rollout of the API with a new tag. Then `kubectl drain` one node.
4. Switch CI's deploy job to `kubectl` with the limited service account, and deploy a version whose readiness always fails, to watch `rollout undo`.
5. Move DNS over (the DNS and TLS lesson's TTL steps, with the records now in Terraform), and switch off the old VPS when its log goes quiet.

**Done when** the API's pods run on three nodes; a rollout and a drain during the lunch rush both finish with zero failed requests; powering off one node in the provider's website causes no failed requests either; a broken release is rolled back by CI by itself; and `https://api.mamaput.example` shows a certificate issued through cert-manager.

## The end of the road, and the start of the next
<!-- bite: 5aa2552f-1900-47d5-96fe-589acff56247 -->

Look at where Mama Put started, in Your First Flask Server: one file, one route, "Mama Put is open!".

It's now a production system. A REST API with one response shape, validation, problem details, pagination, filtering, search, sorting, field selection, two versions side by side, and OpenAPI docs. Transactions at the right isolation, and indexes chosen by reading plans. Accounts with hashed passwords, rotating refresh tokens, a written permission policy, reset links and sessions that end when they should. Security headers, CORS, rate limits and safe uploads. Idempotent orders that can't happen twice, and a last plate that goes to exactly one customer. Payments through Paystack with a ledger, refunds and daily reconciliation; verified webhooks in and signed webhooks out. Background jobs and a scheduler you can trust, a cache that stays honest, short links, a live kitchen screen and a rider chat. GraphQL for the phone app, gRPC between services, and an MCP server that lets AI assistants order safely for real people. Services that talk through an outbox and a broker, call each other with deadlines, retries and circuit breakers, coordinate deliveries as a saga, and build read models from events. Logs, metrics, traces, profiles, load tests, SLOs, chaos experiments, and your own scenarios as tests. Three copies behind a gateway, metrics summed across twelve processes, a connection budget recomputed per worker, a read replica with read-your-own-writes, tables that age by the month, a name with a padlock, and a cluster on servers built from files, deployed and rolled back by a pipeline.

None of the ideas in these lessons belong to Flask. Validation at the door, rules in services, one error shape, conditional updates for races, idempotency keys, the outbox, deadlines, readiness, draining, claims that make several workers safe: they're the same in every framework and every language. What was Flask's, all the way through, was the spelling: the application factory instead of a global app, threads and processes instead of a loop (occupancy instead of lag, locks instead of await-free stretches, `SKIP LOCKED` claims instead of single-threaded comfort), Werkzeug's specificity instead of registration order, a guarded signal handler and an ordered `atexit` instead of a lifespan, and secret files under `secrets_dir` instead of an invented suffix. Flask was just the place we built them this time. The other framework subjects — [[backend/frameworks/express/index|Express]], [[backend/frameworks/fastapi/index|FastAPI]], [[backend/frameworks/django/index|Django]] — build the **same** Mama Put API in their own style, so you can see which parts are the framework and which parts are simply good backend engineering. This Flask subject is complete: 97 numbered lessons (the optional ORM [[backend/frameworks/flask/02-the-core-backend/014a-sqlalchemy-1-the-menu-store|lesson 014a]]–[[backend/frameworks/flask/02-the-core-backend/014d-peewee-2-orders-relations-and-raw-sql|lesson 014d]] make 101 stops), one system, readable from the first `flask run` to a three-node cluster rolling itself forward. There is no next lesson here — the subject ends, honestly, at the cluster door, with the sibling subjects as the same road walked again.

## Related
<!-- bite: 43d23bf8-3a71-42ad-8cad-e985f2a793b5 -->

- [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]] in the core: pods, Deployments and Services
- [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]] in the core: probes, rolling updates and limits
- [[devops/10-orchestration/01-kubernetes|Kubernetes]] in DevOps: the cluster in depth
- [[backend/frameworks/flask/08-production/096-kubernetes-and-terraform-1|Previous: Kubernetes and Terraform 1]]

## About this lesson
<!-- bite: 4afe06c2-e034-4507-a962-0d0d0f8c05b1 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/097-kubernetes-and-terraform-2|Kubernetes and Terraform 2]] in Flask/Kubernetes idiom, and not run — no cluster tooling exists on the authoring machine (checked: `kubectl`, `kind`, `k3s`, `terraform` all absent), stated in the lesson's sequence and queued live. This lesson closes the Flask subject (96 of 97 numbered lessons; 101 stops with the four optional ORM lessons); there is no Next lesson — the end-of-the-road section names the sibling framework subjects (Express, FastAPI, Django) as the same system built again, per the slot text. Adaptations pinned: probes hit this stack's **public port 8000** (`/readyz`/`/livez` from Production Config and Docker 1 — not an admin port), metrics stay on the same 8000 (no internal metrics port in this subject); the **headless Service** preserves Scaling Out 1's discovery contract (gateway threaded `getaddrinfo` + `/readyz` checks + fewest parked threads under its lock, notifications' `dns:///api:50051` round-robin, Prometheus `dns_sd_configs` unchanged); secrets arrive as mounted files read through `secrets_dir` (Production Config and Docker 1) — **not** the siblings' `_FILE` env convention, whose absence in this stack's library was verified in [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]] and is pinned aloud here; resources carry the **threaded pod arithmetic** (one pod = the image's `-w 4 --threads 4` = 16 concurrent requests; CPU request 1000m, memory request/limit 512Mi/1Gi, no CPU limit), and the autoscaler's `maxReplicas: 6` is **this platform's recomputed budget** (12 per API pod, worker/notifications at 2 replicas claiming 22, 97 usable — 58 at three pods, 94 at six, a seventh at 106), differing from Scaling Out 2's Compose ceiling of 7 for the stated reason; rolling bounds (3 replicas: never below 3 ready, never above 4 total; 4 replicas: 4/5) and the pod-stop budget (**5 s preStop + 30 s gunicorn graceful drain = 35 s inside a 45 s grace** — this subject's drain timeout comes from the Dockerfile, not a lifespan deadline, so the grace differs from the siblings' 30 s) are asserted from this batch's diagram models in `scripts/diagrams/flask_batch11b.py`. No new documented routes: the pin stays **63**. Live risks queued: manifest validity against the installed Kubernetes/Traefik/cert-manager versions (text-only here), headless-Service DNS propagation into the gateway's 5-second loop, HPA metrics wiring to the CPU requests, `rollout undo` behaviour under `maxUnavailable: 0`, RBAC rule sufficiency for the deploy script, and a first local rehearsal with kind or k3s before any cloud apply.
- **Level:** Advanced. Part 2 of 2 on Kubernetes and Terraform — and the final lesson of the Flask subject — in [[backend/frameworks/flask/index|Flask]]. Covers the API as a spread Deployment probed on the public 8000 `/readyz` with threaded resource requests, the headless Service preserving gateway/gRPC/Prometheus discovery, cert-manager TLS behind Traefik with PROXY protocol, rolling updates and polite pod stops inside the grace budget, disruption budgets, budget-bounded autoscaling recomputed for Kubernetes' replica counts, least-privilege CI deploys with kubectl and rollout undo, and the end of the road.
