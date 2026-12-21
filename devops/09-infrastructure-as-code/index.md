# Infrastructure as Code

**Infrastructure as code is managing servers, networks and cloud resources through version-controlled files instead of clicking around a console.**

It covers two related but distinct jobs: **provisioning** (creating the infrastructure) and **configuration management** (setting up what runs on it).

## What you'll be able to do

By the end of this section you will be able to:

- explain the IaC model: declarative, idempotent and stateful;
- write Terraform to create infrastructure, and compare it with Pulumi, CloudFormation and CDK;
- configure servers with Ansible, and compare it with Chef, Puppet and Salt;
- say which job is provisioning and which is configuration.

## Reading order

1. [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|01 — Provisioning & Terraform]] — the IaC model (declarative, idempotent, stateful), Terraform in depth, and the Pulumi / CloudFormation / CDK landscape
2. [[devops/09-infrastructure-as-code/02-configuration-management|02 — Configuration Management]] — Ansible in depth, the Chef / Puppet / Salt landscape, and the provisioning-vs-configuration distinction

## Related
- [[devops/08-cloud/index|Cloud]] — what provisioning tools create
- [[devops/05-ci-cd/index|CI/CD]] — where IaC actually runs in a pipeline
- [[devops/06-secret-management/index|Secret Management]] — IaC must never hardcode secrets
- [[devops/index|DevOps]] — the whole subject

## About this section

- **Level:** advanced.
- **Sources:** written from the [roadmap.sh DevOps roadmap](https://roadmap.sh/devops) and the tools' official documentation, not from running them in production.
- **Checked:** not yet tried hands-on.

## Try it yourself

- Run a real `terraform apply` against a throwaway cloud account, then `terraform destroy` it.
