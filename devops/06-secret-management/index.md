# Secret Management

**Secret management is storing, handing out and rotating passwords, API keys, TLS private keys and database credentials so they never sit in Git or in a plaintext file in a repository.**

## What you'll be able to do

By the end of this section you will be able to:

- explain why a secret must never be committed, even to a private repository;
- store and inject secrets with HashiCorp Vault, SOPS, Sealed Secrets, External Secrets Operator or a cloud secrets manager;
- use dynamic secrets and set up rotation.

## Reading order

1. [[devops/06-secret-management/01-secret-management|01 — Secret Management]] — why secrets can't live in git, the tools (HashiCorp Vault in depth, plus SOPS, Sealed Secrets, External Secrets Operator, and cloud KMS/Secrets Manager), dynamic secrets, and rotation

## Related
- [[devops/09-infrastructure-as-code/index|Infrastructure as Code]] — IaC references secrets, never hardcodes them
- [[devops/10-orchestration/01-kubernetes|Kubernetes]] — k8s Secrets and why they need help (Sealed Secrets, ESO)
- [[devops/02-networking-and-web/01-networking-and-protocols|Networking & Protocols]] — TLS certificates are managed secrets
- [[devops/index|DevOps]] — the whole subject

## About this section

- **Level:** advanced.
- **Sources:** written from the [roadmap.sh DevOps roadmap](https://roadmap.sh/devops) and the tools' official documentation, not from running them in production.
- **Checked:** not yet tried hands-on.
