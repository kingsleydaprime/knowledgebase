---
id: f58aaf60-6f75-42ef-b109-198c70211999
---

# AI Infrastructure Engineer (MLOps)

**An AI infrastructure engineer (often called an MLOps engineer) keeps AI models running reliably in production: serving answers quickly, scaling up when traffic grows, rolling out new model versions safely, and keeping the cost of the GPUs under control.**

## Before you start
<!-- bite: 6a3cc15f-1c26-464f-9f04-0c598a0aaa30 -->

You've read [[tech-careers/08-machine-learning-engineer|Machine Learning Engineer]] and [[tech-careers/09-ai-engineer|AI Engineer]].

After this lesson you will be able to:

- describe what an AI infrastructure engineer does all day;
- say what the hiring numbers show, and why the people are scarce;
- list the skills the job needs, in order, with the vault's lessons for each;
- describe the project that proves you can do the job;
- say how Nigerians get into this work.

## What an AI infrastructure engineer is
<!-- bite: 298a729a-7f90-4749-92cc-92be14bf5d11 -->

A model on a laptop is a demo; a model serving a million customers a day is infrastructure. Why are the people who run it so hard to find? The job is the **DevOps of AI**: [[tech-careers/11-devops-cloud-platform-and-sre|lesson 11]]'s job, applied to models.

The job mixes three things that rarely live in one person: **machine learning** (what a model needs), **distributed systems** (many machines working together), and **operations** (keeping it all up at 2 a.m.). That mix is why the people are scarce.

## Think of it like this
<!-- bite: eef39367-7a5b-4b3c-ad57-406a77d119b6 -->

Think of a big kitchen at a wedding with 2,000 guests. The chef (the machine learning engineer) created the jollof recipe. But someone has to run the kitchen: enough pots and gas, food reaching every table hot and on time, a backup plan when a burner fails, and a budget that doesn't run out by the second course.

The AI infrastructure engineer runs the kitchen. The GPUs are the very expensive pots.

Where the picture stops working: a wedding ends. An AI service runs every day, and the guests keep coming.

## Terms used in this lesson
<!-- bite: 8f28d6db-1702-47ed-b938-e0ed3f242d7e -->

1. **MLOps**: MLOps (machine learning operations) is the practice of deploying, monitoring and updating models in production reliably.
2. **Serving**: Serving a model means running it behind an API so products can send requests and get answers.
3. **Latency**: Latency is how long a user waits for an answer.
4. **Kubernetes**: Kubernetes is a system that runs many containers across many machines and restarts or adds them as needed.
5. **Rollout**: A rollout is replacing one model version with another, usually a little at a time, so you can stop if something goes wrong.

## 1. A normal day
<!-- bite: 39c9c345-a809-446a-b7e9-c7fb96e83ea9 -->

![One normal day for an AI infrastructure engineer: stand-up, an alert about slow answers, scaling GPU servers, rolling out a new model version safely, a cost review](images/tc-mlops-day.svg)

1. **9:00, stand-up.**
2. **9:30, an alert**: answers are taking 8 seconds instead of 2. Find why (a traffic spike after a marketing campaign).
3. **11:00, add GPU servers**, and set the system to add them automatically next time.
4. **13:00, roll out the new model** from the ML team: 5% of traffic first, compare speed and errors, then more.
5. **15:00, GPU cost review**: which services are using expensive GPUs they don't need?

## 1. A normal day: what it tells you
<!-- bite: fad8ff8d-f538-4656-8556-c062bceb200a -->

The job is DevOps ([[tech-careers/11-devops-cloud-platform-and-sre|lesson 11]]) with harder problems: models are **huge**, GPUs are **scarce and expensive**, and users notice every slow answer. Reliability, speed and cost are the whole job.

## 2. Where it's heading: fast growth from a small base
<!-- bite: 6a062a9a-820a-4038-a172-670f0db1bbaa -->

There's no official count of this job: the US Bureau of Labor Statistics doesn't track it. Job-board data shows the trend. ITJobsWatch counts UK job adverts that mention MLOps:

