---
id: 1ba5026a-f6fc-42d4-8238-64e05d79a06c
---

# Kubernetes and Terraform 2: Mama Put on Kubernetes

**Kubernetes runs your containers across a group of machines and keeps them matching what you've written down: "three copies of the API, each with this much memory, ready when `/readyz` says so".**

## Before you start
<!-- bite: de7af8dc-fa71-4f75-942e-294116bcd73b -->

You should have the cluster, load balancer and data servers from [[backend/frameworks/net-http/08-production/097-kubernetes-and-terraform-1|Kubernetes and Terraform 1]], the gateway's `Upstreams` from [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]], the connection budget from [[backend/frameworks/net-http/08-production/090-scaling-out-2|Scaling Out 2]], the polite shutdown from [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]], and the pipeline from [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]].

The ideas are taught in the core's [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]] and [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]], and in depth in DevOps's [[devops/10-orchestration/01-kubernetes|Kubernetes]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Describe Mama Put's services as Kubernetes Deployments, Services, a Job and an Ingress.
2. Spread copies across nodes, and keep enough of them running through node maintenance.
3. Roll out a new version with no drop in ready copies, and stop a pod without losing requests.
4. Deploy from CI with `kubectl`, migrations first, and roll back when a rollout fails.

## What Kubernetes does
<!-- bite: acad22ea-c78c-4578-b58d-22f8d800e183 -->

Three nodes are up, in a cluster, with nothing on them. `deploy.sh` and `roll.sh` know how to replace copies one at a time on **one** machine. But who decides which node each copy runs on, notices when a node dies at lunchtime, and starts its copies somewhere else, before anyone has woken up? **When a copy crashes, a node dies or you change the image, it works out what to start and stop to get back to what you asked for.**

That's the difference from Compose. Compose starts what you list, on one machine, once. Kubernetes keeps checking, on every machine, forever. Its small `kubectl` command reads and writes those wishes; you rarely tell it **how**, only **what**.

## Where we stopped
<!-- bite: cd5e6d23-3d07-4fe8-a3d2-af3a0bf54aaa -->

The nodes, the data servers and the load balancer exist. Here's what runs on the nodes after this lesson:

![Mama Put on Kubernetes: the Ingress (Traefik, with cert-manager's certificate) sends traffic to the gateway Service; the gateway finds API pods through a headless Service; each Deployment keeps its pods running; migrations run as a Job before each rollout; settings come from a ConfigMap and a Secret; Postgres and Redis stay on their own servers](../../../images/nh-k8s-objects.svg)

Caddy retires: k3s comes with **Traefik** as its ingress, and **cert-manager** gets the Let's Encrypt certificate the way Caddy did.

## Think of it like this
<!-- bite: 7a4a4332-e682-44b0-8941-346bbf8a9a71 -->

Compose is Mama telling three cooks where to stand this morning. Kubernetes is a kitchen manager with a written rota: "three cooks on the stove, never two on the same burner". When one goes home sick, the manager calls in another without being asked, and when the new menu starts, swaps cooks one at a time so the stove is never short.

**Where the picture stops working.** A manager can ask a sick cook what's wrong. Kubernetes only knows what your probes tell it, so if `/readyz` lies, it will happily keep a broken copy at the stove.

## Terms used in this lesson
<!-- bite: b663e4e4-2b17-4a8c-a2cf-966a9f06a751 -->

1. **Pod**: This is one running copy: a container (sometimes a few) with its own address. Pods are replaced, never repaired.
2. **Deployment**: This is the wish "keep N pods of this image running", and the thing that rolls out a new image.
3. **Service**: This is a stable name for a set of pods. A **headless** Service has no address of its own; its DNS name returns the ready pods' addresses.
4. **Ingress**: This describes how traffic from outside reaches a Service: which host name, which certificate.
5. **Probe**: This is how Kubernetes asks a pod "are you alive?" (liveness) and "may I send you traffic?" (readiness).
6. **Namespace**: This is a named area of the cluster that holds one system's objects, with its own permissions.

## Step 1: settings and secrets
<!-- bite: 8d79ede0-3c4c-489f-aa26-be607e2f09a6 -->

Everything goes in a namespace, `mama-put`. Settings that aren't secret go in a **ConfigMap**; passwords and keys in a **Secret**, made from the production `.env` without it ever touching git:

```bash
kubectl create namespace mama-put
kubectl -n mama-put create secret generic mama-put-secrets --from-file=/run/secrets/api_database_url --from-file=/run/secrets/api_read_database_url --from-file=/run/secrets/jwt_secret
kubectl -n mama-put apply -f k8s/config.yaml
```

`k8s/config.yaml` (a ConfigMap) holds the plain settings Compose had in `deploy/*.env`, with the data servers' private addresses. The secrets keep net/http's `_FILE` shape: the Secret is mounted at `/run/secrets` in each pod (step 2), and its `api_database_url` file points at the primary on `10.0.1.20`, its `api_read_database_url` at the replica on `10.0.1.21`. A Secret is only base64-encoded, not encrypted, so who may read it matters: CI's account (step 7) can't.

## Step 2: the API as a Deployment
<!-- bite: 02b66246-7516-4dfd-96fb-0e9256047c7f -->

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
      volumes: [{ name: secrets, secret: { secretName: mama-put-secrets } }]
      containers:
        - name: api
          image: ghcr.io/you/mama-put/api:IMAGE_TAG
          ports: [{ containerPort: 8080 }, { containerPort: 50051 }, { containerPort: 9100 }]
          envFrom: [{ configMapRef: { name: mama-put-config } }]
          env: [{ name: DATABASE_URL_FILE, value: /run/secrets/api_database_url }, { name: DATABASE_READ_URL_FILE, value: /run/secrets/api_read_database_url }]
          volumeMounts: [{ name: secrets, mountPath: /run/secrets, readOnly: true }]
          readinessProbe: { httpGet: { path: /readyz, port: 9100 }, periodSeconds: 2, failureThreshold: 1 }
          livenessProbe: { httpGet: { path: /livez, port: 9100 }, periodSeconds: 10, failureThreshold: 3 }
          lifecycle: { preStop: { sleep: { seconds: 5 } } }
          resources:
            requests: { cpu: 250m, memory: 256Mi }
            limits: { memory: 512Mi }
```

1. **`topologySpreadConstraints`**: at most one more API pod on any node than on another, so three copies land on three nodes. This line is why the move from one server was worth it: losing a node loses one copy, not all three. `nodeTaintsPolicy: Honor` leaves out nodes that are being drained or have died; without it, an empty drained node would still count, and a replacement pod could never be placed without breaking the rule.
2. **Two probes, Production Config and Docker 1's two checks.** Readiness every 2 seconds decides whether a pod gets traffic; liveness, more patiently, decides whether to restart it. A Postgres outage fails readiness, not liveness, so pods wait instead of restarting in a loop.
3. **`resources`**: `requests` is what the scheduler reserves on a node; the memory `limit` restarts a pod that leaks (Profiling's leak) instead of letting it starve its neighbours. There's no CPU limit on purpose: a limit makes Kubernetes throttle the copy in the middle of requests when it's reached, which shows up as mysterious slow requests. The request is enough to place pods fairly.

## Step 3: the Service the gateway already understands
<!-- bite: 4bd38895-6460-48a4-be51-9f2c5e1f8891 -->

```yaml
apiVersion: v1
kind: Service
metadata: { name: api, namespace: mama-put }
spec:
  clusterIP: None                      # headless: DNS returns the ready pods' addresses
  selector: { app: api }
  ports: [{ name: http, port: 8080 }, { name: grpc, port: 50051 }, { name: metrics, port: 9100 }]
```

A normal Service would give `api` one address and share connections out behind it. A **headless** one makes the name `api` return the address of every **ready** pod. That's exactly what Docker's alias did in Scaling Out 1, so three pieces of code move over without a change: the gateway's `Upstreams` (looking up `api` every 5 s and choosing the least busy), notifications' gRPC `round_robin`, and Prometheus's `dns_sd_configs`. A pod that fails readiness disappears from the name, which the gateway also checks for itself.

The gateway is a Deployment with 2 replicas, spread the same way, behind an ordinary Service `gateway` on port 8080. Worker and notifications are Deployments of 2 each, which is safe because only one worker runs the scheduler and every scheduled job is safe to run twice ([[backend/frameworks/net-http/05-what-real-products-need/042-background-jobs-3|Background Jobs 3]]), and duplicated publishes from two relays are deduped by consumers ([[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]).

## Step 4: the front door
<!-- bite: 9ba14ba5-0762-4b1d-8441-f0f89144a958 -->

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

A `ClusterIssuer` named `letsencrypt` tells cert-manager to use Let's Encrypt with the HTTP-01 challenge through Traefik: the same dance as Caddy's, run by a different program. It renews with a third of the lifetime left, too, so the DNS and TLS lesson's expiry alert stays as it is.

Traefik is told, in k3s's `HelmChartConfig` for it, to accept the **PROXY protocol** from the load balancer's private range (`10.0.0.0/16`), so the customer's real address arrives in `X-Forwarded-For`. Traefik replaces Caddy as the one proxy in front of the gateways, so `ClientIP(hops)` stays 1 in the gateway and 2 in the API, as [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]] set them behind Caddy.

## Step 5: rolling out, and stopping a pod politely
<!-- bite: 9d7619d0-bfcd-4af9-9b9d-8ba44ca3b99f -->

With `maxSurge: 1` and `maxUnavailable: 0`, Kubernetes starts one new pod, waits for it to be ready, then stops one old one, and repeats:

![A rolling update with 3 replicas, maxSurge 1 and maxUnavailable 0: a new pod must be ready before an old one goes; there are never fewer than 3 ready pods and never more than 4 pods in all](../../../images/nh-k8s-rolling.svg)

That's `roll.sh`, done by Kubernetes, and a little better: it adds before it removes, so there are always 3 ready, not 2. It costs room for one extra pod, which the nodes' spare capacity must allow.

Stopping a pod has one trap. Kubernetes removes the pod from the Service and sends it SIGTERM **at the same moment**, and the gateway only re-reads `api` every 5 seconds. Without help, the pod would start shutting down while the gateway still sends it requests. The `preStop` sleep is the help:

![When Kubernetes stops an API pod: it leaves the headless Service at once; the preStop hook sleeps 5 s, long enough for the gateway's next 5-second lookup; then SIGTERM starts [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]]' shutdown with its own 20-s deadline; 5 + 20 = 25 s fits inside the 30-s grace period, after which Kubernetes would kill it](../../../images/nh-pod-stop.svg)

The grace period must cover both: the sleep **plus** the app's own shutdown deadline. If they add up to more than 30 seconds, Kubernetes kills the pod mid-request.

## Step 6: surviving a node, and maintenance
<!-- bite: ccca4312-1119-4783-bcb0-cb7ddb049f61 -->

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
2. **The autoscaler** adds copies when average CPU passes 70% of what they requested, and removes them when it's quiet. `maxReplicas: 7` isn't a guess: it's Scaling Out 2's connection budget. An eighth copy can't get Postgres connections.

When a node **dies**, its API pod's address drops out of `api` as soon as its readiness checks stop answering, and the other two copies serve. Kubernetes waits about 5 minutes before deciding the node is gone for good and starting replacements elsewhere, in case it's only a short network blip. Three copies across three nodes are what make those 5 minutes calm.

## Step 7: deploying from CI
<!-- bite: f39c1964-6e14-4025-9a7e-12ce002769d5 -->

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

## Your project so far
<!-- bite: 4867a4b5-92e4-4296-933e-587dfc5486fe -->

```text
mama-put/
├── k8s/                                 ← NEW
│   ├── config.yaml                      ← namespace mama-put, ConfigMap (private data addresses)
│   ├── api.yaml                         ← Deployment (spread, probes, preStop, resources), headless Service, PDB, HPA
│   ├── gateway.yaml · worker.yaml · notifications.yaml
│   ├── ingress.yaml · cluster-issuer.yaml · traefik-config.yaml   ← TLS by cert-manager, PROXY protocol trusted
│   ├── migrate-job.yaml                 ← one Job per release
│   └── deploy-rbac.yaml                 ← CI's service account: update Deployments, create Jobs, nothing else
├── .github/workflows/ci.yml             ← deploy job uses kubectl, not SSH
└── RUNBOOK.md                           ← draining a node, rolling back, where the Secret comes from
```

Only the new and changed files are shown. `deploy.sh`, `roll.sh`, `compose.prod.yaml` and the Caddyfile stay in the repository until the old VPS is switched off, then go.

## Common mistakes
<!-- bite: 7384b270-2a0b-479d-ba6e-2ffc66d8bf33 -->

1. **Readiness and liveness on the same check.** A database outage then restarts every pod in a loop. Liveness asks only "is this process stuck?".
2. **No spread rule.** The scheduler may put all three copies on one node, and you're back to one server.
3. **No `preStop` wait.** Pods stop while the gateway still sends them requests.
4. **A grace period shorter than the wait plus the shutdown.** Kubernetes kills the pod mid-request.
5. **CPU limits on Node services.** They pause the process mid-request when reached. Request CPU; limit memory.
6. **CI with permission to read Secrets.** A leaked deploy token would then leak every password too.

## Check your understanding
<!-- bite: 8d248853-20a2-4b9d-8e7c-9a85586ab1e1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="083c152c" -->
   A Deployment has 4 replicas, `maxSurge: 1` and `maxUnavailable: 0`. During a rolling update, what's the fewest ready pods and the most pods in all?

   - [x] At least 4 ready, at most 5 in all
   - [ ] At least 3 ready, at most 4 in all
   - [ ] At least 4 ready, at most 8 in all
   - [ ] At least 3 ready, at most 5 in all

   <details><summary>Answer</summary>

   At least 4 ready (`maxUnavailable: 0` never goes below the replica count) and at most 5 (`maxSurge: 1` allows one extra). Each step adds a new pod, waits for it to be ready, then removes an old one.

   </details>

2. <!-- q: mcq id="3218c03a" -->
   A pod has `preStop` sleeping 10 seconds, its app's shutdown deadline is 25 seconds, and `terminationGracePeriodSeconds` is 30. A slow request is still running when the app reaches its deadline. What happens?

   - [x] Kubernetes kills the pod at 30 s, before the app's deadline, so the request is cut off
   - [ ] The request finishes, because the app has 25 seconds
   - [ ] Kubernetes waits for the request
   - [ ] The preStop sleep is skipped to save time

   <details><summary>Answer</summary>

   The grace period counts from the start, sleep included: 10 + 25 = 35 seconds is more than 30, so Kubernetes sends SIGKILL at 30 s, when the app still thinks it has 5 seconds left. Make the grace period longer than the sleep plus the deadline.

   </details>

3. <!-- q: open id="ac6436bd" -->
   Why does the API use a **headless** Service instead of an ordinary one, and what code did that let you keep?

   <details><summary>Answer</summary>

   A headless Service makes the name `api` return every ready pod's address, like Docker's network alias did. That let the gateway's `Upstreams` (DNS every 5 s, readiness checks, fewest in flight), notifications' gRPC `round_robin` and Prometheus's `dns_sd_configs` move to Kubernetes unchanged. An ordinary Service hides the pods behind one address, so the gateway couldn't choose the least busy copy.

   </details>

4. <!-- q: mcq id="178303ca" -->
   The PodDisruptionBudget says `minAvailable: 2` for the API's 3 pods. You drain node-1 and node-2 one after the other, straight away. What happens to node-2's drain?

   - [x] It waits until node-1's API pod has been replaced elsewhere and is ready
   - [ ] It takes node-2's API pod at once, leaving 1
   - [ ] It fails permanently
   - [ ] It ignores the budget because draining is planned

   <details><summary>Answer</summary>

   It waits. After node-1's drain, 2 API pods are ready while the third is being started elsewhere. Evicting node-2's pod would leave 1, below the budget, so the drain holds until the replacement is ready, then continues.

   </details>

5. <!-- q: open id="31d90259" -->
   Why is the autoscaler's `maxReplicas` 7, not 20?

   <details><summary>Answer</summary>

   It comes from Scaling Out 2's connection budget: Postgres allows 97 usable connections, the worker and notifications use 20, and each API copy brings a pool of 10, so 7 copies fit and an eighth can't get connections. Scaling past that needs PgBouncer, or a bigger budget, first, not more pods.

   </details>

## Practice
<!-- bite: af89646a-ee85-4450-b81c-28d827654998 -->

1. Install cert-manager and its `ClusterIssuer` (with Let's Encrypt's staging service first), and the Traefik config for the PROXY protocol.
2. Write `k8s/` and apply it. Check the API pods are on three different nodes with `kubectl -n mama-put get pods -o wide`.
3. Run k6's lunch rush and, during it, a rollout of the API with a new tag. Then `kubectl drain` one node.
4. Switch CI's deploy job to `kubectl` with the limited service account, and deploy a version whose readiness always fails, to watch `rollout undo`.
5. Move DNS over (the DNS and TLS lesson's TTL steps, with the records now in Terraform), and switch off the old VPS when its log goes quiet.

**Done when** the API's pods run on three nodes; a rollout and a drain during the lunch rush both finish with zero failed requests in k6's report; powering off one node in the provider's website causes no failed requests either; a broken release is rolled back by CI by itself; and `https://api.mamaput.example` shows a certificate issued through cert-manager.

## The end of the road, and the start of the next
<!-- bite: b0161d38-fb82-4d7b-807b-35249fe3e5f0 -->

Okay!!!!! Look at where Mama Put API started: in [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]], a few lines of Go answering "Mama Put is open!".

Now it's a production system:

1. A menu, orders and customer accounts in PostgreSQL, with rules in the services, the last plate going to exactly one customer, and roles that decide who can do what.
2. A well-designed REST API with one response shape, pagination, filtering and sorting, two versions side by side, and OpenAPI docs generated into Go types.
3. Payments through Paystack that can't be counted twice, webhooks in and out, idempotency so retries are harmless, background jobs, a fail-open Redis cache, and a kitchen screen that updates live.
4. The same services behind GraphQL for the phone app, gRPC for our own services, and MCP for AI assistants that act for a customer and can never spend their money on a guess.
5. A second service for notifications, fed by an outbox and NATS, calling back with deadlines, retries, circuit breakers and signed service tokens — and a gateway in front of both.
6. Logs, metrics and traces across every service, typed config, health checks, polite shutdown, 10 MB images, three copies behind the gateway, a read replica, tables that age by the month, a name with a padlock, and a pipeline that tests, publishes, deploys without dropping an order, and rolls back in one command — now on three nodes' servers built from files.

Almost all of it on Go's standard library, with small, focused packages only where the standard library really has nothing. That's the Go way, and you've now seen how far it goes. None of the ideas belong to net/http, either: validation at the door, rules in services, one error shape, conditional updates for races, idempotency keys, the outbox, deadlines, readiness, draining, read-your-own-writes — they're the same in every framework and every language.

What next? The same Mama Put API is built in [[backend/frameworks/chi/index|Chi]], a router that sits on top of everything you know here, and in [[backend/frameworks/gin/index|Gin]], a full framework that does more for you and asks you to do things its way. Building the same system again in each is the quickest way to see what a framework actually gives you, and what it costs.

**Next:** [[backend/frameworks/index|All frameworks]]. Pick another framework and build the same Mama Put API again, in its own style.

## Related
<!-- bite: 72503071-0bda-4048-8970-d9878895b2d6 -->

- [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]] in the core: pods, Deployments and Services
- [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]] in the core: probes, rolling updates and limits
- [[devops/10-orchestration/01-kubernetes|Kubernetes]] in DevOps: the cluster in depth
- [[backend/frameworks/net-http/index|net/http]]: all the lessons of this subject
- [[backend/frameworks/net-http/08-production/097-kubernetes-and-terraform-1|Previous: Kubernetes and Terraform 1]]

