# 13. Cloud and Infrastructure

**This section is about getting the backend from your laptop to servers other people use: packing it into a container, running it on Kubernetes, describing the servers in code, testing and shipping every change through a pipeline, and the managed services a cloud provider runs for you.**

## Lessons

Each lesson ships Mama Put's API from `services/`. The labs build real images with podman, run a real Kubernetes cluster on your machine with kind, apply real Terraform, and run real migrations against PostgreSQL, so every oversized image, dropped request and broken deploy in a lesson is measured. The lessons are written first and run later: each says so at the end until its lab has been run, and several labs need tools or images this machine doesn't have yet (listed in `labs/README.md`).

The [[devops/index|DevOps subject]] teaches each tool in depth. This section uses them from the backend's side: what your code has to do so that containers, orchestrators and pipelines can run it safely.

### Containers

1. [[backend/13-cloud-and-infrastructure/01-containers-1/index|01 — Containers 1: An Image for Mama Put]]: a naive image of about 1.1 GB with a secret inside against a multi-stage one of about 170 MB, and a code change rebuilding in seconds because the dependency layer is cached.
2. [[backend/13-cloud-and-infrastructure/02-containers-2/index|02 — Containers 2: Running It Like Production]]: one image configured by its environment, Node as PID 1 ignoring `SIGTERM` for 10 seconds, `--init` and a handler stopping it at once, and a shell entrypoint that swallows the signal.

### Kubernetes

3. [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|03 — Kubernetes 1: Pods, Deployments and Services]]: a Deployment of 3 pods on a kind cluster, a deleted pod replaced on its own, a Service spreading requests, and scaling to 5.
4. [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|04 — Kubernetes 2: Probes, Rolling Updates and Limits]]: a rolling update under traffic dropping requests plainly and none with readiness probes, `maxUnavailable: 0` and a drain, a liveness restart, and an `OOMKilled` pod.

### Infrastructure as code

5. [[backend/13-cloud-and-infrastructure/05-infrastructure-as-code/index|05 — Infrastructure as Code: Servers Described in Files]]: Terraform describing a network and PostgreSQL against podman, a plan before anything exists, no changes on the second run, drift found, and a replacement shown before it happens.

### CI/CD

6. [[backend/13-cloud-and-infrastructure/06-ci-cd-1/index|06 — CI/CD 1: A Pipeline That Checks Every Change]]: a GitHub Actions workflow whose checks live in `ci.sh`, run against a real PostgreSQL: passing, failing on a bug and naming the test, and catching a stray `.only`.
7. [[backend/13-cloud-and-infrastructure/07-ci-cd-2/index|07 — CI/CD 2: Changing the Database Without Downtime]]: a one-step column rename failing every old pod, expand and contract with four releases and no errors, a safe rollback halfway, and the backfill that silently matters.

### A cloud provider

8. [[backend/13-cloud-and-infrastructure/08-a-cloud-provider/index|08 — A Cloud Provider: Mama Put on AWS]]: every part of Mama Put mapped to an AWS managed service, the network with one public door, two availability zones, and a rough monthly bill with its surprises.

### Service mesh

9. [[backend/13-cloud-and-infrastructure/09-service-mesh-1/index|09 — Service Mesh 1: What a Sidecar Takes Off Your Code]]: a sidecar built by hand in front of a menu that fails every 5th request: 20 of 100 calls failing straight, none through a sidecar retrying once (124 requests reach the menu), `POST`s never retried, and a 3-second call cut to about 1 second.
10. [[backend/13-cloud-and-infrastructure/10-service-mesh-2/index|10 — Service Mesh 2: Linkerd on the Cluster]]: Linkerd on kind, pods meshed by one annotation, calls checked as mTLS, about 20% failing cut to under 2% by a Service annotation, and a 90/10 canary split with an HTTPRoute.

## By the end you'll be able to

By the end of this section you will be able to:

- build a small, secret-free container image and run it like production;
- run the backend on Kubernetes with probes, rolling updates and limits;
- describe servers in Terraform;
- check every change in a CI pipeline and change the database without downtime;
- map the backend onto AWS managed services, and add a service mesh.

## Go deeper elsewhere

- [[devops/03-docker/index|Docker]], [[devops/10-orchestration/index|Orchestration]], [[devops/09-infrastructure-as-code/index|Infrastructure as Code]], [[devops/05-ci-cd/index|CI/CD]] and [[devops/08-cloud/index|Cloud]] in the DevOps subject.
- [[devops/11-delivery-and-advanced/03-service-mesh|Service Mesh]] in the DevOps subject: Linkerd and Istio compared.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** 9 of the 10 lessons' labs have not been run yet; each says so at the end.