![ITJobsWatch: UK permanent job adverts mentioning MLOps in the six months to early December rose from 106 in 2024 to 202 in 2025 and 443 in 2026](images/tc-mlops-uk.svg)

- **106** in the six months to December 2024, **202** in 2025, **443** in 2026: more than **four times** as many in two years.
- Still small: **0.36%** of all UK permanent adverts. Fast growth, small numbers.

## 2. Where it's heading: why it's growing
<!-- bite: 4c8605df-1812-41ce-9e66-c2a58dbe7ee2 -->

**Why it's growing.** [[tech-careers/09-ai-engineer|Lesson 09]]: every company is putting AI into its products. Each one that runs its own models, or a lot of traffic through someone else's, needs people who can keep that running and affordable.

**Why the people are scarce.** Few people have all three parts: most DevOps engineers don't know what a model needs, and most ML engineers have never run a production system at scale. Anyone who builds both halves stands out.

You may see claims like "this job grew 340% in two years". We couldn't find the source for that one, so we use the UK data above, which you can check yourself.

## 3. What you need to know
<!-- bite: 7d221dde-7889-4dff-9a90-4e916bfd2d43 -->

![The route through the vault for AI infrastructure: Linux, networking and Docker, CI/CD and the cloud, infrastructure as code and SRE, MLOps, GPUs, then serving language models](images/tc-mlops-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: 7f8fbc89-7713-4c60-8f53-a077834a1adb -->

1. [[devops/01-linux/index|Linux]], [[devops/02-networking-and-web/index|networking]] and [[devops/03-docker/index|Docker]].
2. [[devops/05-ci-cd/index|CI/CD]], [[devops/07-observability/index|observability]] and [[devops/08-cloud/index|the cloud]].
3. [[devops/09-infrastructure-as-code/index|Infrastructure as code]], [[devops/10-orchestration/index|orchestration (Kubernetes)]] and [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|site reliability engineering]].
4. Enough [[machine-learning/01-foundations-of-ml/index|machine learning]] to know what a model needs, then [[machine-learning/13-mlops/index|MLOps]]: tracking, pipelines, serving and monitoring.
5. [[gpu-and-parallel-computing/02-gpu-architecture|GPU architecture]] and [[gpu-and-parallel-computing/07-distributed-and-multi-gpu|distributed and multi-GPU]] work.
6. Serving language models: [[ai-engineering/16-local-and-open-models/index|local and open models]] and [[ai-engineering/14-cost-caching-and-latency/index|cost, caching and latency]].

## 4. How people get in
<!-- bite: 8b999b61-31fd-48f9-b720-4b7ead1e49e3 -->

**Almost never straight in.** The usual routes:

1. **DevOps, cloud or SRE engineer first** ([[tech-careers/11-devops-cloud-platform-and-sre|lesson 11]]), then learn the ML side. The most common route.
2. **Machine learning engineer first** ([[tech-careers/08-machine-learning-engineer|lesson 08]]), then learn to run things at scale.
3. **Software engineer** ([[tech-careers/02-software-engineer|lesson 02]]) on a team that serves models, picking up both halves.

## 4. How people get in: the proof project
<!-- bite: 006509da-9fd5-4d13-936b-940fec2ef149 -->

**The proof project:** one open model served by you, with real monitoring. It should:

1. serve an open model (a small language model or an image model) behind an API, in containers;
2. deploy from code (infrastructure as code), not by hand;
3. show dashboards for latency, errors and cost per request;
4. scale up under a load test and back down after;
5. roll out a second model version to a share of traffic, with a way to roll back.

A small model on a cheap cloud GPU, or even a CPU, is fine: the skills are the same. The vault's [[devops/projects|DevOps projects]] and [[devops/interview/index|DevOps interview prep]] cover the infrastructure half.

## 5. The Nigerian angle
<!-- bite: cc82bfb6-cb2d-49b6-87b2-515cc0bb7296 -->

**Local jobs** are still few: most Nigerian companies call AI models through someone else's service rather than run their own. The ones that do run models (big banks, telecoms, a few AI start-ups) need exactly these skills, and there are very few people who have them.

**Remote jobs** are the bigger market: companies abroad struggle to find these people, and the work is all done remotely through the cloud anyway.

