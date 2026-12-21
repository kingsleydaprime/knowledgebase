# Delivery & Advanced

**Advanced delivery is the set of practices on top of a working pipeline: driving deployments from Git, storing build outputs, managing traffic between services, and designing cloud systems to survive failure.**

## What you'll be able to do

By the end of this section you will be able to:

- run GitOps with ArgoCD or FluxCD, and explain pull versus push delivery;
- store build outputs in container registries and repository managers (Artifactory, Nexus, Cloudsmith);
- explain a service mesh's sidecar model, mTLS and traffic management (Istio, Linkerd, Consul);
- apply cloud resilience patterns: retry, circuit breaker, bulkhead and cache-aside.

## Reading order

1. [[devops/11-delivery-and-advanced/01-gitops|01 — GitOps]] — git as the single source of truth for infrastructure state, pull vs push delivery, ArgoCD and FluxCD
2. [[devops/11-delivery-and-advanced/02-artifact-management|02 — Artifact Management]] — what artifacts are, container registries, and repository managers (Artifactory, Nexus, Cloud Smith)
3. [[devops/11-delivery-and-advanced/03-service-mesh|03 — Service Mesh]] — the sidecar model, mTLS, traffic management and observability between services (Istio, Linkerd, Consul)
4. [[devops/11-delivery-and-advanced/04-cloud-design-patterns|04 — Cloud Design Patterns]] — availability, scalability, and resilience patterns (retry, circuit breaker, bulkhead, cache-aside) for architecting on the cloud

## Related
- [[devops/10-orchestration/index|Orchestration]] — what GitOps and service meshes operate on
- [[devops/05-ci-cd/index|CI/CD]] — GitOps is the delivery half of the pipeline
- [[devops/index|DevOps]] — the whole subject

## About this section

- **Level:** advanced.
- **Sources:** written from the [roadmap.sh DevOps roadmap](https://roadmap.sh/devops) and the tools' official documentation, not from running them in production.
- **Checked:** not yet tried hands-on.
