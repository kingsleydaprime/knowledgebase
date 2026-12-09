---
id: 8282eda4-2ac1-4d04-be7c-a4548bd9b9ee
---

# Software Engineer

Most tech jobs start from software engineering. If AI now writes code, is it still worth starting here?

## Before you start
<!-- bite: 166cae2a-5d6b-4664-a80d-b010b3b8ebac -->

You've read [[tech-careers/01-how-to-choose-a-tech-career|How to Choose a Tech Career]].

After this lesson you will be able to:

- describe a software engineer's normal day;
- say what the hiring numbers show about who gets hired now, and why;
- list the skills the job needs, in the order to learn them, with the vault's subjects for each;
- describe the project that proves you can do the job;
- say how Nigerians get into software engineering, locally and remotely.

## What a software engineer is
<!-- bite: f59178b5-a34a-42ef-8af1-5d0deaae5546 -->

**A software engineer builds and looks after the programs people use: the bank app, the ride-hailing app, the payroll system, the website that sells your ticket.** They decide how a feature should work, write the code (now often with an AI assistant), test it, ship it, and fix it when real users find what the tests missed.

The difference from "someone who can code" is the word **engineer**: building software that a team can keep changing for years without it falling apart. [[software-engineering/01-what-software-engineering-is|What Software Engineering Is]] explains that difference properly.

## Think of it like this
<!-- bite: a81444a0-8401-44e6-a74f-a8ed8e3df2bd -->

Think of a building engineer and a bricklayer. Both handle bricks. The bricklayer lays what's on the drawing; the engineer decides what the drawing should be, makes sure the building won't crack in ten years, and signs off that it's safe. AI tools are getting very good at laying bricks. The engineer's half of the job is worth more than ever.

Where the picture stops working: a building is finished one day. Software is never finished; it's changed every week for as long as people use it.

## Terms used in this lesson
<!-- bite: a6afa47d-d37d-4a34-bbc8-f6b0c4c68945 -->

1. **Feature**: A feature is one thing the software can do for its users, like "pay with a transfer".
2. **Code review**: Code review is a teammate reading your change and approving it (or asking for fixes) before it goes into the product.
3. **Production**: Production is the live system real users are using, as opposed to your laptop.
4. **Full-stack**: A full-stack engineer works on both the frontend (what users see) and the backend (the server and data behind it).
5. **Portfolio**: A portfolio is the set of finished projects you can show an employer.

## 1. A normal day
<!-- bite: 19e3f641-845e-49c6-9d80-770ce0847627 -->

