---
id: 0eb11096-02ae-4eba-a723-4391f8585daa
---

# Project and Final-Year Reports

**A final-year project report is the full account of one big project, written to be examined and defended.**

## Before you start
<!-- bite: faa0943b-e23e-4fe2-a577-1f57d92b1178 -->

Read [[research/25-siwes-and-internship-reports|SIWES and Internship Reports]] first, and have your department's project-report format in `formats.md`. This lesson uses everything before it: parts A to C for the research itself, and [[research/22-what-reports-are|lesson 22]]–[[research/24-technical-reports|lesson 24]] for report layout. Your weather study is the worked example; if you already have a project topic, use your own.

After this lesson you will be able to:

1. lay out the five-chapter project report most Nigerian engineering departments use;
2. write Chapter 1's parts: background, problem statement, aim and objectives, scope and significance;
3. grow a short paper into full chapters, with a length budget for each;
4. plan a project's timeline and your meetings with a supervisor;
5. prepare the report for submission, plagiarism checks and the defence.

## What a project report is
<!-- bite: 1e49f857-fe50-4ea7-b129-14944cdde06c -->

In your final year you'll spend months on one project: building a device, writing software, running a study. The **project report** (called a thesis or dissertation at higher levels) is how that work is judged. Examiners read it, mark it against the department's scheme, and question you on it in a **defence**.

It's the longest document most students write before graduating, often 40–80 pages. That length isn't padding: it's room to show every step of a real piece of work, in enough detail for someone to check it or continue it. Most departments use a five-chapter format, and the earlier you set it up, the less the final weeks hurt.

## Where we stopped
<!-- bite: 044b3d75-be05-4826-8c65-38878dd4cb5b -->

`reports/` holds a template, a lab report, a technical report and a SIWES skeleton. The weather study already exists as a short paper. In this lesson you'll see how a 4-page paper becomes a five-chapter report, and you'll set up the skeleton, objectives, length budget and timeline for a final-year report: on the weather study as practice, or on your own project topic.

## Think of it like this
<!-- bite: 25599489-71d6-406d-b461-28758d32d531 -->

Think of the difference between a newspaper story about a new bridge and the engineering file for that bridge. The story gives the key facts in a page. The file has the survey, the options considered, every calculation, the drawings, the test results and the sign-offs: enough for another engineer to check it, maintain it or build another.

Your paper is the newspaper story. Your project report is the engineering file.

**Where the analogy stops working.** An engineering file is only read by people who need it. A project report is also an exam: it has to show what *you* did and understood, so it explains choices a professional file would take for granted.

## The five chapters
<!-- bite: 4448112f-ce66-4cb7-adce-14a82e8171ed -->

Here is how a short paper's sections grow into the usual five chapters:

![How the sections of a short paper grow into the five chapters of a final-year project report. Introduction becomes Chapter 1, with background, problem statement, aim and objectives, scope and significance. Related work becomes Chapter 2, the literature review. Method becomes Chapter 3, methodology, in full detail. Results and Discussion together become Chapter 4. Conclusion becomes Chapter 5, conclusion and recommendations. Each chapter is several times longer than the section it came from](images/rs-paper-to-chapters.svg)

## The chapters and what surrounds them
<!-- bite: 485d7941-f27b-4657-83ed-72db093c5bb8 -->

1. **Chapter 1: Introduction.**
2. **Chapter 2: Literature review.**
3. **Chapter 3: Methodology** (or materials and methods, or system design).
4. **Chapter 4: Results and discussion.**
5. **Chapter 5: Summary, conclusion and recommendations.**

With the front matter from [[research/22-what-reports-are|lesson 22]] (certification signed by your supervisor, abstract, contents, lists) and back matter (references, appendices with code, drawings and data).

## Chapter 1: the parts
<!-- bite: 79706281-19a1-4b3e-bf9b-024b9aa40166 -->

Chapter 1 has a fixed set of parts, each a few paragraphs:

1. **Background**: the wider situation, narrowing to your topic.
2. **Problem statement**: the specific problem, in a paragraph, with evidence it's real. "Commuters plan around free weather apps, but nobody has checked how accurate they are in Lagos."
3. **Aim**: the one overall goal, in a sentence.
4. **Objectives**: the numbered steps that achieve the aim (next bite).
5. **Scope** (and **limitations**): what's in and what's out. "Three free apps, one site in Yaba, 28 days in June."
6. **Significance**: who benefits, and how.
7. **Definition of terms** and **organisation of the report**, if your department asks for them.

## Aim and objectives
<!-- bite: 82863b23-404e-4bf3-b8f5-af3575405807 -->

