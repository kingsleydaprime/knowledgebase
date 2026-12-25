---
id: 65b5e02a-fe7c-4bee-b495-7562e7f30dbb
---

# Systems Engineer

**A systems engineer designs and manages a whole complex system, a power plant, a telecoms network, an aircraft, a factory, a big software platform, so that all its parts, built by different teams, work together and do what the users actually need.**

## Before you start
<!-- bite: 430ff7f7-e133-4544-b391-77a60ca8dbb8 -->

You've read [[tech-careers/17-embedded-and-mechatronics-engineer|Embedded and Mechatronics Engineer]].

After this lesson you will be able to:

- explain what a systems engineer does, and how it differs from the "systems engineer" title in IT;
- describe their normal day and the loop they run;
- say what the numbers show about demand;
- list the route through the vault's systems engineering subjects;
- say where a Systems Engineering degree leads in tech.

## What a systems engineer is
<!-- bite: 47dc8807-98cf-42e8-bb36-7017a2d58f6c -->

A power plant, a telecoms network, an airport: thousands of parts built by different teams. Who makes sure they all work together?

Specialists go deep on one part. The systems engineer goes wide: they own the **requirements** (what the whole must do), the **interfaces** (how the parts connect), the **trade-offs** (which option is best overall), and the **testing** (does the finished whole meet the need?). That's why systems engineers call themselves the "engineer of engineers": the other engineers build the parts, and the systems engineer makes their work fit together.

**A warning about the title**: in IT job adverts, "systems engineer" often means a systems administrator ([[tech-careers/11-devops-cloud-platform-and-sre|lesson 11]]): someone who looks after servers. That's a different job. Read the advert.

## The loop a systems engineer runs
<!-- bite: 41087963-2591-41da-8d1f-5bb20953ee61 -->

