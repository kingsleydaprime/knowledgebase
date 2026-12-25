---
id: 3a4c0f65-db2c-4a7f-afb9-1232793ae3b9
---

# DevOps, Cloud, Platform and Site Reliability Engineers

**DevOps, cloud, platform and site reliability engineers own the infrastructure everything runs on: the servers, the networks, the cloud accounts, and the automatic pipelines that take a developer's code and put it in front of users safely.**

## Before you start
<!-- bite: 8b24d522-04c2-438f-aefb-2ad06b60e609 -->

You've read [[tech-careers/02-software-engineer|Software Engineer]].

After this lesson you will be able to:

- tell apart the four titles in this family: DevOps, cloud, platform and site reliability engineer;
- describe their normal day;
- explain why the old "systems administrator" job is shrinking while these grow;
- list the skills, in order, with the vault's lessons for each;
- describe the project that proves you can do the job.

## What these engineers are
<!-- bite: 6ad49743-8f0d-46a4-8c1e-f2b40f76d098 -->

Every app runs on servers somebody has to look after. Why is this a good door into tech, even if writing app code isn't your thing? When your bank's app stays up during the end-of-month salary rush, these are the people who made sure it would.

The four titles overlap a lot. Roughly:

1. **DevOps engineer**: builds the pipelines that test and ship code, and the tools developers use to run it.
2. **Cloud engineer**: designs and runs the company's setup on AWS, Azure or Google Cloud.
3. **Platform engineer**: builds an internal "platform" so every team can ship without needing its own DevOps person.
4. **Site reliability engineer (SRE)**: keeps the live system up and fast, measures how reliable it is, and leads the response when it breaks.

## Think of it like this
<!-- bite: a4dc62f3-4dc4-4826-a274-70dd30fb651d -->

Think of a big market like Balogun. Traders (the developers) sell the goods. But somebody has to keep the roads open, the lights on, the drainage working, the security posted and the market open on time every day. Nobody notices them until the roads flood.

These engineers run the market, not the shops. And the best ones build things so the market mostly runs itself.

Where the picture stops working: a market's roads stay put. Cloud infrastructure is rebuilt from code, often many times a day.

## Terms used in this lesson
<!-- bite: d6e5e8f7-91bc-49e3-a7f3-40b9f4933585 -->

1. **The cloud**: The cloud is renting servers, storage and services from a provider like AWS, Azure or Google Cloud instead of owning machines.
2. **CI/CD**: CI/CD (continuous integration and delivery) is a pipeline that automatically tests every change and ships it if the tests pass.
3. **Infrastructure as code**: Infrastructure as code means describing your servers and networks in files (with a tool like Terraform), so they can be created, reviewed and rebuilt like any other code.
4. **On-call**: Being on-call means you're the person who gets the alert, and fixes the problem, when the system breaks outside office hours.
5. **Outage**: An outage is a period when the system is down or broken for users.

## 1. A normal day
<!-- bite: dffba0ae-1a65-4fd0-9201-8c04199f9218 -->

![One normal day for a DevOps or site reliability engineer: stand-up, speeding up the deploy pipeline, a review of last week's outage, infrastructure changes in code, on-call handover](images/tc-devops-day.svg)

1. **9:00, stand-up.**
2. **9:30, speed up the pipeline**: deploys take 40 minutes; developers are waiting. Cut it to ten.
3. **13:00, outage review**: last week the app went down for an hour. What happened, and what change stops it happening again? No blame, just fixes.
4. **14:00, change servers in code**: a new database for the payments team, written in Terraform, reviewed like any code change.
5. **16:00, on-call handover** to the colleague covering tonight.

## 1. A normal day: what it tells you
<!-- bite: d2055f39-5bab-4a64-a06f-e6342117db81 -->

Little of the day is typing commands on a server. It's **automating** (so nobody has to type them), **measuring** (so you know when it's breaking), and **learning from failure**. AI assistants help write the configuration; deciding what's safe to run in production is still the engineer's call.

## 2. Where it's heading: the old job shrinks
<!-- bite: 8ce70938-eb72-4a6a-9d3b-6dafb49ab1e7 -->