## About this lesson
<!-- bite: bdf4ccbf-b2e7-43b6-8f1e-76b3f5232b2c -->

- **Not run yet:** written on 2026-12-12 from [[backend/frameworks/express/08-production/097-kubernetes-and-terraform-2|Kubernetes and Terraform 2 in Express]] in Go terms (probes on the admin port, secrets as files, `ClientIP(hops)`); not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 98, part 2 of 2 on Kubernetes and Terraform, and the last lesson of [[backend/frameworks/net-http/index|net/http]]. Covers what Kubernetes adds over Compose, a namespace with a ConfigMap and a Secret (mounted as the `_FILE` secrets the programs already read), the API Deployment (spread across nodes, readiness and liveness from the admin port, `preStop` sleep, memory limits without CPU limits), a headless Service that keeps the gateway's discovery, gRPC round robin and Prometheus DNS discovery unchanged, gateway, worker and notifications Deployments, Traefik with cert-manager and the PROXY protocol, rolling updates with `maxSurge: 1`, `maxUnavailable: 0`, the shutdown timing inside the grace period, a PodDisruptionBudget and an autoscaler capped by the connection budget, node failure, and CI deploys with a limited service account, a migration Job and `rollout undo`. The closing section moved here from CI and Deployment 3.
- **History:** gateways, API copies and metrics discovery move over unchanged from Scaling Out 1 and 2; the autoscaler's cap is Scaling Out 2's connection budget.
