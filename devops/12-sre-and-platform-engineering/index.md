# SRE and Platform Engineering

**SRE (site reliability engineering) and platform engineering are the ways of working that came after DevOps: how teams share on-call duty, cut repetitive work, run incidents, build internal platforms and fold security into the pipeline.**

Waterfall, Agile, DevOps, SRE, platform engineering and DevSecOps are not competing philosophies or a seniority ladder. **Each solved the bottleneck the previous one created by working.** Optimise any stage of a pipeline and the constraint moves; that is the whole sequence.

## What you'll be able to do

By the end of this section you will be able to:

- tell the story from Waterfall to DevSecOps as a chain of fixed bottlenecks;
- measure toil, design an on-call rotation, run incident command and write a blameless postmortem;
- explain what an internal developer platform is for, and build golden paths rather than golden cages;
- place SAST, SCA, DAST, SBOMs and policy as code at the right pipeline stage without drowning the team in alerts.

## Reading order

**Read 01 first; the other three branch from it.**

1. [[devops/12-sre-and-platform-engineering/01-how-delivery-practice-evolved|How Delivery Practice Evolved]] — five transitions, each fixing the last one's bottleneck. **The spine of the section**
2. [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|Site Reliability Engineering]] — toil and the 50% cap, on-call design, incident command, blameless postmortems, capacity planning, DORA's four
3. [[devops/12-sre-and-platform-engineering/03-platform-engineering|Platform Engineering]] — the two ways a DevOps team breaks, the IDP, golden paths not golden cages, and **cognitive load as the actual thesis**
4. [[devops/12-sre-and-platform-engineering/04-devsecops|DevSecOps]] — what runs at which pipeline stage, SAST vs SCA vs DAST, SBOMs, policy as code, and **the alert fatigue that kills most rollouts**

## The things worth carrying

1. **Each era created the next era's problem by succeeding.** Agile made dev fast → ops became the wall. DevOps fixed the wall → nobody owned production. SRE fixed that → the DevOps team didn't scale → [[devops/12-sre-and-platform-engineering/01-how-delivery-practice-evolved|01 — How Delivery Practice Evolved]]
2. **They coexist. "We've moved past DevOps" is nearly always a misreading** — the platform is built by people doing DevOps work → [[devops/12-sre-and-platform-engineering/01-how-delivery-practice-evolved|01 — How Delivery Practice Evolved]]
3. **The error budget turns a values argument into arithmetic.** Nobody debates reliability vs features; the number decides → [[devops/12-sre-and-platform-engineering/01-how-delivery-practice-evolved|01 — How Delivery Practice Evolved]]
4. **Toil is automatable manual work that scales with the service** — distinct from overhead, and capped at 50% *with enforcement*. Drop the enforcement and SRE becomes a renamed sysadmin role → [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|02 — Site Reliability Engineering]]
5. **Every noisy alert makes the system less reliable.** Deleting alerts is real reliability work → [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|02 — Site Reliability Engineering]]
6. **Mitigate first, diagnose second.** The rollback is reversible; live debugging on a burning system isn't → [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|02 — Site Reliability Engineering]]
7. **Blameless isn't kindness, it's evidence collection.** Punish the name and you lose the detail you needed → [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|02 — Site Reliability Engineering]]
8. **A central DevOps team becomes the wall it was created to remove** — and embedding engineers instead just trades the queue for twelve incompatible setups → [[devops/12-sre-and-platform-engineering/03-platform-engineering|03 — Platform Engineering]]
9. **Golden paths, not golden cages.** Mandatory means teams route around it invisibly → [[devops/12-sre-and-platform-engineering/03-platform-engineering|03 — Platform Engineering]]
10. **Measure users' outcomes, not the platform's output.** Time-to-first-deploy, not modules shipped → [[devops/12-sre-and-platform-engineering/03-platform-engineering|03 — Platform Engineering]]
11. **If your platform must be understood *in addition to* the tools underneath, it made things worse** → [[devops/12-sre-and-platform-engineering/03-platform-engineering|03 — Platform Engineering]]
12. **SCA is the highest-value scanner for most teams** — most of your code is code you didn't write → [[devops/12-sre-and-platform-engineering/04-devsecops|04 — DevSecOps]]
13. **A scanner nobody acts on is worse than none** — it converts a known gap into false confidence → [[devops/12-sre-and-platform-engineering/04-devsecops|04 — DevSecOps]]
14. **A leaked secret isn't fixed by deleting the commit.** Rotate first, clean history second → [[devops/12-sre-and-platform-engineering/04-devsecops|04 — DevSecOps]]

## Where this connects

| | |
|---|---|
| [[devops/07-observability/index\|Observability]] | **The prerequisite.** SLI/SLO/SLA and error budgets are taught there; lesson 02 does not repeat them |
| [[devops/05-ci-cd/index\|CI/CD]] | The pipeline all four lessons assume |
| [[devops/11-delivery-and-advanced/01-gitops\|GitOps]] | The deploy mechanism most IDPs sit on |
| [[cybersecurity/index\|Cybersecurity]] | Lesson 04's other half, in depth |
| [[software-engineering/03-the-engineering-roles\|the engineering roles]] | What each of these is like to *hold* as a job |
| [[architecture/01-system-design-fundamentals/03-availability-and-reliability\|availability]] | Where the nines come from |

## Try it yourself

Three of these four lessons are about how organisations work, and a one-person project has no dev/ops wall, no ticket queue, no on-call rotation and no cognitive-load problem. These are the closest you can get alone:

1. **Define one real SLO on something you actually run** — including the bit everyone skips: decide in advance what you'll *stop doing* when the budget is gone. Lesson 02 only becomes real once that decision is
2. **Write a postmortem for a failure you caused.** Blameless is easy when it's someone else. It's a genuinely different exercise on your own mistake, and it's the one worth doing
3. **Track a week of your own work as toil / engineering / overhead.** Cheap, and usually uncomfortable
4. **Add SCA to one repo** — Dependabot or Trivy, ten minutes. Then actually resolve what it finds, which is the part that teaches you why baselining exists
5. **Add secret scanning with a pre-commit hook**, then deliberately try to commit a fake AWS key and watch it fail
6. **Build the smallest possible golden path** — one `create-service` script producing a repo with CI, a Dockerfile and a dashboard already wired. Lesson 03 at a scale of one, and it still teaches the trade

## Related
- [[devops/index|DevOps]] — the whole subject
- [[devops/00-the-physical-layer/index|The Physical Layer]] — the other end of the subject
- [[INTERVIEW|Interview Prep Index]]

## About this section

- **Level:** beginner to intermediate. How Delivery Practice Evolved is beginner; the other three are intermediate.
- **Sources:** the Google [*SRE Book* and *SRE Workbook*](https://sre.google/books/) (free online); *Accelerate* (Forsgren, Humble, Kim) for the DORA evidence; *Team Topologies* (Skelton & Pais) for the cognitive-load argument in lesson 03.
- **Checked:** these are read, not practised; three of the four can only really be tested inside an organisation.
- **Not covered yet:** chaos engineering in any depth (touched on in the DevOps reference and in Architecture's Testing Distributed Systems), FinOps and cost as a reliability constraint, progressive delivery specifics, compliance frameworks such as SOC 2 and ISO 27001 (see Cybersecurity's governance, risk and compliance section), and how to introduce these practices to an organisation that has not asked for them.
