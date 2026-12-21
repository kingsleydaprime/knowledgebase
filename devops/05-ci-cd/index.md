# CI/CD

**CI/CD (continuous integration and continuous delivery or deployment) is automatically building, testing and shipping code on every change, so integration problems surface in minutes instead of at a painful merge weeks later.**

The examples are real. Lesson 02 takes apart, line by line, the GitHub Actions workflow that deploys this site, and lessons 03–12 come from real pipeline work on production deployments.

## What you'll be able to do

By the end of this section you will be able to:

- explain CI, continuous delivery and continuous deployment, and the stages, gates and artifacts of a pipeline;
- write GitHub Actions workflows: triggers, jobs, runners, contexts, secrets, environments, caching, artifacts and matrix builds;
- reuse workflows and composite actions across repositories;
- build a complete CI pipeline and a CD pipeline with rollback and automated releases;
- choose between recreate, rolling, blue-green, canary and feature-flag releases from measured results;
- secure a pipeline with least privilege, OIDC and dependency scanning, and debug a failing workflow.

## Reading order

**The model**

1. [[devops/05-ci-cd/01-ci-cd-concepts|01 — CI/CD Concepts]] — CI vs CD vs continuous deployment, the anatomy of a pipeline (stages, gates, artifacts), and the principles that make it work. Vendor-neutral
2. [[devops/05-ci-cd/02-ci-cd-tools|02 — CI/CD Tools]] — GitHub Actions taken apart through this site's own deploy pipeline, plus the Jenkins / GitLab CI / CircleCI landscape

**GitHub Actions in depth**

3. [[devops/05-ci-cd/03-github-actions-fundamentals|03 — Fundamentals]] — workflow → job → step → action, where files live, the execution flow, and the complete top-level YAML including concurrency and permissions
4. [[devops/05-ci-cd/04-triggers-jobs-and-runners|04 — Triggers, Jobs and Runners]] — `on:` in full, job and step structure, `run` vs `uses`, outputs, fan-out/fan-in, and the machines it all runs on
5. [[devops/05-ci-cd/05-contexts-secrets-and-environments|05 — Contexts, Secrets and Environments]] — the context objects, expression functions, and how secrets and environments are scoped
6. [[devops/05-ci-cd/06-caching-artifacts-and-matrix|06 — Caching, Artifacts and Matrix Builds]] — the three things that make a pipeline fast and broad
7. [[devops/05-ci-cd/07-reusable-workflows-and-actions|07 — Reusable Workflows and Composite Actions]] — how to stop copy-pasting YAML across repos

**Building real pipelines**

8. [[devops/05-ci-cd/08-ci-pipelines|08 — CI Pipelines]] — a complete build, worked through in Node/NestJS and Java/Spring Boot
9. [[devops/05-ci-cd/09-cd-and-deployment|09 — CD, Deployment Strategies and Releases]] — deploy structure, rollback, and automated releases
10. [[devops/05-ci-cd/10-deployment-strategies-1/index|10 — Deployment Strategies 1: Recreate and Rolling]]: a gap of about 50 failed requests while v2 boots, against none but v1 and v2 mixed for about 2 seconds
11. [[devops/05-ci-cd/11-deployment-strategies-2/index|11 — Deployment Strategies 2: Blue-Green]]: no failures and no mixing, back to v1 in under 100 ms, a broken green stopped before any customer, the database catch, and nginx on a VPS
12. [[devops/05-ci-cd/12-deployment-strategies-3/index|12 — Deployment Strategies 3: Canary and Feature Flags]]: exactly 100 of 1,000 requests to a 10% canary, a broken one costing 20 failures against 200, and a per-user flag at 10% and 50%
13. [[devops/05-ci-cd/13-pipeline-security|13 — Securing the Pipeline]] — your CI system holds production credentials and runs third-party code. Least privilege, OIDC, dependency scanning, supply-chain hardening
14. [[devops/05-ci-cd/14-real-world-pipelines|14 — Real-World Pipelines, End to End]] — two complete production pipelines, top to bottom
15. [[devops/05-ci-cd/15-troubleshooting-workflows|15 — Troubleshooting Workflows]] — debug logging, tmate SSH into a runner, the errors you'll actually hit

## Where neighbouring topics live

CI/CD sits between several other subjects. These are taught there, not here:

- **Branching strategies, branch protection, PR practice, semantic versioning** → [[git/index|Git]]. A pipeline enforces these rules; it doesn't define them. Specifically [[git/19-branching-strategies-1|Branching Strategies 1: GitHub Flow, Forks and Branch Names]] and [[git/21-github-and-ci-1|GitHub and CI 1: Branch Rules, Reviews and a First Check]]
- **The deploy targets** → [[devops/03-docker/index|Docker]], [[devops/10-orchestration/index|Orchestration]], [[devops/04-vps/vps-deployment-reference|VPS]]
- **What the deploy stage invokes** → [[devops/09-infrastructure-as-code/index|Infrastructure as Code]]
- **The pull-based alternative** → [[devops/11-delivery-and-advanced/01-gitops|GitOps]], where the cluster reconciles itself from git instead of CI pushing to it

## Related

- [[devops/index|DevOps]] — the whole subject
- [[git/index|Git]] — version control
- [[languages/01-java/03-tooling/04-testing|Testing (Java)]] — the test gates a CI pipeline enforces
- [[devops/07-observability/index|Observability]] — how you know a deploy went well

## About this section

- **Level:** intermediate to advanced. Real-World Pipelines is advanced; Troubleshooting Workflows is for looking things up.
- **Sources:** real pipeline work on production deployments, and this site's own deploy workflow. The comparison of Jenkins, GitLab CI and CircleCI in lesson 02 comes from their documentation, not from running them.
- **Checked:** the three Deployment Strategies labs have not been run yet, so their numbers above are what the labs should print.