![A systems engineer runs the whole loop: users' needs become requirements, then an architecture of parts and interfaces, the parts are built, put together and tested, and checked against the original need](images/tc-se-loop.svg)

1. Find out **what the users need**.
2. Turn it into **requirements** that can be checked.
3. Design the **architecture**: the parts, and the interfaces between them.
4. Teams **build the parts**: software, hardware, buildings, people's procedures.
5. **Put them together and test.**
6. Check the whole **meets the original need**. If not, go round again.

## Think of it like this
<!-- bite: dd203c91-8c86-4219-89dd-1d3da690ce7a -->

Think of planning a big wedding. The caterer, the DJ, the decorators, the hall, the security and the photographer are each experts. But someone has to make sure the food arrives after the hall opens, the DJ's power doesn't trip the hall's lights, the photographer knows the order of events, and the whole day is what the couple actually wanted. That person isn't the best cook or the best DJ. They're the one who sees the whole.

The systems engineer is that planner, for engineering projects.

Where the picture stops working: a wedding is over in a day. Big systems run for decades, so the systems engineer also plans for maintenance, upgrades and eventually retirement.

## Terms used in this lesson
<!-- bite: b03e2a26-e90e-4ffc-bcab-da02dca2461b -->

1. **Requirement**: A requirement is a statement of what the system must do or be, written so it can be checked, like "the network must handle 10,000 calls at once".
2. **Interface**: An interface is where two parts of a system meet and pass something between them: data, power, force, or a handover between people.
3. **Trade study**: A trade study compares options against agreed criteria to pick the best one for the whole system.
4. **V-model**: The V-model is a picture of the systems lifecycle: requirements and design down one side, building at the bottom, testing back up the other side against each level of requirements.
5. **Verification and validation**: Verification checks you built it right (it meets the requirements); validation checks you built the right thing (it meets the users' need).

## 1. A normal day
<!-- bite: 1bfd0304-17ad-4cb5-b13f-2f0e9d4976b4 -->

![One normal day for a systems engineer: stand-up, a requirements session with users, an interface meeting between two teams, a trade study, a test review](images/tc-se-day.svg)

1. **9:00, stand-up.**
2. **9:30, requirements**: water plant operators say what their screens must show.
3. **11:00, interface meeting**: the pump and software teams disagree on the "pump failed" signal. Settle it in writing.
4. **13:00, trade study**: two backup power options. Compare cost, reliability and maintenance, and recommend one.
5. **15:00, test review**: did yesterday's integration test meet the requirements? What failed, and whose part is it?

## 1. A normal day: what it tells you
<!-- bite: 9bf8e5b5-308f-4b13-9c4e-cdd68ec36ee3 -->

The systems engineer rarely builds a part themselves. Their work is **seeing the whole, writing it down precisely, and getting teams to agree**. That's hard to automate: AI can draft requirements, but it can't take responsibility for a power plant working.

## 2. Where it's heading: steady and wide
<!-- bite: 739ad2f2-e9de-489b-a8b0-830e455fff7d -->

![US Bureau of Labor Statistics projections for 2025 to 2035: industrial engineers 12%, all engineers 8%, all jobs 3%](images/tc-bls-industrial.svg)

The US Bureau of Labor Statistics has no "systems engineer" job. Its closest group is **industrial engineers**, who improve whole systems of people, machines and processes. It projects them to grow **12%** from 2025 to 2035, against 8% for all engineers.

Systems engineers are hired wherever systems are big and failure is costly: **aerospace and defence**, **energy**, **telecoms**, **transport**, **manufacturing**, **health**, and increasingly **large software and AI systems**, where someone has to own how hundreds of services fit together.

## 2. Where it's heading: why AI helps the systems view
<!-- bite: 8894dab5-ce92-4b2e-aff6-030608a6f1d6 -->

As AI writes more of the individual parts, **putting the parts together correctly** becomes the harder problem. Someone has to say what the whole must do, define how AI components connect to everything else, and check the finished system meets the need. That's the systems engineering loop.

## 3. What you need to know
<!-- bite: 08c641cc-f730-450b-96f8-799270518749 -->

![The route through the vault for systems engineering: thinking in systems, requirements and the V-model, architecture and trade studies, verification and risk, operations research, simulation and reliability, then one domain](images/tc-se-route.svg)

Learn them in the order the picture shows; the next part lists each one with its lesson.

## 3. What you need to know, in order
<!-- bite: 7929747d-5378-4930-9ecc-dc17fc327e72 -->

1. [[systems-engineering/01-what-systems-engineering-is|What systems engineering is]], [[systems-engineering/02-the-postulates-of-systems-analysis|the postulates of systems analysis]] and [[systems-engineering/04-system-dynamics|system dynamics]].
2. [[systems-engineering/05-requirements|Requirements]] and [[systems-engineering/06-the-lifecycle-and-the-v-model|the lifecycle and the V-model]].
3. [[systems-engineering/07-architecture-and-interfaces|Architecture and interfaces]] and [[systems-engineering/08-trade-studies|trade studies]].
4. [[systems-engineering/09-verification-and-validation|Verification and validation]], [[systems-engineering/10-mbse-and-modelling|modelling (MBSE)]] and [[systems-engineering/11-risk-and-failure-analysis|risk and failure analysis]].
5. The tools: [[operations-research/index|Operations Research]], [[systems-simulation/index|Systems Simulation]] and [[reliability-engineering/index|Reliability Engineering]].
6. **Plus one domain** you can talk to specialists in: software ([[architecture/index|Architecture]]), power and control ([[control-theory/index|Control Theory]]), machines ([[mechatronics/index|Mechatronics]]) or production ([[production-planning-and-inventory-control/index|Production Planning]]).

## 4. How people get in
<!-- bite: 80c799bd-1c64-4042-9623-da76acf3b190 -->

**Rarely as a first job.** Most systems engineers start as a specialist (software, electrical, mechanical, industrial) and move up to the systems view after a few years, once they understand how one part works deeply. A Systems Engineering degree gives you the systems tools from day one, but employers still want you to know one domain well.

**Where a Systems Engineering degree leads in tech:**

1. **Software and data**: operations research and modelling lead naturally into data science ([[tech-careers/06-data-scientist|lesson 06]]) and analytics; systems thinking helps in architecture.
2. **Operations and supply chain**: logistics, planning and optimisation at large companies.
3. **Reliability and quality**: in manufacturing, energy and telecoms.
4. **Product and project management** ([[tech-careers/15-ai-product-manager|lesson 15]]): seeing the whole and getting teams to agree is most of that job.

## 4. How people get in: the proof
<!-- bite: db348ee1-9659-42ae-8202-645e7337051f -->

1. **A systems case study**: pick a real system you know (a bus network, a hospital's patient flow, a fintech's transfer system) and write its requirements, architecture, interfaces and one trade study.
2. **A simulation or optimisation**: model a queue, a production line or a delivery network, and recommend a change with numbers.
3. **A reliability analysis**: find the weakest parts of a system and what failure would cost.

## 5. The Nigerian angle
<!-- bite: f7af9ad0-9e47-4752-8029-a5528297a505 -->

**Nigeria trains systems engineers.** The University of Lagos has a Department of Systems Engineering, and the vault's [[old-unilag-systems-engineering/index|old UNILAG Systems Engineering guide]] maps its courses to the lessons here.

**Where the jobs are locally**: oil and gas, power (generation and distribution companies), telecoms, banking operations, manufacturing and logistics all run big systems where planning, reliability and optimisation matter. Consulting firms hire for operations and process work too.

**In tech, the degree is a strength if you add a skill**: pair it with programming and data ([[tech-careers/02-software-engineer|lesson 02]] and [[tech-careers/06-data-scientist|lesson 06]]), and the systems tools (optimisation, simulation, modelling) set you apart from people who only know one.

We haven't found a reliable source for Nigerian systems engineering salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: 889bfb13-3d5e-44b8-b8c7-e038dc176caa -->

1. **Applying for "systems engineer" IT adverts by mistake.** Many mean server administration. Read the duties.
2. **Staying too general.** A systems engineer who knows no domain deeply isn't trusted by specialists. Get good at one.
3. **Vague requirements.** "Fast" and "reliable" can't be tested. Write requirements with numbers.
4. **Skipping the tools.** Optimisation, simulation and reliability maths are what make the systems view more than opinion.

## Check your understanding
<!-- bite: fe862e41-810d-4d0b-b7dd-a1bf51f4918f -->

1. <!-- q: mcq id="0aa4e1bc" -->
   A job advert for a "Systems Engineer" lists: install Windows servers, manage user accounts, apply patches. Which job is this really?

   - [x] a systems administrator ([[tech-careers/11-devops-cloud-platform-and-sre|lesson 11]])
   - [ ] a systems engineer who owns a whole complex system
   - [ ] a robotics engineer
   - [ ] a chip engineer

   <details><summary>Answer</summary>

   A systems administrator: looking after servers. The title is used loosely in IT adverts; the duties tell you the real job.

   </details>

2. <!-- q: mcq id="453680af" -->
   Your team checks that a new network meets every written requirement. Is that verification or validation?

   - [x] verification: built it right
   - [ ] validation: built the right thing
   - [ ] neither
   - [ ] a trade study

   <details><summary>Answer</summary>

   Verification: checking it meets the requirements. Validation asks whether it meets the users' real need.

   </details>

## Check your understanding: more questions
<!-- bite: 482da950-0f4d-42c9-85b2-63c8a23d4045 -->

1. <!-- q: exact id="ab3a12f9" answer="12" accept="12%" -->
   The US Bureau of Labor Statistics projects growth from 2025 to 2035: industrial engineers 12%, all engineers 8%, all jobs 3%. What's the figure for industrial engineers? (Type the number.)

   <details><summary>Answer</summary>

   12%.

   </details>

2. <!-- q: open id="4c71c886" -->
   Rewrite this requirement so it can be tested: "The payment system must be fast."

   <details><summary>Answer</summary>

   For example: "The payment system must confirm 99% of transfers within 3 seconds, with up to 2,000 transfers per second." Any version with measurable numbers works.

   </details>

3. <!-- q: open id="07df9868" -->
   Why does this lesson say AI makes the systems view more important, not less?

   <details><summary>Answer</summary>

   As AI writes more of the individual parts, putting the parts together correctly becomes the harder problem: someone must define what the whole must do, how AI components connect, and check the finished system meets the need.

   </details>

## Before moving on
<!-- bite: 751103be-6500-4690-8271-36445f30e3be -->

You can explain what a systems engineer does and spot the IT use of the title, describe the loop and the day, read the demand numbers, list the route through the vault, and say where a Systems Engineering degree leads in tech.

**Next:** [[tech-careers/25-space-systems-engineer|Space Systems Engineer]]: the industry systems engineering grew up in.

## About this lesson
<!-- bite: 47e9300c-fbcb-46f0-b646-d3c552dbbb9d -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** US Bureau of Labor Statistics, [*Occupational Outlook Handbook*: Industrial Engineers](https://www.bls.gov/ooh/architecture-and-engineering/industrial-engineers.htm), 2025–35 edition (12%; all engineers 8%; all occupations 3%). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. There's no official count of systems engineers; industrial engineers are the closest BLS group, not the same job.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09. Reported, not lived.
