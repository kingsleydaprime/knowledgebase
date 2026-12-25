---
id: 11e3de41-7aba-448d-86b5-18ea939ef0c6
---

# Kubernetes 1: Pods, Deployments and Services

**Kubernetes runs your containers on a group of machines and keeps them the way you described: you write "three copies of this image, reachable as `mama-put`", and it starts them, restarts any that die, and sends traffic to whichever are running.**

## What Kubernetes is
<!-- bite: 9befe2d1-c7a9-49a4-a973-52fee78d09ef -->

Section 11 did by hand what a platform should do: start several copies, notice dead ones, share traffic, follow copies as they come and go. **Kubernetes** does all of it. You give it a description of what you want in YAML, and its controllers compare that with what's actually running and fix the difference, over and over. That loop is called **reconciliation**.

Three objects cover Mama Put's API. A **pod** is one running copy: a container (or a few that belong together) with its own address. A **Deployment** says "keep this many pods made from this template", and replaces any that disappear. A **Service** gives those pods one stable name and address, `http://mama-put`, and load-balances across whichever pods match it right now, which is section 11's service discovery built in.

This lesson runs a real cluster on your machine with kind, deploys three pods, kills one, and calls the Service.

## Before you start
<!-- bite: 40222be0-75d0-44fa-bc97-91f62e7d283e -->

You should have finished [[backend/13-cloud-and-infrastructure/02-containers-2/index|Containers 2]], and have kind and kubectl installed. [[devops/10-orchestration/01-kubernetes|Kubernetes]] in the DevOps subject covers the cluster itself in depth.

After this lesson you will be able to:

1. Say what pods, Deployments and Services are, and how they find each other.
2. Write a Deployment and a Service for Mama Put's API.
3. Watch Kubernetes replace a pod that dies.
4. Reach the pods through their Service, and scale them.

## Where we stopped
<!-- bite: b067aab5-081d-44a7-8bc9-9032a954415d -->

`app/` is an image that reads its settings from the environment and stops cleanly. Today `server.ts` also reports its host name and has health endpoints (used next lesson), and we add `deployment.yaml` and `service.yaml`. The lab's `with-kind.sh` creates a throwaway cluster, builds the image and loads it in.

## Think of it like this
<!-- bite: 8f309840-9597-4076-840a-2bde0e4d87fa -->

Mama Put hires a manager and gives her one sheet of paper: "three cooks making jollof, at the counter called Mama Put". The manager's whole job is to look at the kitchen, look at the paper, and fix any difference.

A cook falls ill and goes home. The manager sees two cooks where the paper says three and calls in another. Customers just go to the counter called Mama Put; the manager sends each to whichever cook is free. When the lunch rush comes, Mama Put changes the paper to five, and the manager calls in two more.

**Where the picture stops working.** The manager only fixes what's on the paper. A cook who's in the kitchen but burning everything still counts as a cook, until the paper says how to check. That's the next lesson.

## Terms used in this lesson
<!-- bite: 0cc7827f-ebd3-4746-8567-1e3fa63cba28 -->

1. **Cluster**: This is a group of machines, called nodes, run as one by Kubernetes. kind makes a cluster out of containers on your laptop.
2. **Pod**: This is the smallest thing Kubernetes runs: one or more containers sharing an address.
3. **Deployment**: This is an object that keeps a given number of pods made from one template running, and changes them gradually when the template changes.
4. **Service**: This is a stable name and address for a set of pods, chosen by their labels, with traffic spread across them.
5. **Label**: This is a key-value tag on an object, such as `app: mama-put`. Services and Deployments find their pods by label.
6. **Reconciliation**: This is a controller repeatedly comparing what you asked for with what's running, and acting on the difference.

## Step 1: the Deployment
<!-- bite: 5636aa0f-79f1-4686-a0f8-9fa966d4641a -->

Create `deployment.yaml`:

```yaml
# Keep 3 copies of Mama Put's API running. Kubernetes compares this with what's running and fixes any difference.
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mama-put
spec:
  replicas: 3
  selector:
    matchLabels: { app: mama-put }
  template:                       # every pod is made from this
    metadata:
      labels: { app: mama-put }
    spec:
      containers:
        - name: api
          image: localhost/mama-put:lab
          imagePullPolicy: Never  # loaded into the cluster by the lab; never fetched from a registry
          ports: [{ containerPort: 3000 }]
          env:
            - { name: GREETING, value: "from kubernetes" }
```

**Done when** `deployment.yaml` exists.

## Step 2: the Service
<!-- bite: 7c576dbb-29e0-42c7-9391-dcbb902854a1 -->

Create `service.yaml`:

```yaml
# One stable name and address, http://mama-put, for whichever pods have the label app: mama-put right now.
apiVersion: v1
kind: Service
metadata:
  name: mama-put
spec:
  selector: { app: mama-put }
  ports: [{ port: 80, targetPort: 3000 }]
```

The Service doesn't know about the Deployment. It finds pods by the label `app: mama-put`, whatever made them. That's also how it follows pods as they're replaced: any pod with the label, once ready, is in.

**Done when** `service.yaml` exists.

## Step 3: three pods
<!-- bite: 7185d376-6cbe-407a-aa38-c7c4b10c4a75 -->

Apply both files and wait for the rollout. List the pods.

<details><summary>What you should see</summary>

Three pods named `mama-put-…`, all `Running`. You never said which machine each should run on or what address it gets; Kubernetes chose.

</details>

![A Deployment keeps three pods made from its template; a Service with the selector app: mama-put sends traffic to whichever pods carry that label](../../images/bk-k8s-objects.svg)

**Done when** three pods are running.

## Step 4: kill one
<!-- bite: 88c83915-fe33-4f45-9990-98a3f0d03e5e -->

Delete one pod and time how long until three are ready again.

<details><summary>What you should see</summary>

A few seconds, with a new pod name in the list. Nobody restarted anything: the Deployment's controller saw two where it wanted three and made one. The same happens when a machine dies, except all its pods are replaced on other machines.

</details>

**Done when** a new pod replaced the deleted one.

## Step 5: through the Service
<!-- bite: e18ae444-7748-41c6-b6f3-43c27743ddcd -->

From inside one pod, call `http://mama-put/` 30 times and count the host names in the answers.

<details><summary>What you should see</summary>

More than one host name, usually all three: the Service spread the connections. The name `mama-put` is resolved by the cluster's DNS to the Service's address, which is stable however often pods change. That's the registry from [[backend/11-system-design/05-service-discovery/index|Service Discovery]] with no code: pods are registered when they're ready and removed when they're gone.

</details>

**Done when** the requests reached at least two pods.

## Step 6: scale
<!-- bite: d79c67d8-39db-4e6a-a7dd-c4e24190a763 -->

Scale the Deployment to 5 and time until 5 are ready.

<details><summary>What you should see</summary>

A few seconds; the image is already on the node, so new pods start quickly. In production, a HorizontalPodAutoscaler changes this number for you based on CPU use or request rate, which is section 11's horizontal scaling, automated.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py kubernetes-1/typescript` creates a throwaway kind cluster, runs the checks, deletes the cluster, and checks this page still shows the same code. It needs kind, kubectl and about 1.5 GB of free memory.

**Done when** 5 pods were ready.

## Step 7: your turn
<!-- bite: 053b517f-fdbf-4b00-98e9-33ca57d0a152 -->

On your own, without the lab: Mama Put's API needs `DATABASE_URL`, which contains a password. Write a Kubernetes Secret for it and change `deployment.yaml` so the container gets it as an environment variable, without the password appearing in the Deployment.

<details><summary>What you should see</summary>

A Secret: `kind: Secret`, `metadata: { name: mama-put-db }`, `stringData: { DATABASE_URL: "postgres://…" }`, created with `kubectl create secret generic mama-put-db --from-literal=DATABASE_URL=…` so it never sits in a file in git. In the container: `env: [{ name: DATABASE_URL, valueFrom: { secretKeyRef: { name: mama-put-db, key: DATABASE_URL } } }]`. A Secret is only base64-encoded, not encrypted, unless the cluster encrypts it at rest, so access to Secrets should be limited, and many teams load them from a vault or a cloud secret manager instead.