![US Bureau of Labor Statistics projections for 2025 to 2035: computer network architects grow 8%, all computer jobs 6%, while network and computer systems administrators shrink 4%](images/tc-bls-infra.svg)

The US Bureau of Labor Statistics projects **network and computer systems administrators**, the people who look after servers by hand, to **shrink 4%** from 2025 to 2035. **Computer network architects**, who design the systems, **grow 8%**, faster than computer jobs overall (6%).

The reason: the cloud and infrastructure as code did to hand-run servers what AI is doing to hand-typed code. [[tech-careers/23-jobs-losing-ground|Lesson 23]] covers jobs losing ground like this.

## 2. Where it's heading: the new jobs grow
<!-- bite: 5af060a6-fa9d-4994-86fd-7d3514e6ec06 -->

The BLS doesn't count DevOps, platform or SRE as separate jobs; they're spread across several titles. But nearly every modern product runs in the cloud, and every minute it's down costs money and trust. A bank whose app fails on salary day loses customers. That makes the people who keep it up worth a lot.

**AI adds more work, not less.** AI features run on cloud infrastructure too, often expensive GPUs. [[tech-careers/10-ai-infrastructure-engineer|Lesson 10]]'s AI infrastructure engineer is this job, applied to models, and most of them come from here.

## 3. What you need to know
<!-- bite: 09716c70-767d-49dd-a414-f4e5aad03b7a -->

![The route through the vault for DevOps: how computers work, Linux, networking and Docker, a VPS with CI/CD and secrets, observability and the cloud, infrastructure as code and Kubernetes, then SRE and platform engineering](images/tc-devops-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: 016be059-3c3c-46ab-a2f3-a19fbe7da633 -->

1. [[devops/00-the-physical-layer/index|The physical layer]]: what a server, a rack and a data centre are.
2. [[devops/01-linux/index|Linux]], [[devops/02-networking-and-web/index|networking]] and [[devops/03-docker/index|Docker]].
3. [[devops/04-vps/vps-setup|Setting up a VPS]], [[devops/05-ci-cd/index|CI/CD]] and [[devops/06-secret-management/index|secret management]].
4. [[devops/07-observability/index|Observability]] and [[devops/08-cloud/index|the cloud]].
5. [[devops/09-infrastructure-as-code/index|Infrastructure as code]], [[devops/10-orchestration/index|orchestration (Kubernetes)]] and [[devops/11-delivery-and-advanced/index|advanced delivery]].
6. [[devops/12-sre-and-platform-engineering/index|SRE and platform engineering]].

Some programming helps everywhere: [[programming-fundamentals/index|Programming Fundamentals]], enough to write scripts and read the code you deploy.

## 4. How people get in
<!-- bite: 116034db-dbf3-4e24-80bc-518961964766 -->

**A good door if app code isn't your thing.** You still write code, but it's scripts, pipelines and configuration more than features. People come in from:

1. **IT support or systems administration**, adding automation and the cloud. A very common route, and the way out of the shrinking admin job.
2. **Software engineering** ([[tech-careers/02-software-engineer|lesson 02]]), moving towards infrastructure.
3. **Straight in** as a junior cloud or DevOps engineer, usually with a cloud certification and a project.

## 4. How people get in: the proof project
<!-- bite: 67e02771-5551-430d-9a76-479c9a7d3ff9 -->

**The proof project:** one small application, deployed entirely by code, that:

1. runs in containers on a cloud server or VPS you set up;
2. deploys automatically from Git through a CI/CD pipeline that runs tests first;
3. is created by infrastructure as code: delete it all, run one command, and it comes back;
4. has dashboards and an alert that fires when it's slow or down;
5. comes with a written outage review of one failure you caused on purpose and fixed.

The vault's [[devops/projects|DevOps projects]] and [[devops/interview/index|DevOps interview prep]] give you builds and the questions interviews ask.

## 5. The Nigerian angle
<!-- bite: 12957f33-7b54-4a3c-849e-17e01a3a2643 -->

**Local jobs**: banks, fintechs and telecoms run huge systems that must not go down, often a mix of their own data centres and the cloud. They hire DevOps, cloud and SRE engineers, and people who can automate old setups are in demand.

**Cost matters here.** Cloud bills are paid in dollars. An engineer who can cut a company's cloud bill (switching off what's unused, right-sizing servers) is saving naira the company can see.