**A local edge**: Nigerian companies pay for cloud GPUs in dollars, so someone who can make models run cheaply (smaller models, caching, running on CPUs where possible) saves real money.

We haven't found a reliable, recent source for Nigerian salaries in this job, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: 4aab90c4-98f2-4ed1-af20-21ba5f035040 -->

1. **Skipping DevOps.** This job is DevOps first. Without Linux, containers and the cloud, the ML half has nowhere to run.
2. **Ignoring cost.** GPUs are the most expensive thing most companies rent. Every design decision is a cost decision.
3. **No monitoring.** A model that silently gets slower or worse is the most common failure. Measure it.
4. **Thinking you need a big GPU to learn.** Small models on cheap hardware teach the same skills.

## Check your understanding
<!-- bite: 84edfdde-fa6e-41b3-a5ec-b0706a0f92d3 -->

1. <!-- q: mcq id="33c87d45" -->
   Which task belongs to an AI infrastructure engineer?

   - [ ] deciding which customer questions the assistant should answer
   - [ ] training a new fraud model
   - [x] adding GPU servers automatically when traffic spikes, and rolling out a new model version to 5% of users first
   - [ ] presenting an A/B test to managers

   <details><summary>Answer</summary>

   Scaling servers and rolling out models safely. Deciding what the assistant answers is product and AI engineering; training is ML engineering; the A/B test is data science.

   </details>

2. <!-- q: exact id="1f65c2b4" answer="443" -->
   ITJobsWatch counted UK permanent job adverts mentioning MLOps in the six months to early December: 106 in 2024, 202 in 2025, 443 in 2026. How many were there in 2026?

   <details><summary>Answer</summary>

   443, more than four times the 2024 count.

   </details>

## Check your understanding: more questions
<!-- bite: 2ee906b9-c79a-4bf9-9c16-6c3530ac7cb5 -->

1. <!-- q: open id="c474b8df" -->
   UK MLOps adverts rose from 106 to 443 in two years but are still only 0.36% of all UK adverts. Describe the job market in one sentence using both facts.

   <details><summary>Answer</summary>

   Growing very fast from a small base: few jobs in total, but many more each year, and few people with the skills to fill them.

   </details>

2. <!-- q: open id="ce9107b1" -->
   Why are AI infrastructure engineers scarce? Name the three things the job mixes.

   <details><summary>Answer</summary>

   Machine learning, distributed systems and operations. Few people have all three: DevOps engineers rarely know what models need, and ML engineers rarely run production systems at scale.

   </details>

3. <!-- q: open id="8a39e79a" -->
   Answers suddenly take 8 seconds instead of 2 after a marketing campaign. What should the AI infrastructure engineer do now, and what should they change for next time?

   <details><summary>Answer</summary>

   Now: add GPU servers (scale up) to handle the traffic. For next time: set up automatic scaling and an alert on latency, so the system adds capacity before users notice.

   </details>

## Before moving on
<!-- bite: ff9e73c1-2f44-442a-bc44-a817fea30294 -->

You can describe an AI infrastructure engineer's day, explain why the job is growing and why the people are scarce, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/11-devops-cloud-platform-and-sre|DevOps, Cloud, Platform and Site Reliability Engineers]]: the infrastructure jobs this one grew out of.

## About this lesson
<!-- bite: 6624433b-b8ca-46b3-ab94-7040cd4581eb -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** ITJobsWatch, [MLOps permanent jobs, UK](https://www.itjobswatch.co.uk/jobs/uk/mlops.do) (page updated 9 December 2026: 106, 202 and 443 adverts citing MLOps in the six months to 9 December 2024, 2025 and 2026; 0.36% of UK permanent adverts in 2026); the [contract page](https://www.itjobswatch.co.uk/contracts/uk/mlops.do) shows the same rise (107, 219, 403). These pages update daily, so the numbers will move. Checked 2026-12-09.
- **Not checked:** the "340% growth in two years" figure that circulates for this job (no source found; not used). Nigerian salary figures; none quoted. ITJobsWatch counts adverts that *mention* MLOps, not jobs with that title.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