</details>

**Done when** the Deployment names the Secret and holds no password.

## Check your understanding
<!-- bite: 11563188-4689-4673-a3b1-164e9e092ca0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4502481e" -->
   A Deployment wants 3 replicas and a node dies with 2 of its pods on it. What happens?

   - [ ] the Deployment fails until someone restarts the node
   - [x] the controller sees 1 running where it wants 3, and starts 2 new pods on other nodes
   - [ ] the 2 pods move with the node when it comes back
   - [ ] the Service stops working

   <details><summary>Answer</summary>

   Reconciliation compares wanted with running. Where the difference came from doesn't matter.

   </details>

2. <!-- q: mcq id="42d36e51" -->
   How does a Service know which pods to send traffic to?

   - [ ] it's given a list of pod names
   - [x] it selects ready pods whose labels match its selector
   - [ ] it asks the Deployment
   - [ ] by IP address range

   <details><summary>Answer</summary>

   Labels and selectors connect them. Any ready pod with `app: mama-put` gets traffic, whoever made it.

   </details>

3. <!-- q: exact id="41096522" answer="2" -->
   A Deployment is scaled from 3 to 5 replicas. How many new pods does Kubernetes start?

   <details><summary>Answer</summary>

   It wants 5 and has 3, so it starts 2.

   </details>

4. <!-- q: mcq id="fce2412e" -->
   Why does Mama Put's code call `http://mama-put` instead of a pod's IP address?

   - [ ] pod addresses are secret
   - [x] pods are replaced with new addresses all the time; the Service's name and address stay the same
   - [ ] pods can't be reached directly
   - [ ] for speed

   <details><summary>Answer</summary>

   A pod's address lives as long as the pod. The Service is the stable front that follows them.

   </details>

5. <!-- q: open id="f1164c11" -->
   A teammate restarts a broken pod with `kubectl delete pod` every time it gets stuck, several times a day. Explain what Kubernetes could do instead, and what's missing from this lesson's Deployment for that.

   <details><summary>Answer</summary>

   Kubernetes only replaces pods it can tell are broken, and this Deployment gives it no way to tell: a pod whose process is running counts as fine even if it answers every request with an error or never answers. A liveness probe (`/health/live`) would let the kubelet restart the container when it stops passing, and a readiness probe (`/health/ready`) would take it out of the Service while it can't serve, so customers stop reaching it even before it's restarted. Both are in [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]]. Then the teammate should also find out why it gets stuck, since restarts hide the cause.

   </details>

## Before moving on
<!-- bite: 7a2515a1-27f7-4b7f-ab43-7e31b3de3e71 -->

Kubernetes now keeps three pods running, but it can only tell a pod is broken if its process dies, and a deploy replaces pods without knowing whether they're ready or whether they're still finishing requests. [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]] adds probes, a rolling update that drops nothing, and limits on what each pod may use.

## Related
<!-- bite: db5c6102-73e3-4e2c-b02c-5ec272d218fb -->

- [[devops/10-orchestration/01-kubernetes|Kubernetes]]: the cluster in depth, in the DevOps subject.
- [[backend/11-system-design/05-service-discovery/index|Service Discovery]]: the registry a Service replaces.
- [[backend/11-system-design/01-horizontal-scaling-1/index|Horizontal Scaling 1]]: what more replicas buy.

## About this lesson
<!-- bite: d8b042cc-8c63-4db9-8aae-bf7f4ac32497 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on Kubernetes, backend section 13.
- **Checked (once run):** the lab creates a kind cluster with podman, loads the image, applies both files, and asserts: 3 pods are `Running`; after deleting one, 3 are ready again and none has the deleted name; 30 requests to `http://mama-put` from inside a pod reach at least 2 pods; after scaling to 5, 5 are ready. "A few seconds" is worked out, not measured. Step 7 is the learner's own and isn't in the lab.