The **aim** is the destination; the **objectives** are the measurable steps to it. Examiners check each objective was met, so write them to be checkable: start with a verb, and make each one something you can show was done.

## Aim and objectives for the weather study
<!-- bite: 0706668c-eb42-4433-a453-22af1f762829 -->

**Aim:** To evaluate how accurately three free weather apps forecast next-day rain and temperature in Yaba, Lagos.

**Objectives:**

1. To record the next-day rain chance and high temperature from three free apps daily for 28 days.
2. To measure daily rainfall and high temperature at one site with a calibrated gauge and thermometer.
3. To compare each app's rain hit rate with two simple baselines, and test whether any difference exceeds chance.
4. To measure each app's average error in the forecast high.
5. To recommend which app, if any, commuters should rely on.

Each objective becomes a section of Chapter 3 (how) and of Chapter 4 (what was found), and Chapter 5 says, objective by objective, that it was met.

## Chapter 2: the literature review
<!-- bite: afa855b2-1d28-4a54-af31-f1db5aae2bf2 -->

Chapter 2 is [[research/03-finding-a-problem-and-literature-review|lesson 03]]'s literature review, grown. Many departments expect three kinds of review:

1. **Conceptual**: the key ideas and terms (forecast verification, hit rate, persistence).
2. **Theoretical**: the theory or framework the work rests on.
3. **Empirical**: what earlier studies did and found, organised by theme, not one paragraph per paper.

It ends, like every literature review, with **the gap**: what's missing that your project fills. A review that never reaches a gap is a list, not an argument.

## Chapters 3 to 5
<!-- bite: 12c95347-6021-4522-b363-80954ec354fe -->

1. **Chapter 3, Methodology**: everything someone would need to repeat the work: design, materials or tools, procedure, how data was collected and analysed, and why each choice was made. For a build project: the design, calculations and drawings. One section per objective works well.
2. **Chapter 4, Results and discussion**: results in figures and tables ([[research/13-figures-tables-and-presenting-data-1|lesson 13]]), each followed by what it means and how it compares with the literature. Answer the objectives in order.
3. **Chapter 5**: a short **summary** of the work; the **conclusion**, objective by objective; **recommendations** (for users and for further work); and, where asked, your **contribution to knowledge**: the one thing now known that wasn't.

## A length budget
<!-- bite: f722c207-fabc-4309-8e1d-a926514027cb -->

A blank 60-page report is frightening; a budget makes it a set of small jobs. Agree the total with your supervisor, then share it out. A typical budget for a 60-page body:

| Part | Pages | From |
|---|---|---|
| Chapter 1 | 6–8 | the paper's introduction, expanded |
| Chapter 2 | 12–15 | `lit-review.md`, organised by theme |
| Chapter 3 | 12–15 | the method, in full, with every choice explained |
| Chapter 4 | 15–18 | results, figures, tables, discussion |
| Chapter 5 | 4–5 | conclusion objective by objective, recommendations |

Appendices don't count towards it. If a chapter is far over budget, move detail to an appendix; far under, it's probably missing explanation of a choice.

## Working with a supervisor
<!-- bite: 0121cd9d-3031-4da4-84cb-44dd0bc195c8 -->

Your supervisor guides the project and usually signs the certification. Make it easy for them:

1. **Meet regularly**, say every two weeks, with a written agenda, even if short.
2. **Bring something each time**: a chapter draft, results, a specific question. "I'm not sure what to do" wastes the meeting; "Should objective 3 use the sign test or a t-test?" doesn't.
3. **Write down decisions** after each meeting in a project log, and send a two-line summary.
4. **Hand in chapters as you go**, not the whole report at the end.

## Timeline, plagiarism checks and the defence
<!-- bite: dc76f326-4998-4832-a58f-fc2514992a01 -->

**Timeline.** Work backwards from the submission date: the defence, then submission, then a full draft to the supervisor three or four weeks before, then each chapter. A simple Gantt chart (bars for each task against weeks) shows whether it fits.

**Plagiarism checks.** Many universities run reports through a similarity checker such as Turnitin. A high score from copied sentences can stop a report. Write in your own words from the start ([[research/16-citations-referencing-and-tools|lesson 16]]), and quote and cite where you must.

**The defence.** Examiners ask about your choices, your results and their limits, and check you did the work yourself. [[research/21-presenting-and-defending|Lesson 21]]'s preparation applies in full: one sentence, a short talk, and written answers to the questions you'd dread.

## Step 1: the Chapter 1 core
<!-- bite: 5d1d379a-892b-463c-bfac-d1367526cc63 -->

In `reports/fyp/chapter1.md`, write, for the weather study or your own topic:

1. a problem statement of one paragraph, with evidence the problem is real;
2. the aim, in one sentence;
3. three to five numbered objectives, each starting with a verb and checkable;
4. the scope, in two or three sentences.

**Done when** someone else, reading only your objectives, could say at the end of the project whether each was met.

## Step 2: the report skeleton
<!-- bite: f67c2e3c-926b-41a3-a24f-2b760ec645b0 -->

Copy `report-template.docx` to `reports/fyp/project-report.docx`, set to your department's format. Add every front-matter page, all five chapters with their standard parts as Heading 2s, and Chapter 3 and Chapter 4 sections named after your objectives. Insert the table of contents and lists of figures and tables.

**Done when** the table of contents shows all five chapters, with Chapters 3 and 4 each listing one section per objective.

## Step 3: the length budget and timeline
<!-- bite: 1dba9aa3-6d06-4529-8d1b-08e2b6ce7ae7 -->

In `reports/fyp/plan.md`, write a page budget per chapter (from the table above, adjusted to your department's total), and a week-by-week timeline working back from the submission date: data or building, each chapter's draft, supervisor reviews, the full draft, the plagiarism check, binding, and the defence. Draw it as a simple Gantt chart, by hand or in a spreadsheet.

**Done when** every chapter has a page budget and a draft date, and the full draft is due to your supervisor at least three weeks before submission.

## Step 4: the first supervisor meeting
<!-- bite: 3d2135bb-2723-41ea-92a7-c40d447e4790 -->

Prepare for a first meeting (real, if you have a supervisor; with a lecturer or a senior student, if not): a one-page summary with your problem statement, aim, objectives and timeline, and three specific questions. After the meeting, write the decisions in `reports/fyp/log.md`.

**Done when** the meeting has happened, and `log.md` records what was decided and what you'll bring next time.

## Your project so far
<!-- bite: d3ad3922-26e4-4d4a-a956-ec9253ced459 -->

```text
my-study/
├── ...
└── reports/
    ├── ...                     (formats, template, plan, lab, technical and SIWES reports)
    └── fyp/                    ← NEW
        ├── chapter1.md         ← problem statement, aim, objectives, scope
        ├── project-report.docx ← five-chapter skeleton, sections per objective
        ├── plan.md             ← page budget and a timeline working back from submission
        └── log.md              ← supervisor meetings and decisions
```

**Done when** Chapter 1's core is written with checkable objectives, the skeleton is in your department's format, the budget and timeline fit, and the first supervisor meeting is recorded. **That completes part D**, and the research subject: you can now plan, do, write, publish, present and report research, from a lab practical to a final-year project.

## Terms used in this lesson
<!-- bite: f8658e8d-616e-41da-9ba4-4970a7458b8b -->

1. A **project report** (a **thesis** or **dissertation** at higher levels) is the full, chaptered account of a substantial project, written to be examined.
2. A **problem statement** is a short paragraph saying exactly what problem the project tackles, with evidence it's real.
3. An **aim** is the project's one overall goal; **objectives** are the numbered, checkable steps that achieve it.
4. **Scope** says what the project covers and what it leaves out.
5. **Contribution to knowledge** is what is known after the project that wasn't before.
6. A **Gantt chart** shows tasks as bars against time, to plan and track a project.
7. A **similarity checker** (such as Turnitin) compares a report with published and submitted work to find copied text.

## Common pitfalls and traps
<!-- bite: 695de490-267b-41bb-9e16-3e8370b9def2 -->

1. **Objectives nobody can check**: "to understand weather apps".
2. **A literature review with no gap**: a list of summaries that never says what's missing.
3. **Starting to write in the last month.**
4. **Chapter 4 as a data dump**: tables with no discussion.
5. **A conclusion that doesn't go through the objectives** one by one.
6. **Seeing your supervisor only when something's wrong.**

## Check your understanding
<!-- bite: e7b136e2-f2cc-4f91-9636-fdbe8fd6dfae -->

Try each one before you open the answer.

1. <!-- q: mcq id="7a3d8e2c" -->
   Which is a well-written objective?

   - [ ] "To study solar dryers."
   - [ ] "To understand the importance of drying."
   - [x] "To measure the moisture content of cassava dried for 8 hours in the solar dryer and in open air, in five batches each."
   - [ ] "To do research on cassava."

   <details><summary>Answer</summary>

   It starts with a verb, names what's measured, how and how often, so an examiner can check it was done. The others can't be checked.

   </details>

2. <!-- q: mcq id="b2e9f174" -->
   In a five-chapter report, where does the gap that the project fills belong?

   - [ ] Chapter 1 only
   - [x] At the end of Chapter 2, the literature review (and summed up in Chapter 1's problem statement)
   - [ ] Chapter 4
   - [ ] The appendix

   <details><summary>Answer</summary>

   The literature review builds to the gap, and the problem statement in Chapter 1 states it briefly. Chapter 4 shows the results that fill it.

   </details>

3. <!-- q: mcq id="5c1f0a8e" -->
   Your Chapter 3 is 30 pages against a 12–15 page budget, mostly full code listings. What should you do?

   - [ ] Leave it: more is better
   - [x] Move the full code to an appendix, and keep in Chapter 3 the design, the key parts of the code and why each choice was made
   - [ ] Delete the code
   - [ ] Shrink the font

   <details><summary>Answer</summary>

   Appendices hold detail an examiner may check; the chapter explains the method and the reasons. That brings it near budget without losing anything.

   </details>

4. <!-- q: mcq id="e0d6b3a9" -->
   Which sentence belongs in Chapter 5's conclusion?

   - [ ] "Weather affects daily life in many ways."
   - [x] "Objective 3 was met: app B called rain right on 22 of 28 days, against 17 for the best simple baseline."
   - [ ] "Table 4.2 is shown below."
   - [ ] "Further studies by other authors are described in Chapter 2."

   <details><summary>Answer</summary>

   The conclusion goes through the objectives, saying how each was met, with the result. The others are background, a figure reference, or review.

   </details>

5. <!-- q: exact id="3f8c2d61" answer="8" -->
   Your plan puts the full draft with your supervisor 3 weeks before submission, and you need 5 weeks before that to write Chapters 4 and 5. How many weeks before submission must your results be ready?

   <details><summary>Answer</summary>

   $3 + 5 = 8$ weeks. If submission is in week 30, the draft is due in week 27, and the results by the end of week 22.

   </details>

6. <!-- q: open id="94a7e5c0" -->
   Write a one-paragraph problem statement for a project on late buses on a campus shuttle route, with made-up evidence.

   <details><summary>Answer</summary>

   For example: "Students on the campus shuttle report that buses are often late, but no one has measured by how much or why. A week of observations by the student union found that 14 of 40 morning buses left more than 10 minutes late, and two-thirds of late departures came from the same terminus. Without timing data, the transport unit can't tell whether the cause is too few buses, traffic, or the terminus's loading procedure." It states the problem, gives evidence it's real, and says what's unknown.

   </details>

## Before moving on
<!-- bite: 6ee9803e-0cc2-43e6-bf50-5ae47baaf201 -->

You're done when you can lay out the five chapters, write a problem statement, aim and checkable objectives, grow a paper into chapters with a page budget, plan a timeline backwards from submission, work well with a supervisor, and prepare for the similarity check and the defence. Your final-year report has its Chapter 1 core, skeleton, budget, timeline and first meeting.

Recap: five chapters: introduction (with a problem statement, aim and checkable objectives), literature review ending in the gap, methodology with every choice explained, results and discussion objective by objective, and a conclusion that says each objective was met. Budget the pages, work back from the deadline, meet your supervisor with something in hand, write in your own words, and prepare for the defence like any Q&A.

**Next:** this is the last lesson of the research subject. When your real final-year project starts, come back to lesson 26's steps with your own topic, and work through parts A to C as the project runs.

## Related
<!-- bite: 5f4b0aee-3717-4c43-afdf-b0a925a7e549 -->

- [[research/03-finding-a-problem-and-literature-review|Finding a Problem and the Literature Review]]: Chapter 2's starting point.
- [[research/06-methodology-and-experiment-design-1|Methodology and Experiment Design 1]]: Chapter 3.
- [[research/21-presenting-and-defending|Presenting and Defending]]: the defence.
- [[planning-and-scheduling/index|Planning and Scheduling]]: Gantt charts and project timelines in depth.
- [[research/27-technical-proposals|Technical Proposals]]: writing the proposal for a project.

## About this lesson
<!-- bite: d07c2b0d-c45c-4c61-9e07-6db4a78535f9 -->

**Level:** intermediate. Part of the research subject, the last of part D (reports) and of the subject. It covers the five-chapter project report, Chapter 1's parts, a worked aim and objectives for the weather study, the literature review's three kinds, Chapters 3 to 5, a page budget, working with a supervisor, the timeline, similarity checks and the defence. It finishes part D: a final-year report's Chapter 1 core, skeleton, budget, timeline and first supervisor meeting.

**Sources:** the five-chapter format common in Nigerian university engineering and science departments; standard project-supervision practice. Your department's project guide overrides this lesson's chapter names and lengths. Written to the course standard on 2026-12-08; the picture comes from `scripts/diagrams/research.py`, which checks every paper section maps to one chapter.
