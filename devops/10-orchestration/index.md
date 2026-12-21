# Container Orchestration

**An orchestrator schedules containers across many machines, restarts them when they die, scales them and routes traffic to them; in practice that means Kubernetes.**

You need one once you have more than a handful of containers ([[devops/03-docker/index|Docker]]).

## What you'll be able to do

By the end of this section you will be able to:

- describe Kubernetes' architecture: the control plane and the nodes;
- use its core objects (pods, deployments, services, ingress) and its declarative model;
- handle networking, storage, config and secrets in a cluster;
- compare Kubernetes with Docker Swarm, the managed offerings (GKE, EKS, AKS), OpenShift and Nomad.

## Reading order

1. [[devops/10-orchestration/01-kubernetes|01 — Kubernetes]] — the architecture (control plane vs nodes), the core objects (pods, deployments, services, ingress), the declarative model, networking, storage, and config/secrets
2. [[devops/10-orchestration/02-orchestration-landscape|02 — The Orchestration Landscape]] — Docker Swarm, the managed offerings (GKE/EKS/AKS), OpenShift, and Nomad — what each trades off against raw Kubernetes

## Related
- [[devops/03-docker/index|Docker]] — the containers this section orchestrates
- [[devops/05-ci-cd/index|CI/CD]] — how images get built and deployed into a cluster
- [[devops/11-delivery-and-advanced/01-gitops|GitOps]] — declaratively driving a cluster from git
- [[devops/11-delivery-and-advanced/03-service-mesh|Service Mesh]] — the networking layer on top of k8s

## About this section

- **Level:** advanced.
- **Sources:** written from the [roadmap.sh DevOps roadmap](https://roadmap.sh/devops) and the tools' official documentation, not from running them in production.
- **Checked:** not yet tried hands-on.

## Try it yourself

- Run a real cluster, even a local `kind` or `minikube` one, and deploy something to it.