![One normal day for a software engineer: stand-up, coding with an AI assistant, reviewing a teammate's code, a meeting about the next feature, fixing a bug from a user](images/tc-swe-day.svg)

1. **9:00, stand-up.** Ten minutes: what I did yesterday, what I'm doing today, what's blocking me.
2. **9:30, build a feature.** Read the ticket, decide the design, write the code with an AI assistant, write the tests, check what the assistant produced.
3. **13:00, review a teammate's change.** Is it correct? Is it safe? Will the next person understand it?
4. **14:00, plan the next feature** with a product manager and a designer.
5. **15:00, fix a bug** a user reported: reproduce it, find the cause, fix it, add a test so it can't come back.

## 1. A normal day: what it tells you
<!-- bite: 26d0a950-1c39-421f-a289-f5aecffa08cd -->

Most of the day is reading, deciding and checking. Typing code is the smaller part, and it's the part AI is taking over. That's why the deciding and checking skills are what employers pay for.

## 2. Where it's heading: growing, but for seniors
<!-- bite: e3f1c77e-c0e5-47cc-8d14-585b5c60431f -->

**The demand is still there.** The US Bureau of Labor Statistics projects software developer jobs to grow about **10%** from 2025 to 2035, which it calls much faster than average.

**But who gets hired has changed.** Indeed Hiring Lab tracks job adverts in the United States:

![Indeed Hiring Lab: US software development postings rose about 15% after Claude Code launched in February 2025 while all postings fell about 7%; senior roles were 71% of the rise and AI titles 37%](images/tc-indeed-rebound.svg)

- After Anthropic's AI coding tool Claude Code launched in late February 2025, software development adverts **rose about 15%**, while adverts for all jobs **fell about 7%**. They're still about 27% below where they were before the pandemic.
## 2. Where it's heading: who gets hired
<!-- bite: b47e5068-56b8-44f8-8ca6-fb9eedf4e456 -->

- Of that rise, about **71%** was roles with "senior" in the title, and about **37%** had "AI" in the title.

![Of the rise in US software postings from May 2025 to May 2026, 71% was senior roles and 37% had AI in the title (a job can be both)](images/tc-indeed-who.svg)

In words: companies are hiring software engineers again, but mostly experienced ones, and increasingly ones who build with AI. The job is also widening: smaller companies want **full-stack** engineers who can do some DevOps too.

## 3. What you need to know
<!-- bite: d1dfa58d-cd3c-4a68-846b-9ff6c8fc9fd4 -->

![The route through the vault to a software engineering job: fundamentals and Git, data structures, one of frontend or backend with databases, software engineering, DevOps and AI, then architecture](images/tc-swe-route.svg)

Learn them in the order the picture shows; the next part lists each one with its subject.

## 3. What you need to know, in order
<!-- bite: 7f9978de-97d3-4cd2-a396-9f920efb9fae -->

1. [[programming-fundamentals/index|Programming Fundamentals]] and [[git/index|Git]]: writing programs, and keeping their history.
2. [[dsa/index|Data Structures and Algorithms]]: the toolkit, and what coding interviews test.
3. **One side first**: [[backend/index|Backend]] (servers, APIs) or [[frontend/index|Frontend]] (what users see). With it, [[databases/index|Databases]].
4. [[software-engineering/index|Software Engineering]] and [[concepts/index|Concepts]]: clean code, testing, working in a team.
5. [[devops/index|DevOps]] basics (deploying what you built) and [[using-ai/index|Using AI]] (building with an assistant and checking it).
6. [[architecture/index|Architecture]]: designing whole systems. This is the senior step, and where interviews for senior roles go.

## 4. How people get in
<!-- bite: 852e1e9a-af68-41fd-86db-cd0566eb19df -->

**Straight in** as a junior, with no degree required at many companies, if your portfolio shows you can build. The usual first jobs are junior backend, frontend or full-stack developer.

**The proof project:** one real application, finished and running in production, that other people use. Not ten tutorial clones. It should have:

1. a frontend and a backend with a database;
2. sign-in, so it handles real users safely;
3. tests, and a deploy pipeline that runs them;
4. one AI feature that's useful, not decorative;
5. a short write-up of the hardest decision you made and why.

## 4. How people get in: interviews and after
<!-- bite: 6f0ce3f2-9a27-47bc-8f6d-77609448bb79 -->

The vault's [[backend/index|Backend]] subject builds one (the Mama Put API) end to end. Interviews then test data structures, a system design discussion (for anything above junior), and how you explain your project.

**Then aim for senior** ([[tech-careers/01-how-to-choose-a-tech-career|lesson 01]]): own features from design to production, review others' code, and learn the parts juniors skip.

## 5. The Nigerian angle
<!-- bite: ecaf7824-e675-4205-a537-a54295cc19ff -->

**Local jobs** are in fintech, banks, telecoms, start-ups and agencies. Fintech is the busiest corner of Nigeria's tech scene; lesson 13 covers it.

**Remote jobs** for companies abroad pay in their currency, usually far more than local roles, and they hire on the same signals: a strong portfolio, clear written English, and working well across time zones. The competition is worldwide, so the portfolio matters even more.

**Government training:** the Federal Ministry of Communications, Innovation and Digital Economy runs **3MTT** (Three Million Technical Talent) with NITDA, which trains people in skills including software development. It's a way in for structured learning and a network; the portfolio is still what gets you hired.

We haven't found a reliable, recent source for Nigerian software salaries, so this lesson doesn't quote one. Ask people doing the job, and check pay surveys from local tech media, with their dates.

## Common pitfalls
<!-- bite: 0e7921b1-38ad-441d-9da6-3867bdcb8642 -->

1. **Learning to type code, not to decide.** AI types code. Learn design, testing and debugging: the parts it can't own.
2. **Ten half-finished projects.** One finished, running, used project beats them all.
3. **Avoiding AI tools.** Employers want people who build *with* AI and check its work. Learn both.
4. **Staying junior.** Ask for ownership, reviews and production work. Senior is the goal.

## Check your understanding
<!-- bite: 7108a74e-0271-42e7-b160-c068084605bc -->

1. <!-- q: mcq id="e2f7a039" -->
   Which part of a software engineer's day are AI tools taking over most?

   - [x] typing the code for a well-described change
   - [ ] deciding what a feature should do
   - [ ] reviewing whether a change is safe
   - [ ] talking to the product manager

   <details><summary>Answer</summary>

   Writing code for a clearly described change. Deciding, checking and agreeing what to build are still the engineer's, and they're what employers pay for.

   </details>

2. <!-- q: exact id="9b1c64d8" answer="71" accept="71%" -->
   Indeed Hiring Lab looked at the rise in US software adverts from May 2025 to May 2026. What percentage of that rise was senior roles?

   <details><summary>Answer</summary>

   About 71%.

   </details>

3. <!-- q: open id="3d8e5f21" -->
   Indeed found 71% of the rise was senior roles and 37% had AI in the title. Those add to more than 100%. Why is that possible?

   <details><summary>Answer</summary>

   The groups overlap: one job can be both, like "Senior AI Engineer", so it counts in both shares.

   </details>

## Check your understanding: more questions
<!-- bite: dbcadc0f-79a8-401e-8b1d-32ba426bc486 -->

1. <!-- q: open id="a7c0e4b6" -->
   Describe the proof project this lesson suggests, in one or two sentences.

   <details><summary>Answer</summary>

   One real application, finished and running in production with real users: frontend, backend and database, sign-in, tests and a deploy pipeline, one useful AI feature, and a write-up of the hardest decision.

   </details>

2. <!-- q: mcq id="f05d2b73" -->
   The BLS projects US software developer jobs from 2025 to 2035 to:

   - [ ] shrink by about 10%
   - [ ] stay about the same
   - [x] grow by about 10%
   - [ ] double

   <details><summary>Answer</summary>

   Grow by about 10%, much faster than the average job.

   </details>

## Before moving on
<!-- bite: fffdf4f7-bfc8-4340-83b9-e84412976b8b -->

You can describe the job's day, explain why hiring now favours seniors and AI skills, list the route through the vault in order, and describe a proof project that gets you hired.

**Next:** [[tech-careers/03-frontend-developer-and-design-engineer|Frontend Developer and Design Engineer]]: the corner of software engineering that's shrinking fastest, and the two ways forward from it.

## About this lesson
<!-- bite: 9456e26d-ffb5-4660-9b60-e9f79841602c -->

- **Level:** beginner. Lesson 02 of [[tech-careers/index|Tech Careers]].
- **Sources:** US Bureau of Labor Statistics, [*Occupational Outlook Handbook*: Software Developers](https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm) (10% growth for software developers, 2025–35, in the edition updated 30 November 2026; the earlier 2024–34 edition said 15%). Indeed Hiring Lab, [software development postings](https://www.hiringlab.org/?p=20708) (about 15% rise after Claude Code's late-February 2025 launch against about 7% fall overall; still about 27.5% below pre-pandemic; 71% senior and 37% AI-titled shares of the rise, May 2025 to May 2026). [3MTT](https://3mtt.nitda.gov.ng/) programme pages (run by the Federal Ministry of Communications, Innovation and Digital Economy with NITDA). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted.
- **Pictures:** made by `scripts/diagrams/careers.py`; the normal day is an illustration, not survey data.
- **Written:** 2026-12-09 (pilot lesson). Reported, not lived.