**Remote jobs**: this family is one of the most remote-friendly in tech: the servers are in the cloud anyway. Mind the on-call hours: a company in another time zone may need you awake at their 2 a.m.

We haven't found a reliable, recent source for Nigerian DevOps salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: 35182694-5a01-43b1-88fa-0ea0502e31cd -->

1. **Collecting certificates, building nothing.** A cloud certificate gets you an interview; a working project gets you the job.
2. **Clicking in the console.** Anything you set up by clicking, you can't review, repeat or rebuild. Put it in code.
3. **Skipping Linux and networking.** Every cloud is Linux and networks underneath. When something breaks, that's where you'll be.
4. **No monitoring.** If you don't measure it, you'll hear about the outage from angry users first.

## Check your understanding
<!-- bite: d4e1a353-d279-44da-aac1-6ea7ab265ced -->

1. <!-- q: mcq id="0c60a158" -->
   Which title's main job is keeping the live system up, measuring its reliability, and leading the response when it breaks?

   - [ ] cloud engineer
   - [ ] platform engineer
   - [x] site reliability engineer (SRE)
   - [ ] frontend developer

   <details><summary>Answer</summary>

   The site reliability engineer. Cloud engineers design the cloud setup; platform engineers build tools for other teams.

   </details>

2. <!-- q: exact id="a6f89361" answer="-4" accept="-4%,4,4%,minus 4" -->
   The US Bureau of Labor Statistics projects US jobs from 2025 to 2035: network architects +8%, all computer jobs +6%, network and computer systems administrators −4%. What is the projected change for systems administrators? (Type the number, with its sign.)

   <details><summary>Answer</summary>

   −4%: a decline, while the design and automation jobs grow.

   </details>

## Check your understanding: more questions
<!-- bite: d89985e3-fa0a-4015-bbd6-776344f70c8b -->

1. <!-- q: open id="4d43c2b5" -->
   Why is the hands-on systems administrator job shrinking while DevOps and cloud jobs grow?

   <details><summary>Answer</summary>

   The cloud and infrastructure as code automate the hand-run server work. The work moved to designing, automating and measuring infrastructure, which is what DevOps, cloud and SRE engineers do.

   </details>

2. <!-- q: open id="24d334f6" -->
   You set up a server by clicking through the cloud console. Give two problems with that, compared with infrastructure as code.

   <details><summary>Answer</summary>

   Any two: nobody can review the change; you can't repeat it exactly; you can't rebuild it quickly if it's deleted; there's no history of what changed and when.

   </details>

3. <!-- q: open id="adc713c7" -->
   List three things the proof project should show.

   <details><summary>Answer</summary>

   Any three: containers on a server you set up; automatic deploys through CI/CD with tests; everything created by infrastructure as code; dashboards and an alert; a written outage review.

   </details>

## Before moving on
<!-- bite: 01512374-b66f-4094-9d69-fd80dda42d23 -->

You can tell the four titles apart, describe their day, explain why admin jobs shrink while these grow, list the route through the vault, and describe a proof project.

**Next:** [[tech-careers/12-cyber-security-engineer|Cyber Security Engineer]]: keeping those systems safe from attack.

## About this lesson
<!-- bite: 63f71906-84b9-4cae-a7ad-5195bc8e31d3 -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** US Bureau of Labor Statistics, *Occupational Outlook Handbook*, 2025–35 edition: [Network and Computer Systems Administrators](https://www.bls.gov/ooh/computer-and-information-technology/network-and-computer-systems-administrators.htm) (−4%), [Computer Network Architects](https://www.bls.gov/ooh/computer-and-information-technology/computer-network-architects.htm) (+8%; all computer occupations +6%). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. There's no official count for DevOps, platform or SRE titles.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
